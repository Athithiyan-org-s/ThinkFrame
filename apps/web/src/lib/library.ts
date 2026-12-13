import { agentPolicy } from './local-ai';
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
  z.object({ policy:agentPolicy.optional(), objective: z.string().min(1).max(2000), max_output: z.number().int().min(1).max(512) }).strict(),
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

export const boardAction=z.object({
  workspace_id:uuid,kind:z.literal('artifact'),operation:z.literal('board'),
  action:z.enum(['list','create','read','rename','add','remove','task','move','discard','share','withdraw','delete']),
  board:uuid.optional(),revision:z.number().int().positive().optional(),person:uuid.optional(),
  title:z.string().trim().min(1).max(200).optional(),item:uuid.optional(),
  version:z.number().int().min(1).max(100).optional(),consent:z.literal(true).optional(),
  state:z.enum(['planned','active','done']).optional(),due:z.string().regex(/^\d{4}-\d{2}-\d{2}$/).optional(),
}).strict();
export const boardView=z.object({
  workspace_id:uuid,actor_id:uuid,
  boards:z.array(z.object({id:uuid,name:z.string().max(80),owner_id:uuid,revision:z.number().int().positive()}).strict()).max(100),
  members:z.array(uuid).max(25).optional(),artifacts:versions.optional(),
  tasks:z.array(z.object({id:uuid,title:z.string().max(200),assigned:uuid,due:z.string().nullish(),
    state:z.enum(['planned','active','done'])}).strict()).max(100).optional(),
}).strict();
export type BoardAction=z.infer<typeof boardAction>;
export type BoardView=z.infer<typeof boardView>;
