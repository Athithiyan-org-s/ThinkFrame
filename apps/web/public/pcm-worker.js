// Browser-only PCM conversion. No credentials, object URLs or network access.
self.onmessage = ({data}) => {
  try {
    if(data.score)return renderScore(data.score);
    const {buffer,start,end,normalize,mono} = data;
    if (!(buffer instanceof ArrayBuffer) || buffer.byteLength > 33554432) throw Error();
    const input = new DataView(buffer);
    const u32 = index => input.getUint32(index,true);
    const u16 = index => input.getUint16(index,true);
    const tag = index => String.fromCharCode(...new Uint8Array(buffer,index,4));
    if (tag(0)!=='RIFF' || tag(8)!=='WAVE' || u32(4)+8!==buffer.byteLength) throw Error();
    let format, samples, size;
    for(let p=12,count=0;p<buffer.byteLength;){
      if(++count>256) throw Error();
      const length=u32(p+4);
      const next=p+8+length+(length%2);
      if(next>buffer.byteLength) throw Error();
      if(tag(p)==='fmt '){
        if(format || length<16 || u16(p+8)!==1 || u16(p+22)!==16) throw Error();
        format=p+8;
      } else if(tag(p)==='data'){
        if(samples) throw Error();
        samples=p+8;
        size=length;
      }
      p=next;
    }
    if(!format || !samples || !size) throw Error();
    const channels=u16(format+2);
    const rate=u32(format+4);
    if(![1,2].includes(channels) || rate<8000 || rate>192000 || size%(2*channels) ||
        u16(format+12)!==channels*2 || u32(format+8)!==rate*channels*2) throw Error();
    const frames=size/(2*channels);
    const first=Math.floor(start*rate);
    const last=end===null?frames:Math.min(frames,Math.floor(end*rate));
    if(!Number.isSafeInteger(first)||!Number.isSafeInteger(last)||first<0||first>=last)throw Error();
    const tracks=mono?1:channels;
    const length=(last-first)*tracks*2;
    const {wav,out}=pcm(length,tracks,rate);
    let peak=0,energy=0,pos=44;
    for(let frame=first;frame<last;frame++){
      for(let ch=0;ch<tracks;ch++){
        const offset=samples+2*(frame*channels+ch);
        let value=input.getInt16(offset,true);
        if(tracks!==channels)value=Math.round((value+input.getInt16(offset+2,true))/2);
        peak=Math.max(peak,Math.abs(value)); energy+=value*value;
        out.setInt16(pos,value,true);pos+=2;
      }
    }
    if(normalize && peak>0){
      const gain=0.95*32767/peak;
      for(let i=44;i<pos;i+=2)out.setInt16(i,Math.round(out.getInt16(i,true)*gain),true);
    }
    self.postMessage({wav,rate,tracks,seconds:(last-first)/rate,peak:peak/32768,
      rms:Math.sqrt(energy/(length/2))/32768},[wav]);
  }catch{self.postMessage({error:true});}
};

function pcm(length,tracks,rate){
    const wav=new ArrayBuffer(44+length);
    const out=new DataView(wav);
    const setTag=(offset,label)=>new Uint8Array(wav,offset,4).set(new TextEncoder().encode(label));
    setTag(0,'RIFF'); out.setUint32(4,36+length,true); setTag(8,'WAVE'); setTag(12,'fmt ');
    out.setUint32(16,16,true); out.setUint16(20,1,true); out.setUint16(22,tracks,true);
    out.setUint32(24,rate,true); out.setUint32(28,rate*tracks*2,true);
    out.setUint16(32,tracks*2,true); out.setUint16(34,16,true);
    setTag(36,'data'); out.setUint32(40,length,true);
    return {wav,out};
}

// Convert beats to absolute frames to avoid cumulative timing drift.
function renderScore({bpm,notes}){
  if(!Number.isInteger(bpm)||bpm<50||bpm>200||!Array.isArray(notes)||notes.length<1||notes.length>96)throw Error();
  const rate=44100, frames=rate*60/bpm;
  const parts=notes.map(row=>{
    if(!Array.isArray(row)||row.length!==4||!row.every(Number.isFinite))throw Error();
    const [start,duration,key,gain]=row;
    if(start<0||duration<0.125||duration>8||start+duration>48||
       !Number.isInteger(key)||key<36||key>96||gain<=0||gain>1)throw Error();
    return {first:Math.round(start*frames),end:Math.round((start+duration)*frames),
      phase:2*Math.PI*440*2**((key-69)/12)/rate,gain};
  });
  const count=Math.max(...parts.map(n=>n.end));
  const mix=new Float32Array(count);
  for(const note of parts){
    for(let i=note.first;i<note.end;i++){
      const tick=i-note.first,x=tick*note.phase;
      const envelope=Math.min(1,tick/440,(note.end-i)/2205)*Math.exp(-tick/rate);
      mix[i]+=note.gain*envelope*(Math.sin(x)+0.24*Math.sin(2*x)+0.08*Math.sin(3*x));
    }
  }
  let peak=0;
  for(const sample of mix)peak=Math.max(peak,Math.abs(sample));
  if(!Number.isFinite(peak)||peak<0.001)throw Error();
  const {wav,out}=pcm(count*2,1,rate);
  for(let i=0;i<count;i++)out.setInt16(44+i*2,Math.round(mix[i]*26500/peak),true);
  self.postMessage({wav,seconds:count/rate},[wav]);
}
