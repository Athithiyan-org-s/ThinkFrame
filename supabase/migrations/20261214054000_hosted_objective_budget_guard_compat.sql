-- Preserve ordinary scoped Gemini claims when no objective run is recorded.
-- A dangling objective dispatch remains fail-closed.
begin;

create or replace function private.hosted_objective_budget_guard(i uuid)
returns boolean language plpgsql volatile set search_path='' as $$
declare
  j private.durable_jobs%rowtype;
  r private.gemini_chat_runs%rowtype;
  manifest jsonb;
  root_id uuid;
  snapshot jsonb;
begin
  select * into j from private.durable_jobs where id=i;
  if not found or j.kind<>'gemini_chat' then return true; end if;

  select * into r from private.gemini_chat_runs where id=i;
  if not found then
    return not exists(
      select 1 from private.objective_dispatches where child=i
    );
  end if;

  root_id:=r.objective_root_id;
  if root_id is null then
    if exists(select 1 from private.objective_dispatches where child=i) then return false; end if;
    manifest:=private.hosted_objective_payload(r.prompt);
    if manifest is null then return true; end if;
    if manifest->>'root' is distinct from i::text then return false; end if;
    root_id:=i;
  end if;

  snapshot:=private.hosted_objective_budget_snapshot(j.workspace_id,j.actor_id,root_id,i);
  return coalesce((snapshot->>'within_limit')::boolean,false);
end $$;

commit;
