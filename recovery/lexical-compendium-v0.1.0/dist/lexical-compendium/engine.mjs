import {groups, domain} from './markers.mjs';
export const VERSION='lc-surface/0.1.0';
export const LIMITS=Object.freeze({bytes:2_000_000,segments:750_000,words:250_000});
const wordPattern=/\*\*`\{[^{}\r\n]*\}`\*\*|\]\(#[^\r\n)]*\)|[A-Za-z]+(?:['’\-][A-Za-z]+)*['’]?|\d+(?:\.\d+)?(?:st|nd|rd|th)?\b|\s+|[^]/gu;
const genericPattern=/\p{L}[\p{L}\p{M}]*(?:['’\-]\p{L}[\p{L}\p{M}]*)*['’]?|\p{N}+(?:\.\p{N}+)?|\s+|[^]/gu;
const lead=/^\s*\*\*`(\{[^{}]*\})`\*\*/;
const pageRe=/^#### Page (\d+)\s*$/;
const meta=/^(?:Name|Class|Type|Make|Style|Description|Inspection|Covers|Creator|Size|Hands|Attributes|Inventory Slots|Maximum Damage|Accuracy Modifier|Damage Modifier|Damage Reduction|Damage Soak|Action Modifier|Adaptor Slots Used)\s{2,}\S/i;
const markerSets=Object.entries(groups).map(([k,v])=>[k,new Set(v)]);
const domainSet=new Set(domain);
const enc=new TextEncoder();
const inc=(m,k,n=1)=>m.set(k,(m.get(k)||0)+n);
const obj=m=>Object.fromEntries(m);
const lexsort=(a,b)=>a<b?-1:a>b?1:0;
const sorted=m=>[...m].sort((a,b)=>b[1]-a[1]||lexsort(a[0],b[0]));
const FRONT=['toc','heading','layout','frontmatter'];
const QUOTE=['presentation_candidate','quoted_presentation_candidate','instruction','unresolved_body','choice_candidate'];
export function annotate(w){
 const x=w.toLowerCase(); let parts=[x],contraction='NONE';
 const neg={"can't":['can','not'],cannot:['can','not'],"won't":['will','not'],"shan't":['shall','not'],"ain't":['not']};
 if(Object.hasOwn(neg,x)){parts=neg[x];contraction='NEGATIVE_CANDIDATE';}
 else if(x.endsWith("n't")){parts=[x.slice(0,-3),'not'];contraction='NEGATIVE_CANDIDATE';}
 else if(/^(?:i|you|he|she|it|we|they|that|there|who|what|where|how|when)'(?:m|re|ve|ll|d|s)$/.test(x)){
 const [a,b]=x.split("'");parts=[a,...{m:['am'],re:['are'],ve:['have'],ll:['will'],d:['had','would'],s:['is','has']}[b]];contraction='AUXILIARY_CANDIDATE';
 }else if(x.endsWith("'s")||x.endsWith("s'"))contraction='POSSESSIVE_OR_OTHER_UNRESOLVED';else if(x.includes("'")||x.includes('’'))contraction='INTERNAL_APOSTROPHE_UNRESOLVED';
 const markers=markerSets.filter(([,v])=>parts.some(p=>v.has(p))).map(([k])=>'SW.'+k).sort();
 return {markers:markers.length?markers:['SW.NONE'],contraction,domain_candidate:domainSet.has(x)};
}
function classify(line,page,toc,prev){
 const t=line.trim(),l=lead.exec(line),sym=l?.[1]||'';
 if(!t)return 'blank';if(pageRe.test(t)||t==='---')return 'layout';if(toc&&t.startsWith('- '))return 'toc';if(t.startsWith('#'))return 'heading';if(page<23)return 'frontmatter';if(t.startsWith('- '))return 'choice_candidate';if(sym==='{->}'||sym==='{<-}')return 'navigation';if(sym==='{!}')return 'instruction';
 if(sym==='{\"}'){const body=line.slice(l[0].length).trim();if(/^(prompt\b|pause\b|read\b|ask the player\b)/i.test(body))return 'presentation_directive';return body.startsWith('"')?'quoted_presentation_candidate':'presentation_candidate';}
 if(meta.test(t))return 'item_metadata_candidate';if(sym)return 'mechanics_candidate';return !['blank','layout','heading','frontmatter','toc'].includes(prev)?prev:'unresolved_body';
}
function kind(raw,profile){if(profile==='arx-ascii'&&raw.startsWith('**`{')&&raw.endsWith('}`**'))return 'symbol';if(profile==='arx-ascii'&&raw.startsWith('](#'))return 'anchor';if(/^\p{L}/u.test(raw))return 'word';if(/^\p{N}/u.test(raw))return 'number';if(/^\s+$/u.test(raw))return 'space';return 'punct';}
function stats(words){const n=words.length,m=new Map();for(const w of words)inc(m,w.normalized);let hapax=0,dis=0,entropy=0,sq=0;for(const c of m.values()){if(c===1)hapax++;if(c===2)dis++;entropy-=c/n*Math.log2(c/n);sq+=c*c;}const win=Math.min(100,n),rolling=new Map();let sum=0;if(win){for(let i=0;i<win;i++)inc(rolling,words[i].normalized);sum=rolling.size/win;for(let i=win;i<n;i++){let k=words[i-win].normalized;inc(rolling,k,-1);if(!rolling.get(k))rolling.delete(k);inc(rolling,words[i].normalized);sum+=rolling.size/win;}}return {tokens:n,types:m.size,hapax,dis_legomena:dis,ttr:n?m.size/n:0,mattr_window:win,mattr:n?sum/(n-win+1):0,entropy_bits:entropy,yules_k:n?10000*(sq-n)/(n*n):0};}
export function analyze(source,profile='plain-unicode'){
 if(typeof source!=='string'||!['plain-unicode','arx-ascii'].includes(profile))throw Error('Unsupported source/profile');
 if(enc.encode(source).length>LIMITS.bytes)throw Error('Source byte limit exceeded');
 if(profile==='arx-ascii'&&/[^\x00-\x7f]/.test(source))throw Error('ARX compatibility profile accepts ASCII only; select plain Unicode for other input.');
 const segments=[],words=[],types=new Map(),symbols=new Map(),anchors=new Map(),streams=new Map(),markerCounts=new Map(),relations=new Map();
 let page=0,section='FRONTMATTER',toc=false,prev='blank',block=0,offset=0,byte=0,lineNo=0,previous=null;
 const lines=source.match(/[^\r\n]*(?:\r\n|\r|\n)|[^\r\n]+$/g)||[];
 for(const line of lines){lineNo++;const text=line.replace(/[\r\n]+$/,''),t=text.trim(),pm=pageRe.exec(t);if(pm)page=Number(pm[1]);if(t==='## CONTENTS')toc=true;if(page>=23)toc=false;
 const stream=profile==='arx-ascii'?classify(text,page,toc,prev):(t?'plain_text':'blank');if(stream==='heading')section=t.replace(/^#+/,'').trim();
 if(stream==='blank'||stream==='layout'||prev==='blank'||prev==='layout'||stream!==prev||lead.test(text)||['choice_candidate','heading','toc','item_metadata_candidate'].includes(stream))block++;
 let arrow=false,quoted=false;
 const pattern=profile==='arx-ascii'?wordPattern:genericPattern;pattern.lastIndex=0;
 for(const m of line.matchAll(pattern)){const raw=m[0],k=kind(raw,profile);let sub=stream;if(k==='symbol'){inc(symbols,raw.slice(3,-3));if(raw==='**`{->}`**')arrow=true;}else if(k==='anchor')inc(anchors,raw.slice(2,-1));
 if(!FRONT.includes(stream)&&arrow&&k!=='symbol')sub='navigation_tail';if(k==='punct'&&raw==='"'&&!arrow&&QUOTE.includes(stream))quoted=!quoted;if(quoted&&!arrow&&['word','punct','number','space'].includes(k))sub='quoted_span_candidate';if(k==='anchor')sub='machine_anchor';if(k==='symbol')sub='symbol';
 const endByte=byte+enc.encode(raw).length;const seg={id:segments.length+1,kind:k,raw,line:lineNo,page,section,block,stream:sub,start_utf16:offset+m.index,end_utf16:offset+m.index+raw.length,start_byte:byte,end_byte:endByte};segments.push(seg);byte=endByte;if(segments.length>LIMITS.segments)throw Error('Segment limit exceeded');
 if(k==='word'){const normalized=raw.toLowerCase(),a=annotate(raw),w={id:words.length+1,segment_id:seg.id,surface:raw,normalized,line:lineNo,page,section,block,stream:sub,start_byte:seg.start_byte,end_byte:seg.end_byte,start_utf16:seg.start_utf16,end_utf16:seg.end_utf16,...a,previous_id:0,next_id:0,previous_markers:['BOUNDARY'],next_markers:['BOUNDARY']};
 if(previous&&previous.block===block&&previous.stream===sub){w.previous_id=previous.id;w.previous_markers=previous.markers;previous.next_id=w.id;previous.next_markers=w.markers; if(previous.markers[0]!=='SW.NONE'||w.markers[0]!=='SW.NONE'){const key=JSON.stringify([sub,previous.normalized,normalized,previous.markers,w.markers]);inc(relations,key);}}
 previous=w;words.push(w);if(words.length>LIMITS.words)throw Error('Word limit exceeded');inc(streams,sub);for(const tag of a.markers)inc(markerCounts,tag);
 if(!types.has(normalized))types.set(normalized,{normalized,count:0,forms:new Map(),streams:new Map(),pages:new Set(),ids:[],...a});const v=types.get(normalized);v.count++;inc(v.forms,raw);inc(v.streams,sub);v.pages.add(page);v.ids.push(w.id);}
 }offset+=line.length;prev=stream;
 }
 if(segments.map(s=>s.raw).join('')!==source||byte!==enc.encode(source).length)throw Error('Reconstruction mismatch');
 const compendium=[...types.values()].map(v=>({normalized:v.normalized,count:v.count,forms:obj(v.forms),streams:obj(v.streams),page_count:v.pages.size,markers:v.markers,contraction:v.contraction,domain_candidate:v.domain_candidate,ids:v.ids})).sort((a,b)=>b.count-a.count||lexsort(a.normalized,b.normalized));
 return {version:VERSION,profile,source,segments,words,compendium,summary:{...stats(words),segments:segments.length,bytes:byte,lines:lineNo,symbol_occurrences:[...symbols.values()].reduce((a,b)=>a+b,0),anchor_occurrences:[...anchors.values()].reduce((a,b)=>a+b,0),distinct_symbols:symbols.size,streams:obj(streams),marker_counts:obj(markerCounts),stop_candidate_occurrences:words.length-(markerCounts.get('SW.NONE')||0)},symbols:sorted(symbols),anchors:sorted(anchors),stop_relations:[...relations].map(([k,count])=>({relation:JSON.parse(k),count})),limitations:['Lexical markers are candidates, not contextual POS.','ARX stream boundaries are heuristic.','No dictionary or dependency parser attached.','Generic Unicode segmentation is not UAX #29 conformance.']};
}
export function concordance(result,normalized,offset=0,limit=100){const v=result.compendium.find(x=>x.normalized===normalized);return {total:v?.ids.length||0,rows:(v?.ids||[]).slice(offset,offset+limit).map(id=>{const w=result.words[id-1];return {...w,left:result.source.slice(Math.max(0,w.start_utf16-70),w.start_utf16),right:result.source.slice(w.end_utf16,w.end_utf16+70)};})};}
export function csvCell(v){let s=typeof v==='string'?v:JSON.stringify(v);if(/^[\s]*[=+\-@\t\r]/.test(s))s="'"+s;return '"'+s.replaceAll('"','""')+'"';}
export function csvRows(rows,fields){return fields.map(csvCell).join(',')+'\r\n'+rows.map(r=>fields.map(f=>csvCell(r[f]??'SENTINEL_UNRESOLVED')).join(',')).join('\r\n')+'\r\n';}
