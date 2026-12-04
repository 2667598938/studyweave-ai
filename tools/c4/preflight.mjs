import assert from 'node:assert/strict';
import fs from 'node:fs';
import { pathToFileURL } from 'node:url';
const requireThat=(ok,code)=>{if(!ok)throw new Error(code)};
const sha=x=>typeof x==='string'&&/^[0-9a-f]{40}$/.test(x);
const pathOK=p=>typeof p==='string'&&/^[A-Za-z0-9_.\/-]+$/.test(p)&&p.split('/').every(x=>x&&x!=='.'&&x!=='..'&&x.toLowerCase()!=='.git'&&!x.endsWith('.'));
const within=(p,root)=>p.toLowerCase()===root.toLowerCase()||p.toLowerCase().startsWith(root.toLowerCase()+'/');
const overlap=(a,b)=>within(a,b)||within(b,a);
const actors=['ChatGPT','WorkBuddy'];
const wb=['apps/core/src/main/java/com/studyweave/a0','apps/core/src/main/resources','apps/core/pom.xml','apps/core/mvnw','apps/core/.mvn','apps/web','infra','tests/evidence'];
const cg=['apps/core/src/main/java/com/studyweave/domain','packages/engines','knowledge-assets','tools/independent-audit'];
export function preflight(s,e,ownership,live){
 requireThat(s?.schema===1&&Number.isSafeInteger(s.rev)&&s.rev>=0&&s.events.length===s.rev,'STATE');
 requireThat(e.expected_rev===s.rev&&sha(live.control_head)&&e.control_head===live.control_head,'STALE_CONTROL');
 requireThat(s.source_blob===live.ownership_blob&&sha(live.ownership_blob),'STALE_OWNERSHIP');
 requireThat(actors.includes(e.actor)&&live.authenticated_actor===e.actor,'ACTOR_MISMATCH');
 requireThat(live.stop_checked===true&&live.stopped===false,'STOP_OR_UNKNOWN');
 if(e.type==='CLAIM'||e.type==='START'||e.type==='RESUME'||e.type==='DELIVER'){
  for(const a of actors){const x=live.agents?.[a],y=s.acks?.[a];requireThat(x&&y&&sha(x.head)&&x.head===y.head&&x.branch===y.branch&&Array.isArray(x.dirty)&&x.dirty.every(pathOK)&&JSON.stringify([...x.dirty].sort())===JSON.stringify([...y.dirty].sort()),'STALE_HANDOFF');}
  const t=ownership.tasks.find(t=>t.id===e.task);requireThat(t&&t.lead===e.actor,'NOT_LEAD');
  const c=e.type==='CLAIM'?e:s.claims[e.task];requireThat(c&&Array.isArray(c.files)&&c.files.length&&c.files.every(pathOK),'FILES');
  const allowed=c.mode==='PREP'?['c4-preparation/'+e.actor]:c.mode==='AUDIT'?['tools/independent-audit']:e.actor==='WorkBuddy'?wb:cg;
  requireThat(c.files.every(p=>allowed.some(root=>within(p,root))),'OWNERSHIP');
  requireThat(c.mode!=='IMPLEMENT'||(e.task==='AUTH-A0'&&live.a0_preflight===true),'GATE');
  const peer=actors.find(a=>a!==e.actor);requireThat(!c.files.some(p=>live.agents[peer].dirty.some(d=>overlap(p,d))),'PEER_CONFLICT');
  if(e.type==='DELIVER'){requireThat(sha(e.commit)&&e.commit===live.agents[e.actor].head&&Array.isArray(live.changed)&&live.changed.every(pathOK),'DIFF_UNKNOWN');requireThat(JSON.stringify([...new Set(e.changed)].sort())===JSON.stringify([...new Set(live.changed)].sort())&&live.changed.every(p=>c.files.includes(p)),'DIFF_MISMATCH');}
 }
 return true;
}
export function selftest(){
 const h='a'.repeat(40),g='b'.repeat(40),b='c'.repeat(40);const agents={WorkBuddy:{head:h,branch:'dev',dirty:[]},ChatGPT:{head:g,branch:'core',dirty:[]}};
 const s={schema:1,rev:0,events:[],source_blob:b,acks:agents,claims:{}};const o={tasks:[{id:'AUTH-A0',lead:'WorkBuddy'},{id:'AUTH-A2-3-STEPUP',lead:'ChatGPT'}]};const l={control_head:g,ownership_blob:b,authenticated_actor:'WorkBuddy',stop_checked:true,stopped:false,agents,a0_preflight:true};const e={type:'CLAIM',task:'AUTH-A0',actor:'WorkBuddy',expected_rev:0,control_head:g,mode:'IMPLEMENT',files:['apps/web/src/a.ts']};let n=0;
 const ok=(s,e,o,l)=>{assert.equal(preflight(s,e,o,l),true);n++};const no=(s,e,o,l,code)=>{assert.throws(()=>preflight(s,e,o,l),{message:code});n++};
 ok(s,e,o,l);no(s,{...e,expected_rev:1},o,l,'STALE_CONTROL');no(s,e,o,{...l,ownership_blob:h},'STALE_OWNERSHIP');no(s,e,o,{...l,authenticated_actor:'ChatGPT'},'ACTOR_MISMATCH');no(s,e,o,{...l,stopped:true},'STOP_OR_UNKNOWN');no(s,e,o,{...l,stop_checked:false},'STOP_OR_UNKNOWN');no(s,e,o,{...l,agents:{...agents,ChatGPT:{...agents.ChatGPT,head:h}}},'STALE_HANDOFF');no(s,{...e,files:['apps/core/src/main/java/com/studyweave/domain/a.java']},o,l,'OWNERSHIP');no(s,{...e,files:['apps/web/../a']},o,l,'FILES');no(s,e,o,{...l,a0_preflight:false},'GATE');no(s,{...e,mode:'PREP'},o,l,'OWNERSHIP');ok(s,{...e,mode:'PREP',files:['c4-preparation/WorkBuddy/a.md']},o,l);
 const dirty={...agents,ChatGPT:{...agents.ChatGPT,dirty:['apps/web/src/a.ts']}};no({...s,acks:dirty},e,o,{...l,agents:dirty},'PEER_CONFLICT');const d={...e,type:'DELIVER',commit:h,changed:['apps/web/src/a.ts']};const sc={...s,claims:{'AUTH-A0':e}};ok(sc,d,o,{...l,changed:d.changed});no(sc,d,o,{...l,changed:['apps/web/src/b.ts']},'DIFF_MISMATCH');no(sc,{...d,commit:g},o,{...l,changed:d.changed},'DIFF_UNKNOWN');return n;
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){if(process.argv[2]==='--selftest'){console.log(`PASS ${selftest()} preflight assertions`)}else{const files=process.argv.slice(2);if(files.length!==4)throw Error('usage: preflight.mjs STATE EVENT OWNERSHIP LIVE');preflight(...files.map(p=>JSON.parse(fs.readFileSync(p,'utf8'))));console.log('PASS candidate preflight; external attestations not independently verified');}}
