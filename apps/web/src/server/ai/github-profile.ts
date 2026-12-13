import 'server-only';
import { z } from 'zod';
import { createSupabaseServerClient } from '@/server/supabase/server';
import { privateCoreOrigin } from '@/server/python-core';
import { boundedText } from '@/server/ai/python-offline';

const status = z.object({
  auto_sync:z.boolean(), failures:z.number().int().min(0).max(3),
  workspace_id:z.string().uuid(), revision:z.number().int().nonnegative(),
  login:z.string().regex(/^[a-zA-Z0-9-]{1,39}$/).nullable(),
  public_repos:z.number().int().nonnegative().nullable(),
  synced_at:z.string().nullable(), authorize_url:z.string().max(2048).nullable(),
}).strict();

export async function githubProfile(command: {workspace_id:string; operation:string; revision?:number | undefined; state?:string; code?:string}) {
  if (process.env.THINKFRAME_GITHUB_PROFILE_ENABLED !== 'true') throw Error();
  const client = await createSupabaseServerClient();
  const {data:{user}, error} = await client.auth.getUser();
  if (error || !user?.email_confirmed_at) throw Error();
  const {data:{session}, error:sessionError} = await client.auth.getSession();
  if (sessionError || !session || session.user.id !== user.id) throw Error();
  const response = await fetch(new URL('/v1/github-profile', privateCoreOrigin(process.env.PYTHON_CORE_URL ?? '')), {
    method:'POST', cache:'no-store', redirect:'error', signal:AbortSignal.timeout(20000),
    headers:{Authorization:'Bearer '+session.access_token,'Content-Type':'application/json'},
    body:JSON.stringify(command),
  });
  if (!response.ok) { await response.body?.cancel(); throw Error(); }
  const data = status.parse(JSON.parse(await boundedText(response,8192)));
  if (data.workspace_id !== command.workspace_id.toLowerCase() ||
      (command.operation === 'start') !== Boolean(data.authorize_url)) throw Error();
  return data;
}
