import { z } from 'zod';
import { planSchema } from './workflows';

const uuid = z.string().uuid();
const scope = {
  workspace_id: uuid,
  kind: z.enum(['agent', 'artifact', 'workflow']),
};
const target = { ...scope, id: uuid, revision: z.number().int().min(0).max(100) };
const offset = z.number().int().min(0).max(30000).optional();
export const contentSchema = z.union([
  z.object({ plan: planSchema }).strict(),
  z.object({ objective: z.string().min(1).max(2000), max_output: z.number().int().min(1).max(512) }).strict(),
  z.object({ studio: z.enum(['creative','documents','coding','research','data']), text: z.string().min(1).max(12000) }).strict(),
]);
const asset = {
  ...target, project: z.string().trim().min(1).max(80), title: z.string().trim().min(1).max(100),
  content: contentSchema,
};
export const libraryCommand = z.union([
  z.object({ ...scope, operation: z.enum(['browse','market']), offset }).strict(),
  z.object({ ...scope, operation: z.literal('history'), id: uuid, offset }).strict(),
  z.object({ ...target, operation: z.enum(['delete','publish','withdraw']) }).strict(),
  z.object({ ...asset, operation: z.literal('save') }).strict(),
]);
export const versions = z.array(z.object({
  ...asset, actor_id: uuid, created_at: z.string(), published: z.boolean(),
}).strict().refine(row => row.kind === ('plan' in row.content ? 'workflow' :
  'objective' in row.content ? 'agent' : 'artifact'))).max(30);
export type Version = z.infer<typeof versions>[number];
export type LibraryCommand = z.infer<typeof libraryCommand>;
