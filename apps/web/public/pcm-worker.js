// Browser-only PCM conversion. No credentials, object URLs or network access.
self.onmessage = ({data}) => {
  try {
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
    const wav=new ArrayBuffer(44+length);
    const out=new DataView(wav);
    const setTag=(offset,label)=>new Uint8Array(wav,offset,4).set(new TextEncoder().encode(label));
    setTag(0,'RIFF'); out.setUint32(4,36+length,true); setTag(8,'WAVE'); setTag(12,'fmt ');
    out.setUint32(16,16,true); out.setUint16(20,1,true); out.setUint16(22,tracks,true);
    out.setUint32(24,rate,true); out.setUint32(28,rate*tracks*2,true);
    out.setUint16(32,tracks*2,true); out.setUint16(34,16,true);
    setTag(36,'data'); out.setUint32(40,length,true);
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
