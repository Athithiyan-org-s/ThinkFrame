'use client';

import {useEffect,useRef,useState} from 'react';
import Link from 'next/link';
import {researcher,type Researcher} from '@/lib/orcid';

export default function ResearcherPanel({workspaceId,select}:{
  workspaceId:string;select?:(doi:string)=>void;
}){
  const [profile,setProfile]=useState<Researcher|null>(null);
  const [busy,setBusy]=useState(false);
  const [message,setMessage]=useState('');
  const current=useRef<AbortController|null>(null);
  useEffect(()=>()=>current.current?.abort(),[]);
  async function run(operation:'start'|'works'|'status'|'disconnect'){
    if(current.current)return;
    if(operation==='disconnect'&&!confirm('Remove the ORCID iD from this workspace? Saved citations will remain.'))return;
    const controller=new AbortController();
    current.current=controller;
    setBusy(true);setMessage('');
    try{
      const response=await fetch('/api/ai/orcid',{method:'POST',signal:controller.signal,cache:'no-store',
        credentials:'same-origin',headers:{'Content-Type':'application/json'},redirect:'error',
        body:JSON.stringify({workspace_id:workspaceId,operation,revision:profile?.revision})});
      if(!response.ok)throw Error();
      const row=researcher.parse((await response.json()).data);
      if(controller.signal.aborted)return;
      if(row.workspace_id!==workspaceId||(operation!=='status'&&row.actor_id!==profile?.actor_id))throw Error();
      if(operation==='start'){
        if(!row.authorize_url||new URL(row.authorize_url).origin!=='https://orcid.org')throw Error();
        window.location.assign(row.authorize_url);
        return;
      }
      setProfile(row);
      if(operation==='disconnect')setMessage('Workspace link removed. Manage provider access separately in ORCID.');
      if(operation==='works'&&!row.works?.length)setMessage('No supported public DOI records returned.');
    }catch{
      if(!controller.signal.aborted){setProfile(null);setMessage('Operation unconfirmed. Refresh the link before trying again.');}
    }finally{current.current=null;if(!controller.signal.aborted)setBusy(false);}
  }
  return <fieldset disabled={busy}><legend>ORCID researcher identity</legend>
    <p>Link a public researcher iD to this workspace. ThinkFrame keeps the identifier and link time. It discards the OAuth token and requests no write access.</p>
    <button type="button" onClick={()=>void run('status')}>Show my workspace link</button>
    {profile&&(!profile.researcher?(select?<Link href="/app/integrations">Connect ORCID in Integrations</Link>:<>
      <p>No researcher iD linked.</p>
      <button type="button" onClick={()=>void run('start')}>Continue to ORCID</button>
    </>):<>
      <p>{profile.researcher} · Linked {profile.linked_at}</p>
      <button type="button" onClick={()=>void run('works')}>Request up to ten public DOI records from ORCID</button>
      {!select&&<button type="button" onClick={()=>void run('disconnect')}>Remove workspace link</button>}
      {profile.works?.map(work=><p key={work.doi}>{work.title} · {work.doi} {select&&
        <button type="button" onClick={()=>{select(work.doi);setMessage('DOI selected. Review the separate permission before requesting a citation.');}}>Use DOI</button>}</p>)}
      {!select&&<p><Link href="/app/research">Select a public work in Research Studio</Link></p>}
    </>)}
    <p role="status">{busy?'Waiting for the connection…':message}</p>
  </fieldset>;
}
