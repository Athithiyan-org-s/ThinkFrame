import { z } from 'zod';
const id = z.string().uuid();
const count = z.number().int().nonnegative();
const limit = count.max(100000).nullable();
const read = z.object({workspace_id:id}).strict();
export const policyRequest = z.union([read, read.extend({revision:count, daily_jobs:limit}).strict()]);
export const policyReport = read.extend({
  day: z.string(), can_edit:z.boolean(), revision:count, daily_jobs:limit, admissions:count,
  activity:z.array(z.object({
    kind:z.string(), retained:count, succeeded:count, failed:count, active:count, mean_completion_ms:count.nullable(),
  }).strict()).max(32),
  changes:z.array(z.object({
    revision:count, daily_jobs:limit, changed_at:z.string(), changed_by:id.nullable(),
  }).strict()).max(10),
}).strict();
export type PolicyReport = z.infer<typeof policyReport>;

export const statementRequest = z.union([read, read.extend({revision:count,issue_month:z.string().regex(/^[0-9]{4}-(0[1-9]|1[0-2])$/)}).strict(),read.extend({revision:count,enabled:z.boolean()}).strict()]);
const tokens = z.string().regex(/^[0-9]{1,20}$/);
const monthlyRecord=z.object({
    month:z.string().regex(/^[0-9]{4}-(0[1-9]|1[0-2])$/), receipts:count.positive(),
    input_tokens:tokens, output_tokens:tokens, total_tokens:tokens, cost_status:z.literal('zero_verified'),
}).strict();
export const statementResponse = read.extend({
  revision:count, enabled:z.boolean(), can_edit:z.boolean(),current_month:z.string(),
  statements:z.array(monthlyRecord).max(12),
  documents:z.array(z.object({id,month:z.string(),issued_at:z.string(),subscription_revision:count,
    summary:monthlyRecord}).strict()).max(120),
}).strict();
export type StatementResponse = z.infer<typeof statementResponse>;
