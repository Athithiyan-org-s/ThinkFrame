'use client';
import { useState } from 'react';

export default function GitHubProfile({workspaceId}:{workspaceId:string}) {
  const [profile,setProfile]=useState<{auto_sync:boolean;failures:number;login:string|null;revision:number;public_repos:number|null;synced_at:string|null}|null>(null);
  const [notice,setNotice]=useState('');
  const [busy,setBusy]=useState(false);
  async function command(operation:'status'|'start'|'sync'|'disconnect'|'enable_sync'|'disable_sync') {
    setBusy(true);
    setNotice('');
    try {
      const response=await fetch('/api/ai/github',{method:'POST',cache:'no-store',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({workspace_id:workspaceId,operation,revision:profile?.revision})});
      if (!response.ok) throw Error();
      const {data}=await response.json();
      if (operation==='start') { window.location.assign(data.authorize_url); return; }
      setProfile(data);
      if (operation==='disconnect') setNotice('Local credentials removed. Revoke the app in GitHub settings to remove its authorization.');
    } catch { setProfile(null); setNotice('GitHub action unconfirmed. Refresh the connection before retrying.'); }
    finally { setBusy(false); }
  }
  return <article className="feedback"><h3>GitHub public profile</h3>
    <p>Connect without private repository or write scopes. ThinkFrame stores an encrypted access token, your account identity and public repository count.</p>
    <p role="status">{notice}</p>
    <button disabled={busy} onClick={()=>void command('status')}>Refresh connection</button>
    {profile && (profile.login ? <>
      <p>{profile.login} · {profile.public_repos} public repositories · {profile.synced_at}</p>
      <p>Hourly sync {profile.auto_sync?'enabled':'off'} · {profile.failures} consecutive failures</p>
      <button disabled={busy} onClick={()=>{
        if(profile.auto_sync)void command('disable_sync');
        else if(confirm('Allow hourly public profile reads and refreshes after signed pushes from your own public repositories?'))
          void command('enable_sync');
      }}>{profile.auto_sync?'Stop automatic sync':'Enable automatic sync'}</button>
      <button disabled={busy} onClick={()=>void command('sync')}>Sync profile from GitHub</button>
      <button disabled={busy} onClick={()=>{
        if (confirm('Delete this workspace connection and its stored token?')) void command('disconnect');
      }}>Disconnect</button>
    </> : <button disabled={busy} onClick={()=>void command('start')}>Connect GitHub</button>)}
    <a href="https://github.com/settings/applications" rel="noreferrer">GitHub authorizations</a>
  </article>;
}
