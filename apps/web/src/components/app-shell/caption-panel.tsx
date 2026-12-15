'use client';

import { useEffect, useRef, useState } from 'react';
import { captionView, type CaptionView } from '@/lib/workflows';

export default function CaptionPanel({ workspace, actor, job, generatedSha256, sourceToken, sourceSha256 }: {
  workspace: string; actor: string; job: string;
  generatedSha256: string; sourceToken: string; sourceSha256: string;
}) {
  const [view, setView] = useState<CaptionView>();
  const [texts, setTexts] = useState<string[]>([]);
  const [language, setLanguage] = useState('');
  const [format, setFormat] = useState<'srt' | 'vtt'>('srt');
  const [saveConsent, setSaveConsent] = useState(false);
  const [eraseConsent, setEraseConsent] = useState(false);
  const [busy, setBusy] = useState(false);
  const [uncertain, setUncertain] = useState(false);
  const [notice, setNotice] = useState('');
  const [file, setFile] = useState<{ url: string; name: string }>();
  const active = useRef(true);
  const request = useRef<AbortController | undefined>(undefined);
  useEffect(() => {
    active.current = true;
    return () => { active.current = false; request.current?.abort(); };
  }, []);
  useEffect(() => () => { if (file) URL.revokeObjectURL(file.url); }, [file]);

  async function run(action: 'history' | 'read' | 'append' | 'erase', revision?: number, downloadFormat?: 'srt' | 'vtt') {
    if (request.current || !active.current) return;
    const reviewed = view;
    const selected = reviewed?.selected;
    const mutation = action === 'append' || action === 'erase';
    if (mutation && (!reviewed || uncertain || reviewed.version >= 64)) return;
    if (action === 'append' && (!saveConsent || !reviewed || reviewed.version >= 63 || !selected || selected.revision !== reviewed.head_revision ||
      selected.sha256 !== reviewed.head_sha256 || texts.length !== selected.cues.length)) return;
    if (action === 'erase' && !eraseConsent) return;
    const edits = texts.map((text, index) => ({ ordinal: index + 1, text }));
    const expectedRevision = revision === undefined ? undefined : reviewed?.history.find((item) => item.revision === revision);
    const controller = new AbortController(); request.current = controller;
    setBusy(true); setNotice('Contacting private caption history…'); setFile(undefined);
    setSaveConsent(false); setEraseConsent(false);
    try {
      const response = await fetch('/api/ai/workflows', {
        method: 'POST', cache: 'no-store', signal: controller.signal,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ workspace_id: workspace, operation: 'caption_revisions', action, job_id: job,
          consent: mutation, ...(mutation ? { expected_version: reviewed?.version, expected_sha256: reviewed?.head_sha256 } : {}),
          ...(action === 'append' ? { edits, format, language: language.trim() || null } : {}),
          ...(revision !== undefined ? { revision } : {}), ...(downloadFormat ? { format: downloadFormat } : {}) }),
      });
      if (!response.ok) {
        if (active.current && [401, 403].includes(response.status)) { setView(undefined); setTexts([]); setLanguage(''); }
        throw Error();
      }
      const result = captionView.parse((await response.json()).data);
      if (result.workspace_id !== workspace || result.actor_id !== actor || result.job_id !== job ||
          result.generated_sha256 !== generatedSha256 || result.source_token !== sourceToken || result.source_sha256 !== sourceSha256 ||
          (expectedRevision && (result.selected?.revision !== expectedRevision.revision || result.selected.sha256 !== expectedRevision.sha256))) throw Error();
      if (action === 'append' && (!selected || !result.selected || result.selected.cues.length !== selected.cues.length ||
          result.selected.cues.some((cue, index) => cue.ordinal !== selected.cues[index].ordinal ||
            cue.start_ms !== selected.cues[index].start_ms || cue.end_ms !== selected.cues[index].end_ms || cue.text !== edits[index]?.text))) throw Error();
      let exported: { url: string; name: string } | undefined;
      if (downloadFormat) {
        const artifact = result.export;
        if (!artifact || artifact.format !== downloadFormat) throw Error();
        const bytes = Uint8Array.from(atob(artifact.data), (value) => value.charCodeAt(0));
        const digest = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', bytes)), (value) => value.toString(16).padStart(2, '0')).join('');
        if (bytes.length !== artifact.bytes || digest !== artifact.sha256) throw Error();
        if (!active.current) return;
        exported = { url: URL.createObjectURL(new Blob([bytes], { type: artifact.mime })), name: artifact.filename };
      }
      if (!active.current) { if (exported) URL.revokeObjectURL(exported.url); return; }
      setView(result); setUncertain(false); setFile(exported);
      setTexts(result.selected?.cues.map((cue) => cue.text) ?? []);
      setLanguage(result.selected?.origin === 'user_edited' ? result.selected.language ?? '' : '');
      setFormat(result.selected?.mime === 'text/vtt' ? 'vtt' : 'srt');
      setNotice(action === 'append' ? 'Immutable user-edited revision saved and history refreshed from the server.' :
        action === 'erase' ? 'User-edited history erased. The generated original remains subject to its existing source access and retention.' :
        downloadFormat ? 'Authenticated export digest verified. Download the private copy below.' :
        action === 'history' ? 'Revision metadata loaded. Reading caption text still requires current source access.' : 'Authoritative caption history loaded.');
    } catch {
      if (active.current) {
        if (mutation) setUncertain(true);
        setNotice(mutation ? 'Caption operation unconfirmed or history changed. Reload current metadata before another change; no retry was sent.' :
          'Caption read unavailable. Load revision metadata to review or erase retained edits. No content was changed.');
      }
    } finally {
      if (request.current === controller) request.current = undefined;
      if (active.current) setBusy(false);
    }
  }

  const selected = view?.selected;
  const editable = !!view && !!selected && selected.revision === view.head_revision && selected.sha256 === view.head_sha256 && !uncertain && view.version < 63;
  const textValid = texts.every((text) => text.trim().length > 0 && new TextEncoder().encode(text).length <= 384 &&
    !/[\u0000-\u001f\u007f<>&]/u.test(text) && !text.includes('-->'));
  return <details>
    <summary>Caption text revisions and private SRT/WebVTT export</summary>
    <p>Generated timestamps remain unchanged. Text edits are labelled user-edited; they do not verify subtitle alignment. Regeneration requires a separate reviewed media job.</p>
    <button type="button" disabled={busy} onClick={() => void run('read')}>Load current caption head</button>
    <button type="button" disabled={busy} onClick={() => void run('history')}>Load revision metadata only</button>
    <p role="status">{notice}</p>
    {view && <>
      <p>History version {view.version} · current revision {view.head_revision} · expires {view.expires_at}</p>
      <details><summary>Source and original receipt</summary><p>{view.source_token}</p><p>Source SHA-256 {view.source_sha256}</p><p>Generated SHA-256 {view.generated_sha256}</p><p>Current head SHA-256 {view.head_sha256}</p></details>
      <ul>{view.history.map((item) => <li key={item.revision}>
        Revision {item.revision} · {item.origin === 'generated' ? 'Generated original' : 'User-edited text'} · {item.created_at} · {item.language ?? 'Language unspecified'} ({item.language_origin.replaceAll('_', ' ')})
        <button type="button" disabled={busy} onClick={() => void run('read', item.revision)}>Read revision {item.revision}</button>
      </li>)}</ul>
      {selected && <>
        <h5>Revision {selected.revision} · {selected.origin === 'generated' ? 'Generated original' : 'User-edited text'}</h5>
        {!editable && <p>This revision is read-only. Load the current head to prepare an edit when the retained history permits it.</p>}
        <form onSubmit={(event) => { event.preventDefault(); void run('append'); }}>
          <fieldset disabled={busy || !editable}>
            {selected.cues.map((cue, index) => <label key={cue.ordinal} style={{ display: 'block' }}>
              Cue {cue.ordinal} · {cue.start_ms}–{cue.end_ms} ms (fixed)
              <input value={texts[index] ?? cue.text} maxLength={384} required onChange={(event) => {
                const value = event.target.value;
                setTexts((old) => old.map((text, offset) => offset === index ? value : text)); setSaveConsent(false);
              }} />
            </label>)}
            <p>Each cue must remain a single printable line, up to 384 UTF-8 bytes. Caption markup is not accepted.</p>
            <label>Language supplied by you (optional, for example en or ta-IN)
              <input value={language} maxLength={35} pattern="[A-Za-z]{2,8}(-[A-Za-z0-9]{1,8}){0,3}" onChange={(event) => { setLanguage(event.target.value); setSaveConsent(false); }} />
            </label>
            <label>Revision format<select value={format} onChange={(event) => { setFormat(event.target.value as 'srt' | 'vtt'); setSaveConsent(false); }}>
              <option value="srt">SRT</option><option value="vtt">WebVTT</option>
            </select></label>
            <label><input type="checkbox" checked={saveConsent} onChange={(event) => setSaveConsent(event.target.checked)} /> Save this exact text and language as a new immutable revision with the displayed timestamps.</label>
            <button disabled={!saveConsent || !textValid}>Save user-edited revision</button>
          </fieldset>
        </form>
        <button type="button" disabled={busy} onClick={() => void run('read', selected.revision, 'srt')}>Prepare private SRT export</button>
        <button type="button" disabled={busy} onClick={() => void run('read', selected.revision, 'vtt')}>Prepare private WebVTT export</button>
      </>}
      {view.history.some((item) => item.origin === 'user_edited') && <fieldset disabled={busy || uncertain || view.version >= 64}>
        <legend>Erase edited caption history</legend>
        <p>This removes all user-edited revisions for this job. The generated original and its parent media job have separate deletion controls.</p>
        <label><input type="checkbox" checked={eraseConsent} onChange={(event) => setEraseConsent(event.target.checked)} /> Permanently erase the displayed edited history.</label>
        <button type="button" disabled={!eraseConsent} onClick={() => void run('erase')}>Erase edited revisions</button>
      </fieldset>}
      {view.version >= 63 && <p>The retained history has reached its edit limit. Any remaining edited history can still be erased. New generation requires separate approval.</p>}
    </>}
    {file && <a href={file.url} download={file.name}>Download verified {file.name}</a>}
  </details>;
}
