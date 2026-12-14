import { z } from 'zod';

export const toolNames = [
  'text_stats',
  'sha256',
  'json_keys',
  'media_info',
  'line_diff',
] as const;
const id = z.string().uuid();
const nodeName = z.string().regex(/^[a-z][a-z0-9_-]{0,39}$/);
export const workflowNode = z
  .object({
    id: nodeName,
    tool: z.enum(toolNames),
    input: z.string().max(8192).nullable().optional(),
    from_node: nodeName.nullable().optional(),
    when: z
      .object({
        node: nodeName,
        matches: z
          .union([
            z.number().int().nonnegative().max(Number.MAX_SAFE_INTEGER),
            z
              .string()
              .max(256)
              .refine((value) => new TextEncoder().encode(value).length <= 256),
          ])
          .nullish(),
        field: z.string().regex(/^[a-z][a-z0-9_]{0,39}$/),
      })
      .strict()
      .nullish(),
  })
  .strict()
  .refine(
    (n) => (typeof n.input === 'string') !== (typeof n.from_node === 'string'),
  )
  .refine(
    (n) =>
      n.tool !== 'media_info' ||
      (typeof n.input === 'string' &&
        /^(?:[0-9a-f]{2}){8,4096}$/.test(n.input)),
  );
export const planSchema = z
  .array(workflowNode)
  .min(1)
  .max(8)
  .superRefine((plan, ctx) => {
    const seen = new Set<string>();
    for (const node of plan) {
      if (
        seen.has(node.id) ||
        (node.from_node && !seen.has(node.from_node)) ||
        (node.when && !seen.has(node.when.node))
      ) {
        ctx.addIssue({ code: 'custom', message: 'Invalid node dependency' });
      }
      seen.add(node.id);
    }
  });
const scope = { workspace_id: id };
const target = { ...scope, id };
export const mediaItems = z
  .array(
    z
      .object({
        ...scope,
        actor_id: id,
        created_at: z.string(),
        title: z.string().min(1).max(240),
        path: z
          .string()
          .regex(
            /^[0-9a-f-]{36}[/][0-9a-f-]{36}[/][0-9a-f-]{36}[.](png|jpg|webp|bmp|mp4|webm|mov|mkv|wav|mp3|aiff|flac|ogg|m4a|srt|vtt)$/,
          ),
      })
      .strict(),
  )
  .max(20);
const audioPath = z
  .string()
  .regex(
    /^[0-9a-f-]{36}[/][0-9a-f-]{36}[/][0-9a-f-]{36}[.](wav|aiff|mp3|flac|ogg|m4a|mp4|mov|webm|mkv)$/,
  );
export const speechHistory = z
  .array(
    z
      .object({
        ...target,
        actor_id: id,
        path: audioPath,
        model: z.string().regex(/^[0-9a-f]{64}$/),
        state: z.enum([
          'queued',
          'running',
          'succeeded',
          'cancelled',
          'failed',
          'reconciliation_required',
        ]),
        expires_at: z.string(),
        text: z.string().max(4096).nullable(),
      })
      .strict()
      .refine((row) => row.text === null || row.state === 'succeeded'),
  )
  .max(20);
export const workflowProgress = z
  .object({
    ...target,
    actor_id: id,
    attempt: z.number().int().min(0).max(5),
    state: z.enum([
      'queued',
      'running',
      'succeeded',
      'cancelled',
      'failed',
      'reconciliation_required',
    ]),
    nodes: z
      .array(
        z
          .object({
            id: nodeName,
            tool: z.enum(toolNames),
            state: z.enum(['pending', 'completed', 'skipped', 'unavailable']),
          })
          .strict(),
      )
      .min(1)
      .max(8),
  })
  .strict();
const renderInt = (min: number, max: number) =>
  z.number().int().min(min).max(max);
export const renderDesign = z.discriminatedUnion('kind', [
  z
    .object({
      kind: z.literal('graphic'),
      palette: z
        .array(
          z.tuple([renderInt(0, 255), renderInt(0, 255), renderInt(0, 255)]),
        )
        .min(2)
        .max(16),
      shapes: z
        .array(
          z
            .object({
              kind: z.enum(['box', 'oval']),
              x: renderInt(0, 127),
              y: renderInt(0, 127),
              w: renderInt(1, 128),
              h: renderInt(1, 128),
              color: renderInt(0, 15),
            })
            .strict(),
        )
        .min(1)
        .max(16),
    })
    .strict(),
  z
    .object({
      kind: z.literal('melody'),
      duration_ms: renderInt(100, 2000),
      notes: z
        .array(
          z
            .object({
              start_ms: renderInt(0, 1999),
              length_ms: renderInt(25, 2000),
              frequency_hz: renderInt(80, 2000),
              gain: renderInt(1, 1000),
            })
            .strict(),
        )
        .min(1)
        .max(16),
    })
    .strict(),
]);
const renderMime = z.enum(['image/bmp', 'audio/wav']);
export const renderHistory = z
  .array(
    z
      .object({
        ...target,
        actor_id: id,
        state: z.enum([
          'queued',
          'running',
          'succeeded',
          'failed',
          'cancelled',
          'reconciliation_required',
        ]),
        mime: renderMime,
        expires_at: z.string(),
        artifact: z
          .object({
            mime: renderMime,
            bytes: renderInt(44, 16502),
            sha256: z.string().regex(/^[a-f0-9]{64}$/),
            hex: z
              .string()
              .max(33004)
              .regex(/^(?:[a-f0-9]{2})+$/),
          })
          .strict()
          .nullable(),
      })
      .strict()
      .refine(
        (row) =>
          !row.artifact ||
          (row.state === 'succeeded' &&
            row.mime === row.artifact.mime &&
            row.artifact.hex.length === row.artifact.bytes * 2),
      ),
  )
  .max(20);
export type RenderRow = z.infer<typeof renderHistory>[number];
const neuralRoute = z
  .object({
    workspace: id,
    model: z.string().max(96),
    revision: z.string().max(80),
    digest: z.string().regex(/^[a-f0-9]{64}$/),
    device: z.string().max(40),
    memory_mib: z.number().int().min(512).max(32768),
    family: z.enum([
      'image-filter',
      'audio-filter',
      'video-clip',
      'video-frame',
      'stable-edit',
      'blip-vqa',
      'video-understanding',
      'speech-caption-srt',
      'speech-caption-vtt',
      'vits',
      'musicgen',
      'stable-diffusion',
      'text-to-video',
    ]),
    speech_model: z.string().max(96).nullish(),
    speech_revision: z.string().max(80).nullish(),
    speech_digest: z
      .string()
      .regex(/^[a-f0-9]{64}$/)
      .nullish(),
    speech_device: z.literal('cpu').nullish(),
  })
  .strict();
export const neuralView = z
  .object({
    ...scope,
    actor_id: id,
    inputs: z.record(z.string(), z.array(z.string()).max(8)),
    presets: z.record(z.string(), z.array(z.string()).max(12)),
    sources: z
      .array(
        z
          .object({
            title: z.string(),
            mime: z.string(),
            object: id,
            size: z.number().int().min(1).max(4194304),
            token: z.string().regex(/^[0-9a-f]{64}$/),
          })
          .strict(),
      )
      .max(20),
    deployments: z.array(neuralRoute).max(16),
    jobs: z
      .array(
        z
          .object({
            ...target,
            actor_id: id,
            route: neuralRoute,
            seed: z.number().int(),
            state: z.enum([
              'queued',
              'running',
              'failed',
              'cancelled',
              'succeeded',
              'reconciliation_required',
            ]),
            error: z.string().nullable(),
            attempt: z.number().int(),
            expires_at: z.string(),
            data: z.string().max(699052).nullable(),
            receipt: z
              .object({
                mime: z.enum([
                  'audio/wav',
                  'image/png',
                  'video/mp4',
                  'text/plain',
                  'application/x-subrip',
                  'text/vtt',
                ]),
                sha256: z.string().regex(/^[a-f0-9]{64}$/),
                source_token: z
                  .string()
                  .regex(/^[a-f0-9]{64}$/)
                  .nullish(),
                source_sha256: z
                  .string()
                  .regex(/^[a-f0-9]{64}$/)
                  .nullish(),
                caption_source_token: z
                  .string()
                  .regex(/^[a-f0-9]{64}$/)
                  .nullish(),
                caption_sha256: z
                  .string()
                  .regex(/^[a-f0-9]{64}$/)
                  .nullish(),
                operation: z.string().max(64).nullish(),
                bytes: z.number().int().min(44).max(524288),
                model_digest: z.string(),
                revision: z.string(),
                device: z.string(),
                seed: z.number().int(),
              })
              .strict()
              .nullable(),
          })
          .strict(),
      )
      .max(20),
  })
  .strict();
export type NeuralView = z.infer<typeof neuralView>;
export const workflowCommand = z.discriminatedUnion('operation', [
  z
    .object({
      ...scope,
      operation: z.literal('neural_media'),
      action: z.enum(['submit', 'list', 'read', 'cancel', 'erase']),
      query: z.string().trim().min(1).max(100).optional(),
      id: id.optional(),
      route: neuralRoute.optional(),
      source: z
        .string()
        .regex(/^[0-9a-f]{64}$/)
        .optional(),
      caption_source: z
        .string()
        .regex(/^[0-9a-f]{64}$/)
        .optional(),
      seed: z.number().int().min(0).max(2147483647).optional(),
      prompt: z.string().min(1).max(512).optional(),
      consent: z.boolean().optional(),
    })
    .strict(),
  z
    .object({
      ...scope,
      operation: z.literal('media_render'),
      action: z.enum(['submit', 'list', 'read', 'cancel', 'erase']),
      id: id.optional(),
      design: renderDesign.optional(),
      consent: z.literal(true).optional(),
    })
    .strict(),
  z
    .object({
      ...scope,
      operation: z.literal('speech'),
      action: z.enum(['submit', 'list', 'erase', 'cancel']),
      id: id.optional(),
      path: audioPath.optional(),
      consent: z.literal(true).optional(),
    })
    .strict(),
  z.object({ ...scope, operation: z.literal('media_list') }).strict(),
  z
    .object({
      ...scope,
      operation: z.literal('media_reserve'),
      title: z.string().min(1).max(120),
      mime: z.enum([
        'image/png',
        'image/jpeg',
        'image/webp',
        'image/bmp',
        'audio/wav',
        'audio/mpeg',
        'audio/aiff',
        'audio/flac',
        'audio/ogg',
        'audio/mp4',
        'video/mp4',
        'video/webm',
        'video/quicktime',
        'video/x-matroska',
        'text/vtt',
        'application/x-subrip',
      ]),
    })
    .strict(),
  z.object({ ...scope, operation: z.literal('list') }).strict(),
  z.object({ ...scope, operation: z.literal('catalog') }).strict(),
  z
    .object({ ...target, operation: z.literal('submit'), plan: planSchema })
    .strict(),
  z.object({ ...target, operation: z.literal('progress') }).strict(),
  z.object({ ...target, operation: z.literal('read') }).strict(),
  z.object({ ...target, operation: z.literal('cancel') }).strict(),
]);
const branch = z
  .object({
    also: z.array(z.number().int().min(0).max(5)).min(1).max(5).nullish(),
    parent: z.number().int().min(0).max(5),
    action: z.enum(['objective', 'text_stats', 'sha256']),
    goal: z.string().max(400).nullish(),
    when: z.enum(['complete', 'partial']).optional(),
  })
  .strict();
export type ScheduleBranch = z.infer<typeof branch>;
export const scheduleHistory = z
  .object({
    ...target,
    actor_id: id,
    before: id.nullable(),
    more: z.boolean(),
    events: z
      .array(
        z
          .object({
            job_id: id,
            created_at: z.string(),
            steps: z
              .array(
                z
                  .object({
                    kind: z.enum([
                      'workflow',
                      'objective',
                      'branch',
                      'answer_tool',
                    ]),
                    ordinal: z.number().int().min(0).max(7),
                    job_id: id.nullable(),
                    outcome: z.string().min(1).max(40),
                    state: z.string().min(1).max(40).nullable(),
                    cancel_requested: z.boolean(),
                  })
                  .strict(),
              )
              .min(1)
              .max(8),
          })
          .strict(),
      )
      .max(10),
  })
  .strict()
  .refine(
    (page) =>
      (!page.more || page.events.length === 10) &&
      new Set(page.events.map((row) => row.job_id)).size ===
        page.events.length &&
      page.events.every(
        (row) =>
          row.job_id !== page.before && row.steps[0]?.job_id === row.job_id,
      ),
  );
export const scheduleCommand = z.discriminatedUnion('operation', [
  z
    .object({
      ...target,
      operation: z.literal('history'),
      before: id.optional(),
    })
    .strict(),
  z.object({ ...scope, operation: z.literal('list') }).strict(),
  z
    .object({
      ...target,
      operation: z.literal('create'),
      title: z.string().min(1).max(120),
      objective_node: z.string().max(40).optional(),
      objective: z.string().max(600).optional(),
      branches: z.array(branch).min(1).max(6).optional(),
      objective_consent: z.literal(true).optional(),
      answer_tool: z.enum(['sha256', 'text_stats']).optional(),
      plan: planSchema,
      trigger_kind: z.enum(['interval', 'webhook']),
      interval_minutes: z.number().int().min(15).max(1440).nullable(),
      max_runs: z.number().int().min(1).max(100),
      consent: z.literal(true),
    })
    .strict(),
  z
    .object({
      ...target,
      operation: z.literal('pause'),
      revision: z.number().int().min(1).max(2147483647),
    })
    .strict(),
  z
    .object({
      ...target,
      operation: z.literal('resume'),
      revision: z.number().int().min(1).max(2147483647),
    })
    .strict(),
  z
    .object({
      ...target,
      operation: z.literal('halt'),
      revision: z.number().int().min(1).max(2147483647),
      consent: z.literal(true),
    })
    .strict(),
  z
    .object({
      ...target,
      operation: z.literal('revoke'),
      revision: z.number().int().min(1).max(2147483647),
    })
    .strict(),
  z
    .object({ ...target, operation: z.literal('trigger'), event_id: id })
    .strict(),
]);
export const workflowCatalog = z
  .object({
    ...scope,
    tools: z
      .array(
        z
          .object({
            name: z.enum(toolNames),
            description: z.string().max(200),
            fields: z.array(z.string().max(40)).max(8),
            agent_grant: z.boolean(),
            external_effect: z.literal(false),
            input_bytes: z.number().int().positive().max(16384),
          })
          .strict(),
      )
      .max(16),
    templates: z
      .array(
        z
          .object({
            id: z.enum(['text-summary', 'json-inventory']),
            title: z.string().min(1).max(80),
            version: z.literal(1),
            plan: planSchema,
          })
          .strict(),
      )
      .max(2),
    local_specialties: z
      .object({
        analyze: z.string().max(200).optional(),
        outline: z.string().max(200).optional(),
        critique: z.string().max(200).optional(),
        compose: z.string().max(200).optional(),
      })
      .strict(),
  })
  .strict();
export type WorkflowCatalog = z.infer<typeof workflowCatalog>;
export const workflowRun = z
  .object({
    ...target,
    actor_id: id,
    resource_id: id,
    kind: z.literal('workflow_run'),
    state: z.enum([
      'queued',
      'running',
      'succeeded',
      'failed',
      'cancelled',
      'reconciliation_required',
    ]),
    attempt: z.number().int().min(0).max(5),
    max_attempts: z.number().int().min(1).max(5),
    fence: z.number().int().nonnegative().max(Number.MAX_SAFE_INTEGER),
    deadline: z.string(),
    lease_until: z.string().nullable(),
    effect_started: z.boolean(),
    cancel_requested: z.boolean(),
    result: z.record(z.string(), z.unknown()).nullable(),
    error_code: z.string().nullable(),
  })
  .strict()
  .refine((row) => row.resource_id === row.id);
export const workflowSchedule = z
  .object({
    branches: z.array(branch).min(1).max(6).nullish(),
    branch_runs: z
      .array(
        z
          .object({
            ordinal: z.number().int().min(1).max(6),
            job: id.nullable(),
            state: z.string().max(40).nullable(),
            outcome: z.string().max(40),
          })
          .strict(),
      )
      .max(6)
      .nullish(),
    ...target,
    actor_id: id,
    title: z.string().max(120),
    plan: planSchema,
    objective_node: z.string().max(40).nullish(),
    objective: z.string().max(600).nullish(),
    answer_tool: z.enum(['sha256', 'text_stats']).nullish(),
    answer_job: id.nullish(),
    answer_outcome: z.string().max(40).nullish(),
    objective_job: id.nullish(),
    objective_outcome: z.string().max(40).nullish(),
    trigger_kind: z.enum(['interval', 'webhook']),
    interval_minutes: z.number().int().min(15).max(1440).nullable(),
    max_runs: z.number().int().min(1).max(100),
    runs_created: z.number().int().min(0).max(100),
    state: z.enum(['active', 'paused', 'finished', 'revoked', 'expired']),
    revision: z.number().int().min(1).max(2147483647),
    next_at: z.string().nullable(),
    last_job_id: id.nullable(),
    last_outcome: z
      .enum(['queued', 'capacity_skipped', 'revoked', 'expired'])
      .nullable(),
    created_at: z.string(),
    expires_at: z.string(),
  })
  .strict()
  .refine(
    (s) =>
      s.runs_created <= s.max_runs &&
      (s.trigger_kind === 'interval') === (s.interval_minutes !== null),
  );
export const cancelStatus = z
  .object({
    status: z.enum([
      'CANCEL_REQUESTED',
      'CANCELLED',
      'SUCCEEDED',
      'FAILED',
      'RECONCILIATION_REQUIRED',
    ]),
  })
  .strict();
export type WorkflowCommand = z.infer<typeof workflowCommand>;
export type ScheduleCommand = z.infer<typeof scheduleCommand>;
export type WorkflowNode = z.infer<typeof workflowNode>;
export type WorkflowRun = z.infer<typeof workflowRun>;
export type WorkflowSchedule = z.infer<typeof workflowSchedule>;
