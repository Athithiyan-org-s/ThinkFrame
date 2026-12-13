'use client';

import { createSupabaseBrowserClient } from '@/server/supabase/browser';
import { mediaItems } from '@/lib/workflows';
import { useEffect, useRef, useState } from 'react';

export default function MediaEditor({workspaceId, storage}: {workspaceId:string; storage:boolean}) {
  const [source, setSource] = useState<{url:string; video:boolean} | null>(null);
  const [output, setOutput] = useState('');
  const [width, setWidth] = useState(960);
  const [gray, setGray] = useState(false);
  const [notice, setNotice] = useState('');
  const [speech, setSpeech] = useState('');
  const [voices, setVoices] = useState<SpeechSynthesisVoice[]>([]);
  const [voice, setVoice] = useState('');
  const image = useRef<HTMLImageElement>(null);
  const video = useRef<HTMLVideoElement>(null);
  const revision = useRef(0);

  useEffect(() => () => { if (source) URL.revokeObjectURL(source.url); }, [source]);
  useEffect(() => () => { if (output) URL.revokeObjectURL(output); }, [output]);
  useEffect(() => {
    const synth = window.speechSynthesis;
    if (!synth) return;
    const update = () => setVoices(synth.getVoices().filter(item => item.localService));
    update();
    synth.addEventListener('voiceschanged', update);
    return () => { synth.removeEventListener('voiceschanged', update); synth.cancel(); };
  }, []);

  function reset() {
    revision.current++;
    setOutput(''); setSource(null); setNotice('');
  }
  function capture() {
    const frame = source?.video ? video.current : image.current;
    if (!frame) return;
    const w = frame instanceof HTMLVideoElement ? frame.videoWidth : frame.naturalWidth;
    const h = frame instanceof HTMLVideoElement ? frame.videoHeight : frame.naturalHeight;
    if (!w || !h || w*h > 24000000 || w > 8192 || h > 8192) {
      setNotice('Wait for a frame or choose an image or video under 24 megapixels and 8,192 pixels per side.');
      return;
    }
    const generation = ++revision.current;
    const canvas = document.createElement('canvas');
    const scale = Math.min(1, width / Math.max(w,h));
    canvas.width = Math.max(1, Math.round(w*scale));
    canvas.height = Math.max(1, Math.round(h*scale));
    try {
      const ctx = canvas.getContext('2d');
      if (!ctx || (gray && !('filter' in ctx))) throw Error();
      if (frame instanceof HTMLVideoElement) frame.pause();
      if (gray) ctx.filter = 'grayscale(1)';
      ctx.drawImage(frame, 0, 0, canvas.width, canvas.height);
      canvas.toBlob(blob => {
        if (revision.current !== generation) return;
        if (!blob) { setNotice('PNG export unavailable.'); return; }
        setOutput(URL.createObjectURL(blob));
        setNotice('Created a ' + canvas.width + ' × ' + canvas.height + ' PNG on this device.');
      },'image/png');
    } catch { setNotice('This browser could not process the selected frame.'); }
  }
  return <section aria-label="On-device media">
    <h3>Image and video frames</h3>
    <p>Choose an image or pause a video at the frame you want. Files stay in this tab unless you explicitly save or download them.</p>
    <label>Local file up to 32 MiB<input type="file" accept="image/png,image/jpeg,image/webp,video/mp4,video/webm"
      onChange={event => {
        const file=event.target.files?.[0]; event.target.value='';
        if (!file) return;
        reset();
        if (!file.size || file.size > 32*1024*1024 ||
            !['image/png','image/jpeg','image/webp','video/mp4','video/webm'].includes(file.type)) {
          setNotice('Choose a PNG, JPEG, WebP, MP4 or WebM within the size limit.'); return;
        }
        setSource({url:URL.createObjectURL(file), video:file.type.startsWith('video/')});
      }}/></label>
    {source && <>
      {source.video ? <video ref={video} src={source.url} controls muted playsInline preload="metadata"
        style={{maxWidth:'100%'}} onError={()=>setNotice('Unsupported video codec.')} /> :
        <img ref={image} src={source.url} alt="Selected original" style={{maxWidth:'100%'}}
          onError={()=>setNotice('Could not decode this image.')} />}
      <label>Longest side<select value={width} onChange={event=>setWidth(Number(event.target.value))}>
        {[320,640,960,1280,1920].map(size=><option key={size}>{size}</option>)}
      </select></label>
      <label><input type="checkbox" checked={gray} onChange={event=>setGray(event.target.checked)} />Grayscale</label>
      <button type="button" onClick={capture}>Create PNG</button>
      <button type="button" onClick={reset}>Clear media</button>
    </>}
    {output && <div>
      <img alt="Exported frame" src={output} style={{maxWidth:'100%'}} />
      <a href={output} download="thinkframe-frame.png">Download PNG</a>
    </div>}
    <p role="status">{notice}</p>
    {storage && <MediaLibrary workspaceId={workspaceId} output={output} />}
    <h3>On-device speech</h3>
    {voices.length ? <>
      <label>Voice<select value={voice} onChange={event=>setVoice(event.target.value)}>
        <option value="">Choose a local voice</option>
        {voices.map(item=><option key={item.voiceURI} value={item.voiceURI}>{item.name} · {item.lang}</option>)}
      </select></label>
      <label>Read aloud<textarea maxLength={2000} value={speech} onChange={event=>setSpeech(event.target.value)}/></label>
      <button type="button" disabled={!voice || !speech.trim()} onClick={()=>{
        const selected = speechSynthesis.getVoices().find(item=>item.localService && item.voiceURI===voice);
        if (!selected) { setNotice('Local voice unavailable.'); return; }
        const phrase=new SpeechSynthesisUtterance(speech);
        phrase.voice=selected; phrase.lang=selected.lang;
        phrase.onerror=()=>setNotice('Speech stopped or unavailable.');
        speechSynthesis.cancel(); speechSynthesis.speak(phrase);
      }}>Speak</button>
      <button type="button" onClick={()=>speechSynthesis.cancel()}>Stop speech</button>
    </> : <p>No on-device speech voice is available.</p>}
  </section>;
}

function MediaLibrary({workspaceId, output}:{workspaceId:string;output:string}) {
  const [items,setItems]=useState<ReturnType<typeof mediaItems.parse>>([]);
  const [busy,setBusy]=useState(false);
  const [status,setStatus]=useState('');
  async function metadata(file?:File) {
    const command=file ? {operation:'media_reserve',title:file.name.slice(0,120),mime:file.type} : {operation:'media_list'};
    const response=await fetch('/api/ai/workflows',{method:'POST',cache:'no-store',
      headers:{'Content-Type':'application/json'},body:JSON.stringify({...command,workspace_id:workspaceId}),
      signal:AbortSignal.timeout(17000)});
    if (!response.ok) throw Error();
    return mediaItems.parse((await response.json()).data);
  }
  async function act(operation:'upload'|'save'|'download'|'delete'|'list', path?:string, file?:File) {
    setBusy(true);setStatus('');
    try {
      const bucket=createSupabaseBrowserClient().storage.from('thinkframe-media');
      if (operation==='save' || operation==='upload') {
        if (operation==='save') file=new File([await (await fetch(output)).blob()],'thinkframe-frame.png',{type:'image/png'});
        if (!file || file.size>32*1024*1024 || !file.size) throw Error();
        const [reservation]=await metadata(file);
        if (!reservation) throw Error();
        const result=await bucket.upload(reservation.path,file,{contentType:file.type,upsert:false,cacheControl:'0'});
        if (result.error || result.data.path!==reservation.path) throw Error();
      } else if (operation==='download' && path) {
        const result=await bucket.download(path);
        if (result.error) throw Error();
        const link=document.createElement('a');
        const url=URL.createObjectURL(result.data);
        link.href=url;link.download='thinkframe.'+path.split('.').at(-1);
        link.click();setTimeout(()=>URL.revokeObjectURL(url),30000);
      } else if(operation==='delete' && path) {
        const result=await bucket.remove([path]);
        if(result.error || result.data.length!==1) throw Error();
      }
      const rows=await metadata();
      setItems(rows);setStatus(rows.length+' files in private storage.');
    } catch {
      setItems([]);setStatus('Operation unconfirmed. Refresh your library before trying again.');
    } finally {setBusy(false);}
  }
  return <fieldset disabled={busy}><legend>Private workspace media</legend>
    <p>Upload to your account in this workspace. Up to 20 files of 32 MiB each. Unused upload slots expire after 15 minutes.</p>
    <label>Upload file<input type="file" accept="image/png,image/jpeg,image/webp,audio/wav,audio/mpeg,video/mp4,video/webm"
      onChange={event=>{
        const file=event.target.files?.[0];event.target.value='';
        if(file && confirm('Upload this file to private workspace storage?'))void act('upload',undefined,file);
      }}/></label>
    {output && <button type="button" onClick={()=>void act('save')}>Upload exported PNG</button>}
    <button type="button" onClick={()=>void act('list')}>Refresh private files</button>
    <p role="status">{status}</p>
    {items.map(item=><article key={item.path}>
      <p>{item.title} · {new Date(item.created_at).toLocaleString()}</p>
      <button type="button" onClick={()=>void act('download',item.path)}>Download</button>
      <button type="button" onClick={()=>{if(confirm('Permanently delete this stored file?'))void act('delete',item.path);}}>Delete</button>
    </article>)}
  </fieldset>;
}
