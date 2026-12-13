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
