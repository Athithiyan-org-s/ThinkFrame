'use client';
import { useState } from 'react';
import { policyReport, type PolicyReport } from '@/lib/execution-policy';

export default function ExecutionBudget({workspaceId}: {workspaceId:string}) {
  const [report, setReport] = useState<PolicyReport | null>(null);
  const [limit, setLimit] = useState('');
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState('');
  async function load(edit = false) {
    setBusy(true);
    setMessage('');
    try {
      const request = {workspace_id:workspaceId, ...(edit && report ?
        {revision:report.revision, daily_jobs:limit === '' ? null : Number(limit)} : {})};
      const response = await fetch('/api/ai/execution-policy', {
        method:'POST', headers:{'Content-Type':'application/json'}, cache:'no-store',
        body:JSON.stringify(request), signal:AbortSignal.timeout(17000),
      });
      if (!response.ok) throw Error();
      const data = policyReport.parse((await response.json()).data);
      setReport(data); setLimit(data.daily_jobs?.toString() ?? '');
      if (edit) setMessage('Job limit updated.');
    } catch {
      setReport(null);
      setMessage('Policy unavailable or changed. Refresh before editing.');
    } finally { setBusy(false); }
  }
  return <section aria-label="Durable execution">
    <h3>Daily job budget</h3>
    <button type="button" disabled={busy} onClick={() => void load()}>Refresh job usage</button>
    <p role="status">{message}</p>
    {report && <>
      <p>{report.day} UTC · {report.admissions} jobs admitted · {report.daily_jobs ?? 'No additional'} daily limit</p>
      <p>All durable jobs count, including cancelled jobs. Provider quotas still apply.</p>
      <table><caption>Retained jobs submitted today</caption>
        <thead><tr>{['Kind','Jobs','Active','Succeeded','Failed','Mean time to finish'].map(title =>
          <th key={title} scope="col">{title}</th>)}</tr></thead>
        <tbody>{report.activity.map(row => <tr key={row.kind}>
          <th scope="row">{row.kind}</th><td>{row.retained}</td><td>{row.active}</td>
          <td>{row.succeeded}</td><td>{row.failed}</td>
          <td>{row.mean_completion_ms == null ? '—' : row.mean_completion_ms + ' ms'}</td>
        </tr>)}</tbody>
      </table>
      {report.can_edit && <form onSubmit={event => {
        event.preventDefault();
        if (confirm('Change admission for all workspace members and scheduled jobs?')) void load(true);
      }}>
        <label>New daily limit (zero pauses admission, blank removes this limit)
          <input type="number" min={0} max={100000} step={1} value={limit}
            onChange={event => setLimit(event.target.value)} disabled={busy}/>
        </label>
        <button disabled={busy}>Apply job limit</button>
      </form>}
      <details><summary>Recent changes</summary>
        {report.changes.map(row => <p key={row.revision}>v{row.revision} · {row.changed_at} · {row.changed_by ?? 'Former account'} · {row.daily_jobs ?? 'Limit removed'}</p>)}
      </details>
    </>}
  </section>;
}
