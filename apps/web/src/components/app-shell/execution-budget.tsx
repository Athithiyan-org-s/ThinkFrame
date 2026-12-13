'use client';
import { useState } from 'react';
import { capacityReport, type CapacityReport, statementResponse, type StatementResponse, policyReport, type PolicyReport } from '@/lib/execution-policy';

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
    <CapacityPanel key={workspaceId} workspaceId={workspaceId}/>
    <Statements workspaceId={workspaceId} />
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

function Statements({workspaceId}:{workspaceId:string}) {
  const [report,setReport]=useState<StatementResponse|null>(null);
  const [busy,setBusy]=useState(false);
  const [message,setMessage]=useState('');
  async function load(change=false,month?:string) {
    setBusy(true);
    setMessage('');
    try {
      const response=await fetch('/api/ai/workspace-statement',{method:'POST',cache:'no-store',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({workspace_id:workspaceId,...(change&&report?{
          revision:report.revision,...(month?{issue_month:month}:{enabled:!report.enabled}),
        }:{})}),signal:AbortSignal.timeout(17000)});
      if(!response.ok)throw Error();
      setReport(statementResponse.parse((await response.json()).data));
    } catch { setReport(null);setMessage('Subscription unavailable. Refresh before editing.'); }
    finally { setBusy(false); }
  }
  return <details><summary>Monthly verified usage statements</summary>
    <p>Free workspace reporting only. Months use the receipt date in UTC. Pending and unverified costs are excluded.</p>
    <button type="button" disabled={busy} onClick={()=>void load()}>Refresh subscription</button>
    <p role="status">{message}</p>
    {report && <>
      <p>{report.enabled?'Subscribed':'Inactive'} · No payments or model access included</p>
      {report.can_edit && <button type="button" disabled={busy}
        onClick={()=>{if(confirm('Change workspace reporting for all administrators?'))void load(true);}}>
        {report.enabled?'Cancel reporting subscription':'Subscribe to free reports'}</button>}
      {report.documents.map(doc=><article key={doc.id}>
        <p>{doc.month} · Issued {new Date(doc.issued_at).toLocaleString()} · {doc.summary.receipts} verified receipts · No amount due</p>
        <a download={'thinkframe-'+doc.month+'.json'} href={'data:application/json,'+
          encodeURIComponent(JSON.stringify({workspace_id:workspaceId,...doc},null,2))}>Download issued statement</a>
      </article>)}
      {report.enabled && (report.statements.length ? <>
        <table><caption>Last twelve months with independent evidence</caption>
          <thead><tr>{['Month','Receipts','Input','Output','Total tokens','Verified cost'].map(h=><th scope="col" key={h}>{h}</th>)}</tr></thead>
          <tbody>{report.statements.map(row=><tr key={row.month}>
            <th scope="row">{row.month}</th><td>{row.receipts}</td><td>{row.input_tokens}</td>
            <td>{row.output_tokens}</td><td>{row.total_tokens}</td><td>Zero
              {report.can_edit && row.month<report.current_month && !report.documents.some(d=>d.month===row.month) &&
                <button type="button" disabled={busy} onClick={()=>{
                  if(confirm('Save an immutable internal statement of verified receipts for '+row.month+'? No payment will be initiated.'))
                    void load(true,row.month);
                }}>Issue statement</button>}
            </td>
          </tr>)}</tbody>
        </table>
        <a download="thinkframe-statements.json" href={'data:application/json,' + encodeURIComponent(JSON.stringify(report.statements))}>Download records</a>
      </> : <p>No verified receipts for this period.</p>)}
    </>}
  </details>;
}

function CapacityPanel({workspaceId}:{workspaceId:string}){
  const [report,setReport]=useState<CapacityReport|null>(null);
  const [busy,setBusy]=useState(false);
  const [message,setMessage]=useState('');
  async function load(form?:FormData){
    if(busy)return;
    setBusy(true);setMessage('');
    const number=(key:string)=>form?.get(key)===''?null:Number(form?.get(key));
    try {
      const command={workspace_id:workspaceId,scope:'capacity',...(form&&report?
        {revision:report.revision,monthly:number('monthly'),member_daily:number('member_daily')}:{})};
      const response=await fetch('/api/ai/execution-policy',{method:'POST',cache:'no-store',redirect:'error',
        headers:{'Content-Type':'application/json'},body:JSON.stringify(command),signal:AbortSignal.timeout(17000)});
      if(!response.ok)throw Error();
      const value=capacityReport.parse((await response.json()).data);
      if(value.workspace_id!==workspaceId)throw Error();
      setReport(value);
      if(form)setMessage('Capacity policy saved.');
    } catch {setReport(null);setMessage('Capacity unavailable or changed. Refresh before saving again.');}
    finally{setBusy(false);}
  }
  return <details>
    <summary>Monthly capacity and local agent usage</summary>
    <button type="button" disabled={busy} onClick={()=>void load()}>Refresh capacity</button>
    <p role="status">{message}</p>
    {report&&<>
      <p>{report.day} UTC · {report.month_admitted} admissions this month · highest daily admissions by one member today {report.peak_member}</p>
      <p>Monthly workspace ceiling {report.monthly??'unset'} · daily ceiling for each member {report.member_daily??'unset'}</p>
      {report.can_edit&&<form key={report.revision} onSubmit={event=>{
        event.preventDefault();
        if(confirm('Apply these ceilings to all new durable jobs, including schedules?'))void load(new FormData(event.currentTarget));
      }}>
        <p>Zero pauses admissions. Blank removes this ceiling. Workspace and provider limits still apply.</p>
        <label>Workspace jobs per month<input name="monthly" type="number" min="0" max="3100000" defaultValue={report.monthly??''}/></label>
        <label>Jobs per member per day<input name="member_daily" type="number" min="0" max="100000" defaultValue={report.member_daily??''}/></label>
        <button disabled={busy}>Save ceilings</button>
      </form>}
      <table><caption>Retained successful local steps submitted today, excluding planner calls</caption>
        <thead><tr><th>Role</th><th>Calls</th><th>Input tokens</th><th>Output tokens</th></tr></thead>
        <tbody>{report.roles.map(row=><tr key={row.role}><th scope="row">{row.role}</th>
          <td>{row.calls}</td><td>{row.inputs}</td><td>{row.outputs}</td></tr>)}</tbody>
      </table>
      {!report.roles.length&&<p>No retained role activity for this period.</p>}
      <details><summary>Recent capacity changes</summary>
        {report.history.map(row=><p key={row.revision}>{row.changed_at} · {row.changed_by??'Former account'} · monthly {row.monthly??'unset'} · per member {row.member_daily??'unset'}</p>)}
      </details>
    </>}
  </details>;
}
