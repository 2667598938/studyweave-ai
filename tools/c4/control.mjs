// C4 pure coordination reducer; no network, no repository writes, no gate approval.
function reduce(s,e,tasks){
 const fail=m=>{throw Error(m)}, req=(v,m)=>{if(!v)fail(m)}, sha=v=>typeof v==="string"&&/^[0-9a-f]{40}$/.test(v), nonempty=v=>typeof v==="string"&&v.trim().length>0, actor=v=>["ChatGPT","WorkBuddy"].includes(v), validpath=p=>typeof p==="string"&&/^[A-Za-z0-9_.\/-]+$/.test(p)&&p.split("/").every(x=>x&&x!=="."&&x!==".."&&x.toLowerCase()!==".git"), overlaps=(a,b)=>{a=a.toLowerCase();b=b.toLowerCase();return a===b||a.startsWith(b+"/")||b.startsWith(a+"/")};
 req(s.schema===1&&Number.isSafeInteger(s.rev)&&e.expected_rev===s.rev,"STALE_REV");req(actor(e.actor),"ACTOR");req(nonempty(e.event_id)&&!s.events.some(x=>x.event_id===e.event_id),"EVENT_ID");
 const n=JSON.parse(JSON.stringify(s)), t=tasks.find(x=>x.id===e.task), claim=n.claims[e.task], occupied=c=>!["CLOSED","CANCELLED"].includes(c.state);
 if(e.type==="ACK"){
  req(sha(e.head)&&nonempty(e.branch)&&Array.isArray(e.dirty)&&e.dirty.every(validpath)&&nonempty(e.evidence),"HANDOFF_REQUIRED");n.acks[e.actor]={head:e.head,branch:e.branch,dirty:e.dirty,evidence:e.evidence};
 }else if(e.type==="COST"){
  req(e.actor==="WorkBuddy"&&Number.isSafeInteger(e.points)&&e.points>=0&&nonempty(e.evidence)&&nonempty(e.period)&&nonempty(e.observation_id),"COST_EVIDENCE");req(!n.cost.some(x=>x.observation_id===e.observation_id),"DUPLICATE_COST");n.cost.push({points:e.points,period:e.period,observation_id:e.observation_id,evidence:e.evidence,task:e.task||null});
 }else{
  req(t,"UNKNOWN_TASK");req(n.acks.ChatGPT&&n.acks.WorkBuddy,"BOTH_ACK_REQUIRED");
  if(e.type==="CLAIM"){
   req(!claim||!occupied(claim),"ALREADY_CLAIMED");req(e.actor===t.lead,"NOT_LEAD");req(["PREP","IMPLEMENT","AUDIT"].includes(e.mode),"MODE");req(e.task!=="AUTH-A0-REVIEW"||e.mode==="AUDIT","AUDIT_ONLY");req(e.mode!=="AUDIT"||e.task==="AUTH-A0-REVIEW","AUDIT_TASK_ONLY");
   req(sha(e.head)&&e.head===n.acks[e.actor].head&&nonempty(e.contract)&&nonempty(e.gate_evidence),"BASE_OR_GATE_EVIDENCE");
   req(e.mode!=="IMPLEMENT"|| (e.task==="AUTH-A0"&&e.preflight_verified===true),"IMPLEMENTATION_GATED");
   req(Array.isArray(e.files)&&e.files.length>0&&e.files.every(validpath),"FILES");req(new Set(e.files.map(x=>x.toLowerCase())).size===e.files.length,"DUPLICATE_FILE");
   const protectedPath=p=>["engineering-spec","project-management"," .github"].map(x=>x.trim()).some(x=>overlaps(p,x));
   req(!e.files.some(protectedPath),"PROTECTED_PATH");
   const other=e.actor==="ChatGPT"?"WorkBuddy":"ChatGPT";
   req(!e.files.some(p=>n.acks[other].dirty.some(x=>overlaps(p,x))),"PEER_DIRTY_CONFLICT");
   req(!Object.values(n.claims).some(c=>occupied(c)&&c.files.some(x=>e.files.some(p=>overlaps(x,p)))),"FILE_CONFLICT");
   n.claims[e.task]={actor:e.actor,mode:e.mode,head:e.head,files:e.files,contract:e.contract,gate_evidence:e.gate_evidence,state:"CLAIMED"};
  }else{
   req(claim&&occupied(claim),"NO_ACTIVE_CLAIM");
   if(e.type==="START"){req(claim.actor===e.actor&&claim.state==="CLAIMED","TRANSITION");claim.state="IN_PROGRESS";}
   else if(e.type==="DELIVER"){
    req(claim.actor===e.actor&&claim.state==="IN_PROGRESS"&&sha(e.commit)&&nonempty(e.evidence)&&Array.isArray(e.changed)&&e.changed.every(validpath),"DELIVERY");
    req(e.changed.every(p=>claim.files.includes(p)),"UNCLAIMED_FILE");
    req(nonempty(e.interface_version)&&nonempty(e.interface_diff),"INTERFACE_RECORD");
    claim.state="DELIVERED";claim.delivery={commit:e.commit,evidence:e.evidence,changed:e.changed,interface_version:e.interface_version,interface_diff:e.interface_diff};
   }else if(e.type==="REVIEW"){
    req(claim.actor!==e.actor&&claim.state==="DELIVERED"&&e.commit===claim.delivery.commit&&nonempty(e.evidence)&&["CHANGES_REQUIRED","REVIEWED"].includes(e.result),"CROSS_REVIEW");
    claim.review={actor:e.actor,result:e.result,evidence:e.evidence,commit:e.commit};claim.state=e.result;
   }else if(e.type==="REWORK"){req(claim.actor===e.actor&&claim.state==="CHANGES_REQUIRED","TRANSITION");claim.state="IN_PROGRESS";delete claim.delivery;delete claim.review;}
   else if(e.type==="CLOSE"){req(claim.actor!==e.actor&&claim.state==="REVIEWED"&&nonempty(e.evidence),"CLOSE_REVIEW");claim.state="CLOSED";claim.close_evidence=e.evidence;}
   else if(e.type==="BLOCK"){req(claim.actor===e.actor&&["CLAIMED","IN_PROGRESS"].includes(claim.state)&&nonempty(e.evidence),"BLOCK");claim.state="BLOCKED";claim.block=e.evidence;}
   else if(e.type==="RESUME"){req(claim.actor===e.actor&&claim.state==="BLOCKED"&&nonempty(e.evidence),"RESUME");claim.state="IN_PROGRESS";}
   else if(e.type==="CANCEL"){req(claim.actor!==e.actor&&nonempty(e.evidence),"PEER_CANCEL");claim.state="CANCELLED";claim.cancel_evidence=e.evidence;}
   else fail("UNKNOWN_EVENT");
  }
 }
 n.rev++;n.events.push({ ...e, rev:n.rev });return n;
}
function test(reduce,tasks){
 const initial={schema:1,rev:0,acks:{},claims:{},cost:[],events:[]};let s=initial,i=0;const H="a".repeat(40),G="b".repeat(40),results=[];
 const apply=(e)=>reduce(s,{expected_rev:s.rev,event_id:"e"+(++i),...e},tasks);
 const ok=(name,e)=>{s=apply(e);results.push(name)};
 const reject=(name,e,expected)=>{let err;try{apply(e)}catch(x){err=x.message}if(err!==expected)throw Error(name+":"+err);results.push(name)};
 const claim={type:"CLAIM",actor:"WorkBuddy",task:"AUTH-A0",head:H,contract:"R4",gate_evidence:"synthetic",mode:"IMPLEMENT",preflight_verified:true,files:["apps/core/a.java"]};
 reject("no peer ack",claim,"BOTH_ACK_REQUIRED");
 ok("ack WB",{type:"ACK",actor:"WorkBuddy",head:H,branch:"dev",dirty:[],evidence:"fixture"});
 ok("ack CG",{type:"ACK",actor:"ChatGPT",head:G,branch:"core",dirty:["apps/core/occupied.java"],evidence:"fixture"});
 reject("stale revision",{...claim,expected_rev:0},"STALE_REV");
 reject("wrong leader",{...claim,actor:"ChatGPT"},"NOT_LEAD");
 reject("dirty conflict",{...claim,files:["apps/core/occupied.java"]},"PEER_DIRTY_CONFLICT");
 reject("path traversal",{...claim,files:["apps/../a"]},"FILES");
 reject("protected",{...claim,files:["engineering-spec/a"]},"PROTECTED_PATH");
 reject("preflight",{...claim,preflight_verified:false},"IMPLEMENTATION_GATED");
 ok("claim",claim);
 reject("double claim",claim,"ALREADY_CLAIMED");
 const second={...claim,actor:"ChatGPT",task:"AUTH-A2-3-STEPUP",head:G,mode:"PREP"};
 reject("overlap",second,"FILE_CONFLICT");
 reject("conditional code",{...second,mode:"IMPLEMENT"},"IMPLEMENTATION_GATED");
 ok("start",{type:"START",actor:"WorkBuddy",task:claim.task});
 ok("block",{type:"BLOCK",actor:"WorkBuddy",task:claim.task,evidence:"fixture"});
 ok("resume",{type:"RESUME",actor:"WorkBuddy",task:claim.task,evidence:"fixture"});
 const delivery={type:"DELIVER",actor:"WorkBuddy",task:claim.task,commit:H,evidence:"fixture",changed:["apps/core/a.java"],interface_version:"none",interface_diff:"none"};
 reject("unclaimed file",{...delivery,changed:["apps/core/other.java"]},"UNCLAIMED_FILE");
 ok("deliver",delivery);
 const review={type:"REVIEW",actor:"ChatGPT",task:claim.task,commit:H,evidence:"fixture",result:"REVIEWED"};
 reject("self review",{...review,actor:"WorkBuddy"},"CROSS_REVIEW");
 reject("wrong sha",{...review,commit:G},"CROSS_REVIEW");
 ok("cross review",review);
 ok("close",{type:"CLOSE",actor:"ChatGPT",task:claim.task,evidence:"fixture"});
 ok("cost",{type:"COST",actor:"WorkBuddy",points:20,evidence:"fixture",period:"2026-12",observation_id:"1"});
 reject("duplicate cost",{type:"COST",actor:"WorkBuddy",points:20,evidence:"fixture",period:"2026-12",observation_id:"1"},"DUPLICATE_COST");
 return results;
}
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const root=path.dirname(fileURLToPath(import.meta.url));
const tasks=JSON.parse(fs.readFileSync(path.join(root,'../../project-management/c4/02-TASK-OWNERSHIP.json'),'utf8')).tasks;
if(process.argv[2]==='--selftest'){console.log(JSON.stringify(test(reduce,tasks),null,2));}else{const [state,event]=process.argv.slice(2);if(!state||!event)throw Error('usage: node control.mjs STATE.json EVENT.json');const s=JSON.parse(fs.readFileSync(state,'utf8'));const e=JSON.parse(fs.readFileSync(event,'utf8'));console.log(JSON.stringify(reduce(s,e,tasks),null,2));}
