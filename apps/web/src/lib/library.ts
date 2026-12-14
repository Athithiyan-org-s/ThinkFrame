import { agentPolicy } from './local-ai';
import { z } from 'zod';
import { planSchema } from './workflows';

const uuid = z.string().uuid();
const scope = {
  workspace_id: uuid,
  kind: z.enum(['agent', 'artifact', 'workflow']),
};
const target = {
  ...scope,
  id: uuid,
  revision: z.number().int().min(0).max(100),
};
const offset = z.number().int().min(0).max(30000).optional();
export const contentSchema = z.union([
  z.object({ plan: planSchema }).strict(),
  z
    .object({
      policy: agentPolicy.optional(),
      objective: z.string().min(1).max(2000),
      max_output: z.number().int().min(1).max(512),
    })
    .strict(),
  z
    .object({
      studio: z.enum(['creative', 'documents', 'coding', 'research', 'data']),
      text: z.string().min(1).max(12000),
    })
    .strict(),
]);
const asset = {
  ...target,
  project: z.string().trim().min(1).max(80),
  title: z.string().trim().min(1).max(100),
  content: contentSchema,
};
export const libraryCommand = z.union([
  z
    .object({ ...scope, operation: z.enum(['browse', 'market']), offset })
    .strict(),
  z
    .object({ ...scope, operation: z.literal('history'), id: uuid, offset })
    .strict(),
  z
    .object({ ...target, operation: z.enum(['delete', 'publish', 'withdraw']) })
    .strict(),
  z.object({ ...asset, operation: z.literal('save') }).strict(),
]);
export const versions = z
  .array(
    z
      .object({
        ...asset,
        actor_id: uuid,
        created_at: z.string(),
        published: z.boolean(),
      })
      .strict()
      .refine(
        (row) =>
          row.kind ===
          ('plan' in row.content
            ? 'workflow'
            : 'objective' in row.content
              ? 'agent'
              : 'artifact'),
      ),
  )
  .max(30);
export type Version = z.infer<typeof versions>[number];
export type LibraryCommand = z.infer<typeof libraryCommand>;

export const boardAction = z
  .object({
    workspace_id: uuid,
    kind: z.literal('artifact'),
    operation: z.literal('board'),
    action: z.enum([
      'list',
      'create',
      'read',
      'rename',
      'add',
      'remove',
      'task',
      'move',
      'discard',
      'share',
      'withdraw',
      'delete',
      'propose',
      'accept',
      'dismiss',
    ]),
    replacement: z.string().min(1).max(12000).optional(),
    board: uuid.optional(),
    revision: z.number().int().positive().optional(),
    person: uuid.optional(),
    title: z.string().trim().min(1).max(200).optional(),
    item: uuid.optional(),
    version: z.number().int().min(1).max(100).optional(),
    consent: z.literal(true).optional(),
    state: z.enum(['planned', 'active', 'done']).optional(),
    due: z
      .string()
      .regex(/^\d{4}-\d{2}-\d{2}$/)
      .optional(),
  })
  .strict();
export const boardView = z
  .object({
    workspace_id: uuid,
    actor_id: uuid,
    boards: z
      .array(
        z
          .object({
            id: uuid,
            name: z.string().max(80),
            owner_id: uuid,
            revision: z.number().int().positive(),
          })
          .strict(),
      )
      .max(100),
    edits: z
      .array(
        z
          .object({
            id: uuid,
            author: uuid,
            artifact: uuid,
            version: z.number().int().positive(),
            proposer: uuid,
            replacement: z.string().min(1).max(24000),
            created_at: z.string(),
          })
          .strict(),
      )
      .max(12)
      .optional(),
    members: z.array(uuid).max(25).optional(),
    artifacts: versions.optional(),
    tasks: z
      .array(
        z
          .object({
            id: uuid,
            title: z.string().max(200),
            assigned: uuid,
            due: z.string().nullish(),
            state: z.enum(['planned', 'active', 'done']),
          })
          .strict(),
      )
      .max(100)
      .optional(),
  })
  .strict();
export type BoardAction = z.infer<typeof boardAction>;
export type BoardView = z.infer<typeof boardView>;

const host = z
  .string()
  .max(253)
  .regex(/^[a-z0-9][a-z0-9.-]*\.[a-z]{2,63}$/);
const digest = z.string().regex(/^[0-9a-f]{64}$/);
const agentId = z.string().regex(/^[a-z][a-z0-9_-]{0,23}$/);
export const externalAction = z.enum([
  'create_work_item_v1',
  'publish_review_notice_v1',
]);
export type ExternalAction = z.infer<typeof externalAction>;
export const actionPaths: Record<ExternalAction, string> = {
  create_work_item_v1: '/thinkframe/work-items',
  publish_review_notice_v1: '/thinkframe/review-notices',
};
export function deliveryPath(effect?: ExternalAction) {
  return effect ? actionPaths[effect] : '/thinkframe/artifacts';
}
const delivery = {
  workspace_id: uuid,
  operation: z.literal('delivery'),
  kind: z.literal('artifact'),
};
export const deliveryCommand = z.union([
  z.object({ ...delivery, action: z.literal('list') }).strict(),
  z.object({ ...delivery, action: z.literal('review'), id: uuid }).strict(),
  z
    .object({
      ...delivery,
      action: z.literal('request'),
      id: uuid,
      host,
      artifact: uuid,
      revision: z.number().int().positive(),
      content: z.object({ studio: z.string(), text: z.string() }).strict(),
      consent: z.literal(true),
      objective_id: uuid.optional(),
      agent_id: agentId.optional(),
      external_action: externalAction.optional(),
    })
    .strict(),
  z
    .object({
      ...delivery,
      action: z.enum(['approve', 'reject', 'queue', 'revoke']),
      id: uuid,
      host,
      digest,
      binding_digest: digest.optional(),
      external_action: externalAction.optional(),
      consent: z.literal(true),
    })
    .strict(),
]);
export const inboxSchema = z
  .object({
    workspace_id: uuid,
    actor_id: uuid,
    admin: z.boolean(),
    destination: host.optional(),
    enabled_actions: z.array(externalAction).max(2).optional(),
    body: z.string().max(32000).optional(),
    entries: z
      .array(
        z
          .object({
            workspace_id: uuid,
            id: uuid,
            artifact: uuid,
            revision: z.number().int().positive(),
            host,
            author: uuid,
            digest,
            reviewer: uuid.optional(),
            saved_at: z.string(),
            created_at: z.string(),
            expires_at: z.string(),
            objective_id: uuid.optional(),
            agent_id: agentId.optional(),
            binding_digest: digest.optional(),
            external_action: externalAction.optional(),
            receipt_id: uuid.optional(),
            receipt_digest: digest.optional(),
            receipt_outcome: z.enum(['applied', 'not_applied']).optional(),
            receipt_observed_at: z.string().optional(),
            decided_at: z.string().optional(),
            queued_at: z.string().optional(),
            sent_at: z.string().optional(),
            closed_at: z.string().optional(),
            state: z.enum([
              'pending',
              'approved',
              'rejected',
              'revoked',
              'queued',
              'sending',
              'accepted',
              'unknown',
              'expired',
            ]),
          })
          .strict(),
      )
      .max(50),
  })
  .strict();
export type Inbox = z.infer<typeof inboxSchema>;
export type DeliveryCommand = z.infer<typeof deliveryCommand>;
