import { z } from 'zod';
import {
  deliveryCommand,
  inboxSchema,
  boardAction,
  boardView,
  libraryCommand,
  versions,
} from '@/lib/library';
import { createSupabaseServerClient } from '@/server/supabase/server';
import { configuredSameOrigin } from '@/server/request-origin';
import { boundedText } from '@/server/ai/python-offline';
import { privateCoreOrigin } from '@/server/python-core';
import { localMode } from '@/server/ai/python-local';
import { workflowsAvailable } from '@/server/ai/python-workflows';

const installations = z
  .object({
    operation: z.literal('installations'),
    workspace_id: z.string().uuid(),
    kind: z.enum(['agent', 'workflow']),
    action: z.enum(['catalog', 'installed']),
    query: z.string().max(80),
    offset: z.number().int().min(0).max(30000),
    change: z
      .object({
        operation: z.enum(['install', 'upgrade', 'uninstall', 'detach']),
        id: z.string().uuid(),
        copy_id: z.string().uuid(),
        publisher: z.string().uuid(),
        source_id: z.string().uuid(),
        source_revision: z.number().int(),
        copy_revision: z.number().int(),
        fingerprint: z.string().regex(/^[0-9a-f]{64}$/),
        consent: z.literal(true),
      })
      .strict()
      .optional(),
  })
  .strict();
const headers = { 'Cache-Control': 'no-store' };
const fail = (status: number) =>
  Response.json(
    { error: 'Library operation unavailable' },
    { status, headers },
  );

export async function POST(request: Request) {
  if (!configuredSameOrigin(request, process.env.NEXT_PUBLIC_APP_URL))
    return fail(403);
  if (
    request.headers.get('content-type')?.split(';')[0]?.trim() !==
    'application/json'
  )
    return fail(400);
  try {
    const cmd = libraryCommand
      .or(boardAction)
      .or(deliveryCommand)
      .or(installations)
      .parse(JSON.parse(await boundedText(request, 65536)));
    if (cmd.kind === 'workflow' ? !workflowsAvailable() : !localMode())
      return fail(404);
    const client = await createSupabaseServerClient();
    const {
      data: { user },
      error,
    } = await client.auth.getUser();
    if (error || !user?.email_confirmed_at) return fail(401);
    const {
      data: { session },
      error: sessionError,
    } = await client.auth.getSession();
    if (sessionError || session?.user.id !== user.id) return fail(401);
    const response = await fetch(
      new URL(
        '/v1/library',
        privateCoreOrigin(process.env.PYTHON_CORE_URL ?? ''),
      ),
      {
        method: 'POST',
        body: JSON.stringify(cmd),
        redirect: 'error',
        cache: 'no-store',
        headers: {
          Authorization: 'Bearer ' + session.access_token,
          'Content-Type': 'application/json',
        },
        signal: AbortSignal.any([request.signal, AbortSignal.timeout(15000)]),
      },
    );
    if (response.status !== 200) {
      await response.body?.cancel();
      return fail(
        [400, 401, 403, 404, 409, 413, 422, 429].includes(response.status)
          ? response.status
          : 503,
      );
    }
    if (cmd.operation === 'installations') {
      const data = JSON.parse(await boundedText(response, 1048576));
      if (
        data.workspace_id !== cmd.workspace_id.toLowerCase() ||
        data.actor_id !== user.id ||
        data.kind !== cmd.kind ||
        !Array.isArray(data.entries) ||
        data.entries.length > 10
      )
        return fail(502);
      for (const item of data.entries) {
        if (
          item.grants_inherited !== false ||
          (item.publication &&
            (item.publication.workspace_id !== data.workspace_id ||
              item.publication.kind !== data.kind ||
              item.publication.published !== true))
        )
          return fail(502);
      }
      return Response.json({ data }, { headers });
    }
    if (cmd.operation === 'delivery') {
      const data = inboxSchema.parse(
        JSON.parse(await boundedText(response, 262144)),
      );
      if (
        data.workspace_id !== cmd.workspace_id.toLowerCase() ||
        data.actor_id !== user.id ||
        (data.body !== undefined && cmd.action !== 'review') ||
        (cmd.action !== 'list' &&
          (data.entries.length !== 1 ||
            data.entries[0]?.id !== cmd.id.toLowerCase())) ||
        data.entries.some(
          (row) =>
            row.workspace_id !== data.workspace_id ||
            (!data.admin && row.author !== user.id),
        )
      )
        return fail(502);
      const row = data.entries[0];
      if (
        cmd.action === 'request' &&
        (!row ||
          row.author !== user.id ||
          row.artifact !== cmd.artifact.toLowerCase() ||
          row.revision !== cmd.revision ||
          row.host !== cmd.host ||
          row.objective_id !== cmd.objective_id?.toLowerCase() ||
          row.agent_id !== cmd.agent_id ||
          row.external_action !== cmd.external_action)
      )
        return fail(502);
      if (
        'digest' in cmd &&
        (!row ||
          row.digest !== cmd.digest ||
          row.host !== cmd.host ||
          row.binding_digest !== cmd.binding_digest ||
          row.external_action !== cmd.external_action)
      )
        return fail(502);
      return Response.json({ data }, { headers });
    }
    if (cmd.operation === 'board') {
      const data = boardView.parse(
        JSON.parse(await boundedText(response, 2 * 1024 * 1024)),
      );
      if (
        data.workspace_id !== cmd.workspace_id.toLowerCase() ||
        data.actor_id !== user.id ||
        data.edits?.some(
          (edit) =>
            ![edit.author, edit.proposer].includes(user.id) ||
            !data.members?.includes(edit.author) ||
            !data.members?.includes(edit.proposer),
        ) ||
        data.artifacts?.some(
          (row) =>
            row.workspace_id !== data.workspace_id ||
            row.kind !== 'artifact' ||
            !data.members?.includes(row.actor_id),
        ) ||
        (cmd.board &&
          data.boards.some((row) => row.id !== cmd.board?.toLowerCase()))
      )
        return fail(502);
      return Response.json({ data }, { headers });
    }
    const data = versions.parse(
      JSON.parse(await boundedText(response, 2 * 1024 * 1024)),
    );
    if (
      data.some(
        (row) =>
          row.workspace_id !== cmd.workspace_id.toLowerCase() ||
          row.kind !== cmd.kind ||
          ('id' in cmd && row.id !== cmd.id.toLowerCase()) ||
          (cmd.operation === 'market'
            ? !row.published
            : row.actor_id !== user.id),
      )
    )
      return fail(502);
    return Response.json({ data }, { headers });
  } catch {
    return fail(503);
  }
}
