'use client';

import { useEffect, useRef, useState } from 'react';

type Item = {
  provider: string;
  model: string;
  state: string;
  reason: string;
  destination?: string;
  deployment?: unknown;
  health?: string;
  context?: number | null;
  remaining?: number;
  slots?: number;
  profile?: unknown;
  allocation?: string;
  prompt?: string;
  decision?: string;
  max_output: number;
  input_bound?: number;
  expires?: string;
  context_state?: string;
  context_profile?: {
    engine: string;
    advertised: number;
    configured: number;
    loaded: number;
    effective: number;
    slots: number;
  } | null;
  context_input_bound?: number;
  context_output_reserved?: number;
  context_remaining?: number | null;
  registered_output_ceiling?: number;
};
type MediaRoute = {
  workspace: string;
  model: string;
  revision: string;
  digest: string;
  family: string;
  device: string;
  memory_mib: number;
  [key: string]: unknown;
};
type MediaSource = { title: string; mime: string; size: number; token: string; object: string };
type GraphNode = {
  authorization_status?: string;
  execution_status?: string;
  status_label?: string;
  status_reason?: string | null;
  auto_authorized?: boolean;
  auto_authorization_state?: string;
  cancellation_requested?: boolean;
  id: string;
  action: string;
  objective: string;
  after: string[];
  max_output: number;
  ready: boolean;
  state: string;
  execution_state?: string;
  blocked_reason?: string | null;
  pending_dependencies?: string[];
  uncertain_dependencies?: string[];
  job_id?: string;
  tool?: string;
  input?: string;
  family?: string;
  prompt?: string;
  seed?: number;
  when?: { node: string; field: string; op: string; value?: string };
  dependency_sources?: { node: string; id: string; digest: string; kind: string; excerpt: string }[];
  skipped_dependencies?: string[];
  unavailable_dependencies?: string[];
};
type Report = {
  workspace_id?: string;
  actor_id?: string;
  operation?: string;
  graph_nodes?: string[];
  decision?: string;
  id?: string;
  state?: string;
  graph_digest?: string;
  graph_root?: string;
  graph_node?: string;
  node?: GraphNode;
  signal?: string;
  operation_kind?: string;
  media_routes?: MediaRoute[];
  media_sources?: MediaSource[];
  caption_sources?: MediaSource[];
  requires_source?: boolean;
  selection?: { route: MediaRoute; source?: MediaSource | null; caption?: MediaSource | null; prompt: string; seed: number };
  cancellations?: { node: string; job_id: string; state: string }[];
  objective_state?: string;
  nodes?: GraphNode[];
  routes?: Item[];
  strategy?: string;
  reason?: string;
  recommended?: string;
  capabilities: { name: string; state: string; reason: string }[];
  history: {
    id: string;
    model: string;
    kind: string;
    state: string;
    budget?: { stopped_at?: string; graph_requested?: boolean };
    root_id?: string;
    revision?: number;
    source_id?: string;
    peers?: { id: string }[];
    available_at: string;
    created_at: string;
  }[];
};
type Input = {
  workspace_id: string;
  id: string;
  preference: string;
  objective: string;
  source_id?: string;
  join_released?: boolean;
  graph_outline?: boolean;
  graph_root?: string;
  graph_node?: string;
  graph_digest?: string;
  graph_nodes?: string[];
  max_output: number;
  seconds: number;
  delay?: number;
  aggregate_total_limit?: number;
  media_route?: MediaRoute;
  media_source_token?: string;
  media_caption_source_token?: string;
};

export default function RouteChooser({ workspace }: { workspace: string }) {
  const [input, setInput] = useState<Input>();
  const [report, setReport] = useState<Report>();
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState('');
  const [mediaRoute, setMediaRoute] = useState('');
  const [mediaSource, setMediaSource] = useState('');
  const [mediaCaptionSource, setMediaCaptionSource] = useState('');
  const activeWorkspace = useRef(workspace);
  const requestSequence = useRef(0);
  const pending = useRef(false);
  activeWorkspace.current = workspace;
  useEffect(() => {
    requestSequence.current += 1;
    pending.current = false;
    setBusy(false);
    setInput(undefined);
    setReport(undefined);
    setStatus('');
    setMediaRoute('');
    setMediaSource('');
    setMediaCaptionSource('');
    return () => { requestSequence.current += 1; };
  }, [workspace]);
  async function send(payload: Input, operation: string, decision?: string) {
    if (pending.current || payload.workspace_id !== activeWorkspace.current) return;
    const sequence = ++requestSequence.current;
    const expectedActor = report?.workspace_id === payload.workspace_id ? report.actor_id : undefined;
    pending.current = true;
    setBusy(true);
    setStatus('Contacting workspace…');
    setReport(undefined);
    try {
      const response = await fetch('/api/ai/routes', {
        method: 'POST',
        cache: 'no-store',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...payload,
          operation,
          decision,
          consent:
            !!decision || operation === 'stop' || operation === 'bind_graph' ||
            operation === 'cancel_node' || operation === 'cancel_branch' ||
            operation === 'authorize_nodes' || operation === 'revoke_node_authorization',
        }),
      });
      if (!response.ok) throw Error();
      const value = await response.json();
      if (sequence !== requestSequence.current || activeWorkspace.current !== payload.workspace_id) return;
      if (value.id !== payload.id || value.workspace_id !== payload.workspace_id ||
          typeof value.actor_id !== 'string' || (expectedActor && value.actor_id !== expectedActor) ||
          (decision && value.decision !== decision)) throw Error();
      if (operation === 'authorize_nodes' || operation === 'revoke_node_authorization') {
        const selected = operation === 'authorize_nodes' ? payload.graph_nodes : [payload.graph_node];
        if (value.operation !== operation || value.graph_digest !== payload.graph_digest ||
            !Array.isArray(value.nodes) || !selected?.length ||
            !selected.every((id) => value.nodes.some((node: GraphNode) => node.id === id)) ||
            (operation === 'authorize_nodes' && JSON.stringify(value.graph_nodes) !== JSON.stringify(selected)) ||
            (operation === 'revoke_node_authorization' && value.graph_node !== payload.graph_node)) throw Error();
      }
      if (operation === 'cancel_node' || operation === 'cancel_branch') {
        if (value.operation !== operation || value.graph_digest !== payload.graph_digest ||
            value.graph_node !== payload.graph_node || value.state !== 'cancel_requested' ||
            !Array.isArray(value.cancelled_nodes) || !value.cancelled_nodes.includes(payload.graph_node) ||
            value.cancelled_nodes.length > 15 ||
            !value.cancelled_nodes.every((node: unknown) => typeof node === 'string') ||
            new Set(value.cancelled_nodes).size !== value.cancelled_nodes.length ||
            !Array.isArray(value.cancellations) || value.cancellations.length > value.cancelled_nodes.length ||
            !value.cancellations.every((receipt: { node?: string; job_id?: string; state?: string }) =>
              value.cancelled_nodes.includes(receipt.node) && typeof receipt.job_id === 'string' &&
              ['CANCEL_REQUESTED', 'CANCELLED', 'SUCCEEDED', 'FAILED', 'RECONCILIATION_REQUIRED'].includes(receipt.state ?? ''))) throw Error();
        setReport(value);
        setStatus('Cancellation recorded for ' + value.cancelled_nodes.length + ' nodes. Refreshing graph activity.');
        try {
          const refreshed = await fetch('/api/ai/routes', {
            method: 'POST', cache: 'no-store', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ...payload, operation: 'graph', consent: false,
              graph_root: undefined, graph_node: undefined, graph_digest: undefined, graph_nodes: undefined }),
          });
          if (!refreshed.ok) throw Error();
          const graph = await refreshed.json();
          if (sequence !== requestSequence.current || activeWorkspace.current !== payload.workspace_id) return;
          if (graph.id !== payload.id || graph.workspace_id !== payload.workspace_id ||
              graph.actor_id !== value.actor_id || graph.graph_digest !== payload.graph_digest ||
              graph.state !== 'bound' || !Array.isArray(graph.nodes)) throw Error();
          setInput(payload);
          setReport(graph);
          setStatus('Cancellation recorded. Graph activity is refreshed; in-flight work may still require reconciliation.');
        } catch {
          if (sequence === requestSequence.current && activeWorkspace.current === payload.workspace_id)
            setStatus('Cancellation was confirmed. Graph refresh is unavailable; read the graph again for current execution state.');
        }
        return;
      }
      if (operation === 'stop') {
        setStatus(
          'Stop requested for ' +
            value.id +
            '. Already sent requests still require settlement.',
        );
      } else if (decision) {
        setStatus(
          'Request ' +
            value.id +
            ' · ' +
            value.state +
            ' · eligible from ' +
            value.available_at +
            '. Open the corresponding run history for activity, cancellation and results.',
        );
      } else {
        setInput(payload);
        setReport(value);
        setStatus(
          operation === 'cancel_node' || operation === 'cancel_branch'
            ? 'Cancellation · ' + value.state + ' · ' + (value.cancellations?.length ?? 0) + ' active jobs addressed'
            : value.nodes
              ? 'Graph · ' + value.state
              : value.strategy
                ? 'Proposed strategy · ' + value.strategy + ' · ' + (value.reason ?? value.signal ?? '')
                : 'Current workspace history',
        );
      }
    } catch {
      if (sequence === requestSequence.current && activeWorkspace.current === payload.workspace_id) setStatus(
        'Route unavailable or changed. Read history before submitting another request.',
      );
    } finally {
      if (sequence === requestSequence.current) {
        pending.current = false;
        setBusy(false);
      }
    }
  }
  return (
    <details id="routes">
      <summary>Choose an execution route</summary>
      <p>
        Previewing uses workspace services only. Reviewed graphs support bounded
        sequential dependencies, parallel branches and multi-parent joins.
        Each model, tool or knowledge node has its own exact approval and shares
        the root objective's resource limits.
      </p>
      <form
        onChange={() => {
          setReport(undefined);
          setStatus('');
        }}
        onSubmit={(event) => {
          event.preventDefault();
          const data = new FormData(event.currentTarget);
          void send(
            {
              workspace_id: workspace,
              id: crypto.randomUUID(),
              objective: String(data.get('objective')),
              preference: String(data.get('preference')),
              max_output: Number(data.get('output')),
              seconds: Number(data.get('seconds')),
              delay: Number(data.get('delay')),
              source_id: String(data.get('source')).trim() || undefined,
              join_released: data.has('join'),
              graph_outline: data.has('graph_outline'),
              aggregate_total_limit: Number(data.get('total')) || undefined,
            },
            'preview',
          );
        }}
      >
        <fieldset disabled={busy}>
          <legend>Objective and limits</legend>
          <label>
            Objective
            <textarea name="objective" required maxLength={2400} />
          </label>
          <label>
            Destination
            <select name="preference">
              <option value="local">Local only</option>
              <option value="auto">Consider both, prefer local</option>
              <option value="gemini">Consider both, prefer Gemini</option>
            </select>
          </label>
          <label>
            <input type="checkbox" name="graph_outline" /> Draft a private
            model-generated graph (new objective, 512-token planner output,
            separate review for each node)
          </label>
          <label>
            Optional routed run or workflow occurrence ID
            <input name="source" maxLength={36} />
          </label>
          <label>
            <input type="checkbox" name="join" /> Include released sibling
            branches for local synthesis (requires a routed source and Local
            only)
          </label>
          <label>
            Output tokens
            <input
              name="output"
              type="number"
              min={1}
              max={512}
              defaultValue={256}
              required
            />
          </label>
          <label>
            Hosted ceiling for root or next allocation
            <input name="total" type="number" min={2} max={4001280} />
          </label>
          <label>
            Delay after approval in seconds
            <input
              name="delay"
              type="number"
              min={0}
              max={180}
              defaultValue={0}
              required
            />
          </label>
          <label>
            Deadline including delay in seconds
            <input
              name="seconds"
              type="number"
              min={30}
              max={300}
              defaultValue={300}
              required
            />
          </label>
          <button>Preview routes</button>
          <button
            type="button"
            onClick={() =>
              void send(
                {
                  workspace_id: workspace,
                  id: crypto.randomUUID(),
                  objective: '',
                  preference: 'local',
                  max_output: 256,
                  seconds: 300,
                },
                'history',
              )
            }
          >
            Refresh history and capabilities
          </button>
        </fieldset>
      </form>
      <p role="status">{status}</p>
      {report?.routes?.filter((item) => item.provider !== 'local_tool').map((item, i) => (
        <article key={i}>
          <h3 style={{ overflowWrap: 'anywhere' }}>
            {item.provider} · {item.model}
          </h3>
          <p>
            {item.state} · {item.reason}{' '}
            {item.decision &&
              item.decision === report.recommended &&
              '· Recommended'}
          </p>
          {item.allocation && <p>{item.allocation}</p>}
          {item.provider === 'local' && (
            <p>
              Context: {item.context_state ?? 'unavailable'}
              {item.context_profile &&
                ' · advertised ' +
                  item.context_profile.advertised +
                  ' · configured ' +
                  item.context_profile.configured +
                  ' · loaded ' +
                  item.context_profile.loaded +
                  ' · usable ' +
                  item.context_profile.effective +
                  ' tokens · conservative input bound ' +
                  item.context_input_bound +
                  ' · reserved output ' +
                  item.context_output_reserved +
                  ' · remaining ' +
                  item.context_remaining +
                  ' · registered output ceiling ' +
                  item.registered_output_ceiling}
            </p>
          )}
          <pre style={{ whiteSpace: 'pre-wrap', overflowWrap: 'anywhere' }}>
            {JSON.stringify(
              {
                destination: item.destination,
                profile: item.profile,
                deployment: item.deployment,
                health: item.health,
                slots: item.slots,
                context: item.context,
                output: item.max_output,
                remaining: item.remaining,
                inputBound: item.input_bound,
                evidenceExpires: item.expires,
              },
              null,
              2,
            )}
          </pre>
          {item.decision && input && (
            <>
              <pre style={{ whiteSpace: 'pre-wrap', overflowWrap: 'anywhere' }}>
                {item.prompt}
              </pre>
              <button
                type="button"
                disabled={busy}
                onClick={() => void send(input, 'submit', item.decision)}
              >
                {item.provider === 'gemini'
                  ? 'Authorize this exact transfer to Gemini'
                  : item.provider === 'local_tool'
                    ? 'Approve this exact tool or knowledge operation'
                    : 'Run this objective locally'}
              </button>
            </>
          )}
        </article>
      ))}
      {report?.nodes && (
        <section>
          <h3>Reviewed objective graph</h3>
          <p>
            State: {report.state} · Objective: {report.objective_state ?? 'not reported'}.
            Planning never authorizes a provider transfer. Fixed-input pure-tool and knowledge nodes can be separately pre-authorized for automatic advancement. Other nodes require exact route approval.
          </p>
          {report.nodes.map((node) => (
            <article key={node.id}>
              <h4>
                {node.id} · {node.action} · {node.status_label ?? node.state}
              </h4>
              <p>{node.objective}</p>
              <p>
                Dependencies: {node.after.join(', ') || 'Planner release'} ·
                Output cap {node.max_output}
              </p>
              {node.when && <p>Condition: {node.when.field} {node.when.op} {node.when.value ?? ''} from {node.when.node}</p>}
              {node.tool && <p>Tool: {node.tool}</p>}
              {node.input && <pre>{node.input}</pre>}
              {node.skipped_dependencies?.length ? <p>Skipped prerequisites: {node.skipped_dependencies.join(', ')}</p> : null}
              {node.unavailable_dependencies?.length ? <p>Unavailable prerequisites: {node.unavailable_dependencies.join(', ')}</p> : null}
              {node.execution_state && <p>Execution: {node.execution_state}</p>}
              {node.blocked_reason && <p>Blocked: {node.blocked_reason}</p>}
              {node.pending_dependencies?.length ? <p>Pending dependencies: {node.pending_dependencies.join(', ')}</p> : null}
              {node.uncertain_dependencies?.length ? <p>Uncertain dependencies: {node.uncertain_dependencies.join(', ')}</p> : null}
              <p>Authorization: {(node.authorization_status ?? node.auto_authorization_state ?? 'not_authorized').replaceAll('_', ' ')}</p>
              {node.status_reason && <p>{node.status_reason}</p>}
              {report.state === 'bound' && report.id && report.graph_digest && (
                <>
                  {!node.job_id && !node.auto_authorized && !node.cancellation_requested && node.state !== 'cancelled' &&
                    ['tool', 'knowledge'].includes(node.action) && (
                      <button type="button" disabled={busy} onClick={() => {
                        if (window.confirm('Authorize this exact fixed-input operation to advance automatically when its reviewed dependencies are released?')) {
                          void send({
                            workspace_id: workspace, id: report.id!, objective: '', preference: 'local',
                            max_output: 256, seconds: 300, graph_root: report.id,
                            graph_nodes: [node.id], graph_digest: report.graph_digest,
                          }, 'authorize_nodes');
                        }
                      }}>Authorize automatic advancement</button>
                    )}
                  {node.auto_authorized && (
                    <button type="button" disabled={busy} onClick={() => {
                      if (window.confirm('Revoke this node authorization? Admitted work may need cancellation or reconciliation.')) {
                        void send({
                          workspace_id: workspace, id: report.id!, objective: '', preference: 'local',
                          max_output: 256, seconds: 300, graph_root: report.id,
                          graph_node: node.id, graph_digest: report.graph_digest,
                        }, 'revoke_node_authorization');
                      }
                    }}>Revoke automatic authorization</button>
                  )}
                </>
              )}
              {node.job_id && <p>{node.job_id}</p>}
              {report.state === 'bound' && report.id && report.graph_digest && (
                <>
                  {!node.cancellation_requested && (!node.job_id || ['queued', 'running'].includes(node.state)) && (
                    <button
                      type="button"
                      disabled={busy}
                      onClick={() => {
                        if (window.confirm('Cancel this exact graph node? In-flight work may require reconciliation.')) {
                          void send({
                            workspace_id: workspace, id: report.id!, objective: '', preference: 'local',
                            max_output: 256, seconds: 300, graph_root: report.id,
                            graph_node: node.id, graph_digest: report.graph_digest,
                          }, 'cancel_node');
                        }
                      }}
                    >
                      Cancel node
                    </button>
                  )}
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => {
                      if (window.confirm('Cancel this specialist branch and its dependent work? Final synthesis may still use other released evidence; in-flight work may require reconciliation.')) {
                        void send({
                          workspace_id: workspace, id: report.id!, objective: '', preference: 'local',
                          max_output: 256, seconds: 300, graph_root: report.id,
                          graph_node: node.id, graph_digest: report.graph_digest,
                        }, 'cancel_branch');
                      }
                    }}
                  >
                    Cancel branch
                  </button>
                </>
              )}
              {node.ready && report.id && report.graph_digest && (
                <button
                  type="button"
                  disabled={busy}
                  onClick={() =>
                    {
                      setMediaRoute('');
                      setMediaSource('');
                      setMediaCaptionSource('');
                      void send(
                        {
                          workspace_id: workspace,
                          id: crypto.randomUUID(),
                          objective: '',
                          preference: 'local',
                          max_output: 256,
                          seconds: 300,
                          graph_root: report.id,
                          graph_node: node.id,
                          graph_digest: report.graph_digest,
                        },
                        'preview',
                      );
                    }
                  }
                >
                  Preview exact node route
                </button>
              )}
            </article>
          ))}
          {report.state === 'review' && report.id && report.graph_digest && (
            <button
              type="button"
              disabled={busy}
              onClick={() => {
                if (
                  window.confirm(
                    'Bind this exact plan? It authorizes no inference.',
                  )
                )
                  void send(
                    {
                      workspace_id: workspace,
                      id: report.id!,
                      objective: '',
                      preference: 'local',
                      max_output: 256,
                      seconds: 300,
                      graph_digest: report.graph_digest,
                    },
                    'bind_graph',
                  );
              }}
            >
              Bind reviewed plan
            </button>
          )}
          {report.id && (
            <button
              type="button"
              disabled={busy}
              onClick={() =>
                void send(
                  {
                    workspace_id: workspace,
                    id: report.id!,
                    objective: '',
                    preference: 'local',
                    max_output: 256,
                    seconds: 300,
                  },
                  'graph',
                )
              }
            >
              Refresh graph
            </button>
          )}
        </section>
      )}
      {report?.strategy === 'graph' && report.operation_kind === 'media' && report.node &&
        report.graph_root && report.graph_node && report.graph_digest && (
        <section>
          <h3>Review registered media operation</h3>
          <p>{report.signal}</p>
          <p>{report.node.objective}</p>
          <p>Family: {report.node.family} · Operation: {report.node.prompt} · Seed: {report.node.seed}</p>
          <p>Dependencies: {report.node.after.join(', ') || 'Planner release'}</p>
          {report.media_routes?.length ? (
            <>
              <label>
                Registered deployment
                <select value={mediaRoute} onChange={(event) => setMediaRoute(event.target.value)}>
                  <option value="">Choose a registered deployment</option>
                  {report.media_routes.map((route, index) => (
                    <option key={route.digest + ':' + route.revision + ':' + index} value={JSON.stringify(route)}>
                      {route.model} · {route.revision} · {route.device} · {route.memory_mib} MiB
                    </option>
                  ))}
                </select>
              </label>
              {report.requires_source && (
                <label>
                  Private source version
                  <select value={mediaSource} onChange={(event) => setMediaSource(event.target.value)}>
                    <option value="">Choose a private source</option>
                    {(report.media_sources ?? []).map((source) => (
                      <option key={source.token} value={source.token}>
                        {source.title} · {source.mime} · {source.size} bytes
                      </option>
                    ))}
                  </select>
                </label>
              )}
              {report.caption_sources?.length ? (
                <label>
                  Optional private caption sidecar
                  <select value={mediaCaptionSource} onChange={(event) => setMediaCaptionSource(event.target.value)}>
                    <option value="">No caption sidecar</option>
                    {report.caption_sources.map((source) => (
                      <option key={source.token} value={source.token}>
                        {source.title} · {source.mime} · {source.size} bytes
                      </option>
                    ))}
                  </select>
                </label>
              ) : null}
              <button
                type="button"
                disabled={busy || !mediaRoute || (!!report.requires_source && !mediaSource)}
                onClick={() => {
                  try {
                    const route = JSON.parse(mediaRoute) as MediaRoute;
                    void send({
                      workspace_id: workspace,
                      id: report.id!,
                      objective: '',
                      preference: 'local',
                      max_output: 1,
                      seconds: 300,
                      graph_root: report.graph_root,
                      graph_node: report.graph_node,
                      graph_digest: report.graph_digest,
                      media_route: route,
                      media_source_token: mediaSource || undefined,
                      media_caption_source_token: mediaCaptionSource || undefined,
                    }, 'preview');
                  } catch {
                    setStatus('Select a valid registered media deployment.');
                  }
                }}
              >
                Preview exact media selection
              </button>
            </>
          ) : <p>No currently available registered media deployment or private source capability.</p>}
          {report.state === 'eligible' && report.decision && input?.media_route && (
            <>
              <p>Exact reviewed selection: {report.selection?.route.model} · {report.selection?.route.revision}</p>
              <p>Source: {report.selection?.source?.title ?? 'No source (generation)'}</p>
              <p>Caption sidecar: {report.selection?.caption?.title ?? 'None'}</p>
              <button
                type="button"
                disabled={busy}
                onClick={() => {
                  if (window.confirm('Approve this exact registered media model, source versions, parameters and graph dependencies?')) {
                    void send(input, 'submit', report.decision);
                  }
                }}
              >
                Approve and queue this exact media operation
              </button>
            </>
          )}
        </section>
      )}
      {report?.strategy === 'graph' && report.operation_kind === 'tool' && report.node && report.graph_root && report.graph_node && report.graph_digest && (
        <section>
          <h3>Review graph tool or knowledge node</h3>
          <p>{report.signal}</p>
          <p>{report.node.objective}</p>
          <p>Action: {report.node.action} · {report.node.tool}</p>
          {report.node.input && <pre>{report.node.input}</pre>}
          <p>Dependencies: {report.node.after.join(', ') || 'Planner release'}</p>
          <button
            type="button"
            disabled={busy || !input || !report.decision}
            onClick={() => {
              if (window.confirm('Approve this exact pure-tool or knowledge query and its reviewed graph dependencies?')) {
                if (input && report.decision) void send(input, 'submit', report.decision);
              }
            }}
          >
            Approve and run this exact node
          </button>
        </section>
      )}
      {report?.cancellations && (
        <section>
          <h3>Cancellation receipts</h3>
          {report.cancellations.map((item) => (
            <p key={item.job_id}>{item.node} · {item.state} · {item.job_id}</p>
          ))}
          {report.id && (
            <button
              type="button"
              disabled={busy}
              onClick={() => void send({
                workspace_id: workspace, id: report.id!, objective: '', preference: 'local',
                max_output: 256, seconds: 300,
              }, 'graph')}
            >
              Refresh graph after cancellation
            </button>
          )}
        </section>
      )}
      {report && !report.nodes && !(report.strategy === 'graph' && report.operation_kind === 'tool') && !(report.strategy === 'graph' && report.operation_kind === 'media') && (
        <>
          <h3>Specialized services</h3>
          <ul>
            {report.capabilities.map((c) => (
              <li key={c.name}>
                {c.name} · {c.state} · {c.reason}
              </li>
            ))}
          </ul>
          <h3>Recent decisions</h3>
          {!report.history.length && <p>No retained decisions.</p>}
          {[
            ...new Set(
              report.history.flatMap((h) =>
                h.root_id && !h.budget?.stopped_at ? [h.root_id] : [],
              ),
            ),
          ].map((root) => (
            <button
              key={root}
              type="button"
              disabled={busy}
              onClick={() => {
                if (
                  window.confirm(
                    'Stop every local and hosted branch of ' + root + '?',
                  )
                )
                  void send(
                    {
                      workspace_id: workspace,
                      id: root,
                      objective: '',
                      preference: 'local',
                      max_output: 256,
                      seconds: 300,
                    },
                    'stop',
                  );
              }}
            >
              Stop objective {root}
            </button>
          ))}
          {[
            ...new Set(
              report.history.flatMap((h) =>
                h.root_id && h.budget?.graph_requested ? [h.root_id] : [],
              ),
            ),
          ].map((root) => (
            <button
              key={root}
              type="button"
              disabled={busy}
              onClick={() =>
                void send(
                  {
                    workspace_id: workspace,
                    id: root,
                    objective: '',
                    preference: 'local',
                    max_output: 256,
                    seconds: 300,
                  },
                  'graph',
                )
              }
            >
              Review graph {root}
            </button>
          ))}
          <ol>
            {report.history.map((h) => (
              <li key={h.id} style={{ overflowWrap: 'anywhere' }}>
                {h.created_at} · eligible from {h.available_at} · {h.model} ·{' '}
                {h.state} · {h.id} {h.source_id && ' from ' + h.source_id}{' '}
                {!!h.peers?.length &&
                  ' · joined ' + h.peers.map((p) => p.id).join(', ')}{' '}
                {h.root_id &&
                  ' · root ' + h.root_id + ' · revision ' + h.revision}
              </li>
            ))}
          </ol>
        </>
      )}
    </details>
  );
}
