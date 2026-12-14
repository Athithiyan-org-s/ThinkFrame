import { z } from 'zod';

const id = z.string().uuid();
const scope = { workspace_id: id };
const mode = z.enum(['chat', 'team']);
const prompt = z.string().min(1).max(8000);
const maxOutput = z.number().int().min(1).max(512);

export const agentPolicy=z.object({
  roles:z.array(z.enum(['analyze','outline','compose','critique'])).max(4),
  support_tokens:z.number().int().min(0).max(768),parallelism:z.number().int().min(1).max(2),
}).strict().refine(p=>new Set(p.roles).size===p.roles.length);
export type AgentPolicy=z.infer<typeof agentPolicy>;
const answerGrant = z.object({ agent: z.enum(['answer','analyze','compose','outline','critique']), tool: z.enum(['sha256','text_stats','line_diff']) }).strict();
export type ToolAgent = z.infer<typeof answerGrant>['agent'];
const repositoryGrant=z.object({
  agent:z.enum(['answer','analyze']),tool:z.literal('github_public'),consent:z.literal(true),
  revision:z.number().int().min(0).max(2147483646),snapshot:z.string().regex(/^[a-f0-9]{64}$/),
}).strict();
const doi=z.string().regex(/^10\.[0-9]{4,9}\/[A-Za-z0-9][A-Za-z0-9._():;-]{0,159}$/);
const citationGrant=z.object({
  agent:z.enum(['answer','analyze']),tool:z.enum(['crossref_work','datacite_record']),consent:z.literal(true),doi,
}).strict();
const observedGrant=answerGrant.extend({tool:z.enum(['sha256','text_stats','line_diff','github_public','crossref_work','datacite_record'])});
export const toolHistory=z.array(observedGrant.extend({
  id, actor_id:id, workspace_id:id, created_at:z.string(),
  state:z.enum(['requested','returned','rejected']),
  objective_id:id.nullish(), agent_id:z.string().regex(/^[a-z][a-z0-9_-]{0,23}$/).nullish(),
  payload_digest:z.string().regex(/^[a-f0-9]{64}$/).nullish(), dispatched_at:z.string().nullish(),
}).strict()).max(50);
export type AnswerTool = z.infer<typeof answerGrant>['tool'];

export const evidencePreview=z.object({...scope,id,actor_id:id,prompt:z.string().min(1).max(2000),
  digest:z.string().regex(/^[0-9a-f]{64}$/)}).strict();
export const localCommand = z.discriminatedUnion('operation', [
  z.object({ ...scope,operation:z.literal('evidence_preview'),id,sources:z.array(id).min(1).max(3),
    objective:z.string().min(1).max(400),consent:z.literal(false)}).strict(),
  z.object({ ...scope, operation:z.literal('released_evidence'),id,digest:z.string().regex(/^[0-9a-f]{64}$/), sources:z.array(id).min(1).max(3),
    objective:z.string().min(1).max(400), consent:z.literal(true) }).strict(),
  z.object({ ...scope, operation:z.literal('workflow_objective'), id, workflow_id:id,
    node:z.string().regex(/^[a-z][a-z0-9_-]{0,39}$/), objective:z.string().min(1).max(600),
    consent:z.literal(true) }).strict(),
  z.object({ ...scope, operation: z.literal('tool_history') }).strict(),
  z.object({ ...scope, operation: z.literal('list') }).strict(),
  z.object({
    ...scope, operation: z.literal('submit'), id, mode, policy:agentPolicy.optional(), grant:answerGrant.optional(),
    collection:z.string().min(1).max(80).optional(), use_documents:z.boolean().optional(), use_memories:z.boolean().optional(),
    prompt: prompt.max(4000), max_output: maxOutput, parent_id: id.nullable(),
  }).strict(),
  z.object({
    ...scope, operation: z.literal('direct'), mode, policy:agentPolicy.optional(), prompt, grant: z.union([answerGrant,repositoryGrant,citationGrant]).optional(),
    collection:z.string().min(1).max(80).optional(), max_output: maxOutput, use_documents: z.boolean(), use_memories: z.boolean(),
    task: z.enum(['research','coding','documents','data','creative']).optional(), data_csv: z.string().max(16384).optional(),
  }).strict(),
  z.object({ ...scope, operation: z.literal('read'), id }).strict(),
  z.object({ ...scope, operation: z.literal('cancel'), id }).strict(),
  z.object({ ...scope, operation: z.literal('revoke_tool'), id, consent:z.literal(true) }).strict(),
  z.object({ ...scope, operation: z.literal('forget'), id }).strict(),
]);
export type LocalCommand = z.infer<typeof localCommand>;

const taskId = z.string().regex(/^[a-z][a-z0-9_-]{0,23}$/);
const step = z.object({
  role: z.enum(['chat', 'draft', 'review', 'finalize', 'analyze', 'outline', 'critique', 'compose']),
  text: z.string().max(1800),
  prompt_tokens: z.number().int().min(0).max(4096),
  completion_tokens: maxOutput,
  task_id: taskId.optional(),
  after: z.array(taskId).max(3).optional(),
}).strict();
const result = z.object({
  model: z.literal('thinkframe-local'),
  text: z.string().min(1).max(32768),
  finish_reason: z.enum(['stop', 'length']),
  prompt_tokens: z.number().int().min(0).max(4096),
  completion_tokens: maxOutput,
  cost_status: z.literal('local_no_provider_charge'),
}).strict();

const planned = result.extend({
  structured: z.boolean().nullish(),
  steps: z.array(step).min(1).max(4),
  total_prompt_tokens: z.number().int().min(0).max(16384),
  total_completion_tokens: z.number().int().min(1).max(1280),
  planning: z.object({
    prompt_tokens: z.number().int().min(0).max(4096),
    completion_tokens: z.number().int().min(1).max(256),
  }).strict().optional(),
  incomplete_tasks: z.array(taskId).min(1).max(3).optional(),
}).strict().superRefine((value, ctx) => {
  const final = value.steps[value.steps.length - 1];
  const incomplete = new Set(value.incomplete_tasks);
  const done = new Set<string>();
  const validGraph = value.steps.every((item) => {
    if (!item.task_id || !item.after || incomplete.has(item.task_id) || done.has(item.task_id) ||
        item.after.some((id) => !done.has(id) && !(item === final && incomplete.has(id)))) return false;
    done.add(item.task_id);
    return true;
  });
  const historical = value.steps.every((item) => item.task_id === undefined && item.after === undefined) &&
    ['chat', 'draft,review,finalize'].includes(value.steps.map((item) => item.role).join(',')) &&
    !value.planning && !value.incomplete_tasks;
  const totalOutput = value.steps.reduce(
    (total, item) => total + item.completion_tokens, value.planning?.completion_tokens ?? 0,
  );
  const totalInput = value.steps.reduce(
    (total, item) => total + item.prompt_tokens, value.planning?.prompt_tokens ?? 0,
  );
  if ((value.structured && (value.planning || historical)) || done.size+incomplete.size>(value.structured?4:3) ||
      (!historical && (!validGraph || final.task_id !== 'answer' ||
        final.after?.length !== done.size + incomplete.size - 1)) ||
      totalOutput !== value.total_completion_tokens || totalInput !== value.total_prompt_tokens ||
      final.completion_tokens !== value.completion_tokens || final.prompt_tokens !== value.prompt_tokens) {
    ctx.addIssue({ code: 'custom', message: 'Invalid objective result' });
  }
});

export const localResult = z.union([planned, result]);
export const dataProfile = z.object({
  rows:z.number().int().min(1).max(250),
  columns:z.array(z.object({
    name:z.string().min(1).max(40), missing:z.number().int().min(0).max(250),
    numeric:z.number().int().min(0).max(250), other:z.number().int().min(0).max(250),
    minimum:z.string().nullable().optional(), maximum:z.string().nullable().optional(), mean:z.string().nullable().optional(),
  }).strict()).min(1).max(12),
}).strict().refine(p=>p.columns.every(c=>c.missing+c.numeric+c.other===p.rows));
export const directResult = z.object({
  tool_activity: observedGrant.extend({
    invocation_id: id, data: z.union([
      z.object({doi,title:z.string().min(1).max(300),publisher:z.string().max(140).optional(),
        authors:z.string().max(290).optional(),year:z.number().int().min(1000).max(9999).optional(),
        snapshot:z.string().regex(/^[a-f0-9]{64}$/)}).strict(),
      z.object({repositories:z.number().int().min(1).max(5),snapshot:z.string().regex(/^[a-f0-9]{64}$/)}).strict(),
      z.object({added:z.number().int().min(0).max(512),removed:z.number().int().min(0).max(512),
        unchanged:z.number().int().min(0).max(512)}).strict(),
      z.object({sha256:z.string().regex(/^[a-f0-9]{64}$/)}).strict(),
      z.object({bytes:z.number(),characters:z.number(),lines:z.number(),words:z.number()}).strict(),
    ]),
  }).strict().optional(),
  data_profile:dataProfile.optional(),
  result: localResult,
  documents: z.array(z.object({
    document_id: id,
    revision: z.string().regex(/^[a-f0-9]{64}$/),
    ordinal: z.number().int().min(0).max(511),
  }).strict()).max(4),
  memory_ids: z.array(id).max(2),
}).strict();
export type DirectResult = z.infer<typeof directResult>;

export const localRun = z.object({
  policy:agentPolicy.nullish(),
  grant:answerGrant.nullish(), tool_invocation:id.nullish(),
  tool_state:z.enum(['requested','returned','rejected']).nullish(),
  tool_task_id:z.string().regex(/^[a-z][a-z0-9_-]{0,23}$/).nullish(),
  tool_payload_digest:z.string().regex(/^[a-f0-9]{64}$/).nullish(),
  tool_dispatched_at:z.string().nullish(), tool_revoked_at:z.string().nullish(),
  id,
  workspace_id: id,
  actor_id: id,
  resource_id: id,
  kind: z.literal('local_chat'),
  state: z.enum(['queued','running','succeeded','failed','cancelled','reconciliation_required']),
  attempt: z.number().int().min(0).max(5),
  max_attempts: z.number().int().min(1).max(5),
  fence: z.number().int().min(0).max(Number.MAX_SAFE_INTEGER),
  deadline: z.string(),
  lease_until: z.string().nullable(),
  effect_started: z.boolean(),
  cancel_requested: z.boolean(),
  result: planned.nullable(),
  error_code: z.string().nullable(),
  mode,
  prompt: z.string().min(1).max(4000),
  max_output: maxOutput,
  parent_id: id.nullable(),
  expires_at: z.string(),
  created_at: z.string(),
  knowledge_refs: z.array(z.object({
    kind:z.enum(['document','memory']), id, digest:z.string().regex(/^[a-f0-9]{64}$/),
    revision:z.string().regex(/^[a-f0-9]{64}$/).nullish(), ordinal:z.number().int().min(0).max(511).nullish(),
  }).strict()).min(1).max(6).nullish(),
  activity: z.array(z.object({
    id: taskId, role: step.shape.role,
    state: z.enum(['pending', 'running', 'completed', 'incomplete', 'skipped']),
  }).strict()).min(1).max(4).nullish(),
}).strict().superRefine((row, ctx) => {
  const r = row.result;
  if (row.id !== row.resource_id ||
      ((row.state === 'succeeded') !== (r !== null)) ||
      (r && (new TextEncoder().encode(r.text).length > 12000 || r.completion_tokens > row.max_output)))
    ctx.addIssue({ code: 'custom', message: 'Invalid local run' });
});
export const localHistory = z.array(localRun).max(10);
export const localCancel = z.object({
  status: z.enum(['CANCEL_REQUESTED','CANCELLED','SUCCEEDED','FAILED','RECONCILIATION_REQUIRED']),
}).strict();
export const localForget = z.object({ removed: z.boolean() }).strict();
export type LocalRun = z.infer<typeof localRun>;
