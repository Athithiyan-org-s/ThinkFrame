'use client';

import { useEffect, useRef, useState } from 'react';

export default function MediaEditor() {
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
    <p>Choose an image or pause a video at the frame you want. Files stay in this tab until cleared.</p>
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
