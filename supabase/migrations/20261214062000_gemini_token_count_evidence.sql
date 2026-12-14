-- Attach provider token-count evidence to the existing Gemini quota reservation.
-- This is evidence about a preflight only, not an execution receipt or permission.
begin;

alter table public.ai_free_quota_reservations
  add column provider_token_count_status text not null default 'not_attempted'
    check(provider_token_count_status in ('not_attempted','exact','unavailable')),
  add column provider_token_count_evidence jsonb,
  add column provider_token_count_evidence_digest text
    check(provider_token_count_evidence_digest is null or provider_token_count_evidence_digest ~ '^[a-f0-9]{64}$'),
  add column provider_token_count_recorded_at timestamptz,
  add constraint ai_free_provider_token_count_binding check(
    (provider_token_count_status='not_attempted'
      and provider_token_count_evidence is null
      and provider_token_count_evidence_digest is null
      and provider_token_count_recorded_at is null)
    or
    (provider_token_count_status in ('exact','unavailable')
      and jsonb_typeof(provider_token_count_evidence)='object'
      and provider_token_count_evidence_digest is not null
      and provider_token_count_recorded_at is not null
      and provider_token_count_evidence->>'request_id'=request_id::text
      and provider_token_count_evidence->>'model_id'=model_id
      and provider_token_count_evidence->>'credential_id'=credential_id::text
      and provider_token_count_evidence->>'workspace_id'=workspace_id::text
      and provider_token_count_evidence->>'actor_id'=user_id::text
      and provider_token_count_evidence->>'status'=provider_token_count_status)
  );

create function private.guard_provider_token_count_immutability()
returns trigger language plpgsql set search_path='' as $$
begin
  if (old.provider_token_count_status,old.provider_token_count_evidence,
      old.provider_token_count_evidence_digest,old.provider_token_count_recorded_at)
     is distinct from
     (new.provider_token_count_status,new.provider_token_count_evidence,
      new.provider_token_count_evidence_digest,new.provider_token_count_recorded_at)
     and old.provider_token_count_status<>'not_attempted' then
    raise exception 'Provider token-count evidence is immutable' using errcode='23505';
  end if;
  return new;
end
$$;
create trigger ai_free_provider_token_count_immutable
  before update on public.ai_free_quota_reservations
  for each row execute function private.guard_provider_token_count_immutability();

create function public.record_gemini_token_count_evidence(
  p_id uuid,p_worker uuid,p_fence bigint,p_evidence jsonb
) returns jsonb language plpgsql security definer set search_path='' as $$
declare
  q public.ai_free_quota_reservations%rowtype;
  a public.ai_free_accounts%rowtype;
  j private.durable_jobs%rowtype;
  r private.gemini_chat_runs%rowtype;
  manifest jsonb;
  root_id uuid;
  node text;
  status text;
  evidence jsonb;
  evidence_digest text;
  now_at timestamptz:=clock_timestamp();
  exact_count bigint;
begin
  if p_id is null or p_worker is null or p_fence is null or p_fence<1
    or jsonb_typeof(p_evidence) is distinct from 'object'
    or not (p_evidence ?& array['status','method','request_digest','response_digest',
      'counted_tokens','counted_at','modality','coverage','model_revision',
      'credential_revision','route_revision','unavailable_reason'])
    or p_evidence-array['status','method','request_digest','response_digest',
      'counted_tokens','counted_at','modality','coverage','model_revision',
      'credential_revision','route_revision','unavailable_reason']<>'{}'::jsonb then
    raise exception 'Invalid provider token-count evidence' using errcode='22023';
  end if;
  status:=p_evidence->>'status';
  if status not in ('exact','unavailable')
    or coalesce(p_evidence->>'request_digest','') !~ '^[a-f0-9]{64}$'
    or coalesce(p_evidence->>'route_revision','') !~ '^[a-f0-9]{64}$'
    or jsonb_typeof(p_evidence->'coverage') is distinct from 'array'
    or jsonb_typeof(p_evidence->'counted_at') is distinct from 'string'
    or jsonb_typeof(p_evidence->'modality') is distinct from 'string'
    or p_evidence->>'method' is distinct from 'models.countTokens.generateContentRequest'
    or p_evidence->>'modality' is distinct from 'text_only' then
    raise exception 'Invalid provider count identity' using errcode='22023';
  end if;
  if status='exact' then
    if coalesce(p_evidence->>'response_digest','') !~ '^[a-f0-9]{64}$'
      or jsonb_typeof(p_evidence->'counted_tokens') is distinct from 'number'
      or coalesce(p_evidence->>'counted_tokens','') !~ '^[0-9]{1,16}
      or p_evidence->'unavailable_reason' is distinct from 'null'
      or p_evidence->'coverage' is distinct from '["contents","systemInstruction"]'::jsonb then
      raise exception 'Incomplete exact provider count' using errcode='22023';
    end if;
    exact_count:=(p_evidence->>'counted_tokens')::bigint;
  else
    if p_evidence->'response_digest' is distinct from 'null'
      or p_evidence->'counted_tokens' is distinct from 'null'
      or coalesce(p_evidence->>'unavailable_reason','') not in
        ('unsupported_or_unavailable','provider_shape_unsupported') then
      raise exception 'Invalid unavailable provider count' using errcode='22023';
    end if;
    exact_count:=null;
  end if;
  if (p_evidence->>'counted_at')::timestamptz>now_at
    or (p_evidence->>'counted_at')::timestamptz<now_at-interval '2 minutes' then
    raise exception 'Stale provider token-count evidence' using errcode='22023';
  end if;

  select * into strict a from public.ai_free_accounts where id=(
    select account_id from public.ai_free_quota_reservations where request_id=p_id
  ) for update;
  select * into strict q from public.ai_free_quota_reservations where request_id=p_id for update;
  select * into strict j from private.durable_jobs
    where id=p_id and worker_id=p_worker and fence=p_fence and kind='gemini_chat'
      and state='running' and lease_until>now_at and deadline>now_at
      and cancel_requested_at is null and effect_started_at is null
    for update;
  select * into strict r from private.gemini_chat_runs where id=p_id;
  if q.execution_state<>'claimed' or q.claimed_until is null or q.claimed_until<=now_at
    or q.reserved_until<=now_at or q.model_id not like 'models/%'
    or (q.workspace_id,q.user_id,q.credential_id,q.model_id)
       is distinct from (j.workspace_id,j.actor_id,a.credential_id,r.model_id)
    or (r.account_id,r.credential_id,r.model_id)
       is distinct from (a.id,a.credential_id,q.model_id)
    or a.provider_id is distinct from 'gemini'
    or a.credential_verified_at is null
    or (p_evidence->>'credential_revision')::timestamptz is distinct from a.credential_verified_at then
    raise exception 'Provider count reservation binding changed' using errcode='42501';
  end if;
  if coalesce(p_evidence->>'model_id','') is distinct from q.model_id
    or (p_evidence->>'model_revision')::timestamptz is distinct from (
      select verified_at from public.ai_model_free_evidence where id=q.evidence_id
    ) then
    raise exception 'Provider count model revision changed' using errcode='42501';
  end if;
  root_id:=coalesce(r.objective_root_id,p_id);
  manifest:=private.hosted_objective_payload(r.prompt);
  node:=coalesce(r.objective_node,manifest->>'node','chat');

  evidence:=p_evidence || jsonb_build_object(
    'request_id',p_id,'account_id',a.id,'credential_id',a.credential_id,
    'workspace_id',j.workspace_id,'actor_id',j.actor_id,'root_id',root_id,
    'node',node,'reservation_id',q.request_id,
    'credential_revision',a.credential_verified_at,
    'model_revision',(select verified_at from public.ai_model_free_evidence where id=q.evidence_id),
    'counted_tokens',exact_count
  );
  evidence_digest:=encode(sha256(convert_to(evidence::text,'UTF8')),'hex');
  if q.provider_token_count_status<>'not_attempted' then
    if q.provider_token_count_evidence_digest=evidence_digest
      and q.provider_token_count_evidence=evidence then
      return jsonb_build_object('state','already_recorded','evidence_digest',evidence_digest,
        'status',q.provider_token_count_status);
    end if;
    raise exception 'Provider count evidence already bound to another payload' using errcode='23505';
  end if;
  update public.ai_free_quota_reservations set
    provider_token_count_status=status,
    provider_token_count_evidence=evidence,
    provider_token_count_evidence_digest=evidence_digest,
    provider_token_count_recorded_at=now_at
    where request_id=p_id and execution_state='claimed'
      and provider_token_count_status='not_attempted';
  if not found then raise exception 'Provider count evidence fence changed' using errcode='40001'; end if;
  return jsonb_build_object('state','recorded','evidence_digest',evidence_digest,'status',status);
end
$$;

revoke all on function private.guard_provider_token_count_immutability()
  from public,anon,authenticated,service_role;
revoke all on function public.record_gemini_token_count_evidence(uuid,uuid,bigint,jsonb)
  from public,anon,authenticated,service_role;
grant execute on function public.record_gemini_token_count_evidence(uuid,uuid,bigint,jsonb)
  to service_role;

commit;

      or (p_evidence->>'counted_tokens')::bigint>9007199254740991
      or p_evidence->'unavailable_reason' is distinct from 'null'
      or p_evidence->'coverage' is distinct from '["contents","systemInstruction"]'::jsonb then
      raise exception 'Incomplete exact provider count' using errcode='22023';
    end if;
    exact_count:=(p_evidence->>'counted_tokens')::bigint;
  else
    if p_evidence->'response_digest' is distinct from 'null'
      or p_evidence->'counted_tokens' is distinct from 'null'
      or coalesce(p_evidence->>'unavailable_reason','') not in
        ('unsupported_or_unavailable','provider_shape_unsupported') then
      raise exception 'Invalid unavailable provider count' using errcode='22023';
    end if;
    exact_count:=null;
  end if;
  if (p_evidence->>'counted_at')::timestamptz>now_at
    or (p_evidence->>'counted_at')::timestamptz<now_at-interval '2 minutes' then
    raise exception 'Stale provider token-count evidence' using errcode='22023';
  end if;

  select * into strict a from public.ai_free_accounts where id=(
    select account_id from public.ai_free_quota_reservations where request_id=p_id
  ) for update;
  select * into strict q from public.ai_free_quota_reservations where request_id=p_id for update;
  select * into strict j from private.durable_jobs
    where id=p_id and worker_id=p_worker and fence=p_fence and kind='gemini_chat'
      and state='running' and lease_until>now_at and deadline>now_at
      and cancel_requested_at is null and effect_started_at is null
    for update;
  select * into strict r from private.gemini_chat_runs where id=p_id;
  if q.execution_state<>'claimed' or q.claimed_until is null or q.claimed_until<=now_at
    or q.reserved_until<=now_at or q.model_id not like 'models/%'
    or (q.workspace_id,q.user_id,q.credential_id,q.model_id)
       is distinct from (j.workspace_id,j.actor_id,a.credential_id,r.model_id)
    or (r.account_id,r.credential_id,r.model_id)
       is distinct from (a.id,a.credential_id,q.model_id)
    or a.provider_id is distinct from 'gemini'
    or a.credential_verified_at is null
    or (p_evidence->>'credential_revision')::timestamptz is distinct from a.credential_verified_at then
    raise exception 'Provider count reservation binding changed' using errcode='42501';
  end if;
  if coalesce(p_evidence->>'model_id','') is distinct from q.model_id
    or (p_evidence->>'model_revision')::timestamptz is distinct from (
      select verified_at from public.ai_model_free_evidence where id=q.evidence_id
    ) then
    raise exception 'Provider count model revision changed' using errcode='42501';
  end if;
  root_id:=coalesce(r.objective_root_id,p_id);
  manifest:=private.hosted_objective_payload(r.prompt);
  node:=coalesce(r.objective_node,manifest->>'node','chat');

  evidence:=p_evidence || jsonb_build_object(
    'request_id',p_id,'account_id',a.id,'credential_id',a.credential_id,
    'workspace_id',j.workspace_id,'actor_id',j.actor_id,'root_id',root_id,
    'node',node,'reservation_id',q.request_id,
    'credential_revision',a.credential_verified_at,
    'model_revision',(select verified_at from public.ai_model_free_evidence where id=q.evidence_id),
    'counted_tokens',exact_count
  );
  evidence_digest:=encode(sha256(convert_to(evidence::text,'UTF8')),'hex');
  if q.provider_token_count_status<>'not_attempted' then
    if q.provider_token_count_evidence_digest=evidence_digest
      and q.provider_token_count_evidence=evidence then
      return jsonb_build_object('state','already_recorded','evidence_digest',evidence_digest,
        'status',q.provider_token_count_status);
    end if;
    raise exception 'Provider count evidence already bound to another payload' using errcode='23505';
  end if;
  update public.ai_free_quota_reservations set
    provider_token_count_status=status,
    provider_token_count_evidence=evidence,
    provider_token_count_evidence_digest=evidence_digest,
    provider_token_count_recorded_at=now_at
    where request_id=p_id and execution_state='claimed'
      and provider_token_count_status='not_attempted';
  if not found then raise exception 'Provider count evidence fence changed' using errcode='40001'; end if;
  return jsonb_build_object('state','recorded','evidence_digest',evidence_digest,'status',status);
end
$$;

revoke all on function private.guard_provider_token_count_immutability()
  from public,anon,authenticated,service_role;
revoke all on function public.record_gemini_token_count_evidence(uuid,uuid,bigint,jsonb)
  from public,anon,authenticated,service_role;
grant execute on function public.record_gemini_token_count_evidence(uuid,uuid,bigint,jsonb)
  to service_role;

commit;
