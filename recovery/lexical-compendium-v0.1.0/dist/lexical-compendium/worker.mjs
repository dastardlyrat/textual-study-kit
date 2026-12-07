import {analyze, concordance, csvRows, LIMITS} from './engine.mjs';
let result, identity;
const post=(id,data)=>self.postMessage({id,ok:true,...data});
self.onmessage=async({data:m})=>{try{
 if(m.op==='analyze'){
  result=undefined;identity=undefined;
  if(!(m.bytes instanceof ArrayBuffer)||m.bytes.byteLength>LIMITS.bytes)throw Error('Invalid or oversized source');
  const bytes=new Uint8Array(m.bytes);const source=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(bytes);
  const hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(x=>x.toString(16).padStart(2,'0')).join('');
  result=analyze(source,m.profile);identity={name:m.name,sha256:hash,bytes:bytes.length};
  post(m.id,{identity,summary:result.summary,limitations:result.limitations,profile:result.profile,symbols:result.symbols,anchors:result.anchors});
 }else if(!result)throw Error('No document analyzed');
 else if(m.op==='table'){
  const q=String(m.query||'').toLowerCase(),marker=String(m.marker||''),stream=String(m.stream||'');
  const all=result.compendium.filter(v=>(!q||v.normalized.includes(q))&&(!marker||v.markers.includes(marker))&&(!stream||Object.hasOwn(v.streams,stream)));
  if(m.sort==='alpha')all.sort((a,b)=>a.normalized<b.normalized?-1:a.normalized>b.normalized?1:0);
  const start=Math.max(0,Number(m.offset)||0);post(m.id,{total:all.length,rows:all.slice(start,start+100).map(({ids,...v})=>v)});
 }else if(m.op==='concordance')post(m.id,concordance(result,String(m.word),Math.max(0,Number(m.offset)||0),100));
 else if(m.op==='export'){
  let content,name,type;
  if(m.format==='compendium'){content=csvRows(result.compendium,['normalized','count','forms','streams','page_count','markers','contraction','domain_candidate']);name='compendium.csv';type='text/csv';}
  else if(m.format==='occurrences'){content=csvRows(result.words,['id','segment_id','surface','normalized','line','page','section','block','stream','start_byte','end_byte','start_utf16','end_utf16','markers','contraction','domain_candidate','previous_id','next_id','previous_markers','next_markers']);name='occurrences.csv';type='text/csv';}
  else if(m.format==='relations'){content=csvRows(result.stop_relations,['relation','count']);name='stop-relations.csv';type='text/csv';}
  else if(m.format==='fingerprint'){const {summary,version,profile,symbols,anchors,limitations}=result;content=JSON.stringify({schema:'lexical-compendium/fingerprint/1',identity,summary,version,profile,symbols,anchors,limitations,authority_effect:'NONE'},null,2);name='fingerprint.json';type='application/json';}
  else if(m.format==='ledger'){content=JSON.stringify({schema:'lexical-compendium/ledger/1',identity,...result,authority_effect:'NONE'});name='source-ledger.json';type='application/json';}
  else if(m.format==='source'){content=result.segments.map(s=>s.raw).join("");name='reconstructed.txt';type='text/plain';}
  else throw Error('Unsupported export');
  post(m.id,{blob:new Blob([content],{type}),name});
 }else throw Error('Unsupported operation');
}catch(e){self.postMessage({id:m.id,ok:false,error:String(e.message||e)});}};
