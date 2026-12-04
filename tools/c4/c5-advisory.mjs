// C5 optional advisory development check. No external actions, no activation authority.
function assess(input, tasks) {
 const errors=[], warnings=[], activation=[];
 const valid=p=>typeof p==="string"&&/^[A-Za-z0-9_.\/-]+$/.test(p)&&p.split("/").every(x=>x&&x!=="."&&x!==".."&&x.toLowerCase()!==".git"&&!x.endsWith("."));
 const within=(p,r)=>p.toLowerCase()===r.toLowerCase()||p.toLowerCase().startsWith(r.toLowerCase()+"/");
 const overlap=(p,r)=>within(p,r)||within(r,p);
 const t=tasks.find(x=>x.id===input.task);
 if(!t||t.lead!==input.actor)errors.push("TASK_OWNER");
 if(input.task==="AUTH-A0-REVIEW")errors.push("AUDIT_ONLY");
 if(input.stopChecked!==true||input.stopped!==false)errors.push("STOP_OR_UNKNOWN");
 if(input.isolated!==true||input.noLiveServices!==true)errors.push("ISOLATION_REQUIRED");
 if(!["ChatGPT","WorkBuddy"].includes(input.actor)||!Array.isArray(input.files)||!input.files.length||!input.files.every(valid))errors.push("INVALID_INPUT");
 else {
  const reserved=["engineering-spec","project-management",".github","tools/c4","tools/independent-audit"];
  const wb=["apps/core/src/main/java/com/studyweave/a0","apps/core/src/main/resources","apps/core/pom.xml","apps/core/mvnw","apps/core/.mvn","apps/web","infra","tests/evidence"];
  const cg=["apps/core/src/main/java/com/studyweave/domain","packages/engines","knowledge-assets"];
  const peer=input.actor==="WorkBuddy"?cg:wb;
  for(const p of input.files){
   if(reserved.some(r=>overlap(p,r)))errors.push("PROTECTED_PATH:"+p);
   else if(peer.some(r=>overlap(p,r)))errors.push("PEER_OWNERSHIP:"+p);
   else if(![...wb,...cg,"c4-preparation/"+input.actor].some(r=>within(p,r)))warnings.push("NEW_PATH_CHECK_OWNERSHIP:"+p);
  }
  if(Array.isArray(input.peerFiles)&&input.peerFiles.every(valid)){if(input.files.some(p=>input.peerFiles.some(r=>overlap(p,r))))errors.push("ACTUAL_FILE_CONFLICT");}else warnings.push("PEER_STATUS_UNKNOWN_CHECK_SHARED_PATHS");
 }
 if(input.contractReady!==true)activation.push("CONTRACT_PENDING");
 if(input.dependenciesReady!==true)activation.push("DEPENDENCIES_PENDING");
 if(input.actualAcceptance!==true)activation.push("ACCEPTANCE_PENDING");
 if(input.independentReview!==true)activation.push("REVIEW_PENDING");
 if(input.task==="AUTH-A0"&&input.a0Preflight!==true)errors.push("A0_PREFLIGHT_REQUIRED");
 return {development:errors.length?"BLOCKED":"ISOLATED_DEVELOPMENT_ALLOWED",errors,warnings,activation:"NOT_AUTHORIZED_BY_THIS_TOOL",activationEvidenceGaps:activation};
}
function selftest(assess,tasks){
 const t=tasks.find(x=>x.id==="AUTH-A0"), other=tasks.find(x=>x.lead==="WorkBuddy"&&x.id!=="AUTH-A0"), core=tasks.find(x=>x.lead==="ChatGPT"&&x.id!=="AUTH-A0-REVIEW");
 const i={task:t.id,actor:t.lead,stopChecked:true,stopped:false,isolated:true,noLiveServices:true,a0Preflight:true,files:["apps/web/src/a.ts"]};
 const cases=[
 ["no peer ACK",i,"ISOLATED_DEVELOPMENT_ALLOWED"],
 ["later assigned task without A0 closure",{...i,task:other.id,a0Preflight:false},"ISOLATED_DEVELOPMENT_ALLOWED"],
 ["ChatGPT assigned core",{...i,task:core.id,actor:"ChatGPT",files:["packages/engines/probe.ts"]},"ISOLATED_DEVELOPMENT_ALLOWED"],
 ["wrong actor",{...i,actor:"ChatGPT"},"BLOCKED"],
 ["actual stop",{...i,stopped:true},"BLOCKED"],
 ["unknown stop",{...i,stopChecked:false},"BLOCKED"],
 ["unsafe environment",{...i,isolated:false},"BLOCKED"],
 ["live service",{...i,noLiveServices:false},"BLOCKED"],
 ["A0 preflight absent",{...i,a0Preflight:false},"BLOCKED"],
 ["protected spec",{...i,files:["engineering-spec/x.md"]},"BLOCKED"],
 ["peer-owned path",{...i,files:["packages/engines/a.ts"]},"BLOCKED"],
 ["real overlap",{...i,peerFiles:["apps/web/src"]},"BLOCKED"],
 ["traversal",{...i,files:["apps/web/../a"]},"BLOCKED"],
 ["audit not development",{...i,task:"AUTH-A0-REVIEW",actor:"ChatGPT"},"BLOCKED"]
 ];
 for(const [name,v,expected] of cases){if(assess(v,tasks).development!==expected)throw Error(name);}
 const a=assess({...i,contractReady:true,dependenciesReady:true,actualAcceptance:true,independentReview:true},tasks);if(a.activation!=="NOT_AUTHORIZED_BY_THIS_TOOL")throw Error("activation bypass");
 return [...cases.map(x=>x[0]),"never grants activation"];
}
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const root=path.dirname(fileURLToPath(import.meta.url));
const tasks=JSON.parse(fs.readFileSync(path.join(root,'../../project-management/c4/02-TASK-OWNERSHIP.json'),'utf8')).tasks;
if(process.argv[2]==='--selftest'){console.log(JSON.stringify(selftest(assess,tasks),null,2));}else{if(!process.argv[2])throw Error('usage: c5-advisory.mjs INPUT.json');const r=assess(JSON.parse(fs.readFileSync(process.argv[2],'utf8')),tasks);console.log(JSON.stringify(r,null,2));if(r.errors.length)process.exitCode=1;}
