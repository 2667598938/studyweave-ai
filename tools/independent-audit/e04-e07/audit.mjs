import {execFileSync} from "node:child_process";
import {readFileSync,writeFileSync,mkdirSync,existsSync} from "node:fs";
import {resolve,join} from "node:path";
import {createHash} from "node:crypto";
const paths={
  "pages": "research-archive/product-mainline/OWNER-19-R2-fullstack-R4/original/05-page-family-binding.csv",
  "components": "research-archive/product-mainline/OWNER-19-R2-fullstack-R4/original/06-user-component-register.csv",
  "properties": "research-archive/product-mainline/OWNER-19-R2-fullstack-R4/original/07-component-property-review.csv",
  "visual": "research-archive/LEARN-CROSS/R2/06-visual-acceptance.csv",
  "actions": "project-management/preparation/P16-04-ACTION-PERMISSION-CANDIDATES.csv",
  "actionTrace": "project-management/preparation/P11-04-144-ACTION-CLOSURE-TRACE.csv",
  "sources": "research-archive/LEARN-CROSS/R11/scope/sources.csv",
  "scope": "research-archive/LEARN-CROSS/R11/scope/SHMTU804-2027.csv",
  "papers": "research-archive/LEARN-CROSS/R11/papers/408-2019.csv",
  "knowledge": "research-archive/LEARN-CROSS/R11/knowledge/ledger.csv",
  "quality": "engineering-spec/product-freeze/reviews/KNOWLEDGE-ASSET-quality-gates.csv",
  "scenes": "project-management/preparation/P9-03-SCENE-EXECUTION-MATRIX.csv",
  "modelVisual": "project-management/preparation/P9-03-MODEL-VISUAL-TRACE.csv",
  "lru": "research-archive/LEARN-CROSS/R11/engine/lru-trace.json"
};
function csv(raw){
 const rows=[];let row=[],field="",q=false,closed=false;
 function end(){row.push(field);field="";closed=false}
 function line(){end();if(row.some(x=>x!==""))rows.push(row);row=[]}
 raw=raw.replace(/^\uFEFF/,"");
 for(let i=0;i<raw.length;i++){const c=raw[i];if(q){if(c==='"'&&raw[i+1]==='"'){field+='"';i++}else if(c==='"'){q=false;closed=true}else field+=c;continue}
 if(c===','){end();continue}if(c==="\n"||c==="\r"){if(c==="\r"&&raw[i+1]==="\n")i++;line();continue}if(c==='"'&&!field&&!closed){q=true;continue}if(closed||c==='"')throw Error("Malformed CSV");field+=c}
 if(q)throw Error("Unclosed CSV quote");if(field||row.length||closed)line();const h=rows.shift();if(!h||new Set(h).size!==h.length)throw Error("Invalid CSV header");return rows.map((r,i)=>{if(r.length!==h.length)throw Error("CSV width mismatch record "+(i+2));return Object.fromEntries(h.map((k,j)=>[k,r[j]]))})
}

function equal(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const keys=Object.keys(a);return keys.length===Object.keys(b).length&&keys.every(k=>Object.prototype.hasOwnProperty.call(b,k)&&equal(a[k],b[k]))}

function requireOK(v,msg){if(!v)throw Error(msg)}

function ints(a,min=0,max=Number.MAX_SAFE_INTEGER){return Array.isArray(a)&&a.length<=10000&&a.every(x=>Number.isSafeInteger(x)&&x>=min&&x<=max)}

function replayPages(pages,capacity,policy="LRU"){
 requireOK(ints(pages)&&Number.isInteger(capacity)&&capacity>=1&&capacity<=8&&["LRU","FIFO"].includes(policy),"Invalid page input");
 const state=[];let faults=0,replacements=0;return pages.map((page,i)=>{let event,evicted=null;const idx=state.indexOf(page);if(idx>=0){event="hit";if(policy==="LRU"){state.splice(idx,1);state.push(page)}}else{faults++;if(state.length===capacity){event="replace";evicted=state.shift();replacements++}else event="load";state.push(page)}return {step:i+1,page,event,evicted,state:[...state],faults,replacements}})
}

function cacheTrace(addresses,block=4,sets=4){
 requireOK(ints(addresses)&&Number.isInteger(block)&&block>0&&block<=1024&&Number.isInteger(sets)&&sets>0&&sets<=1024&&(block&(block-1))===0&&(sets&(sets-1))===0,"Invalid cache input");
 const tags=Array(sets).fill(null);return addresses.map(address=>{const b=Math.floor(address/block),index=b%sets,tag=Math.floor(b/sets),offset=address%block,hit=tags[index]===tag;tags[index]=tag;return {address,index,tag,offset,hit}})
}

function signedAdd(a,b,bits=8){
 requireOK(Number.isInteger(bits)&&bits>=2&&bits<=32,"Invalid width");const m=2**bits,h=m/2;requireOK(ints([a,b],-h,h-1),"Operand outside signed range");
 const u=(a+m)%m,v=(b+m)%m,raw=u+v,res=raw%m,sum=res>=h?res-m:res;return {bits,bit_vector:res.toString(2).padStart(bits,"0"),signed_result:sum,carry:raw>=m,overflow:a+b< -h||a+b>=h}
}

function stackTrace(ops,capacity){
 requireOK(Array.isArray(ops)&&ops.length<=10000&&Number.isInteger(capacity)&&capacity>=1&&capacity<=32,"Invalid stack input");const stack=[];return ops.map(o=>{requireOK(o&&["push","pop"].includes(o.op)&&(o.op==="pop"||Number.isSafeInteger(o.value)),"Invalid stack operation");let status="OK",value=null;if(o.op==="push"){if(stack.length===capacity)status="FULL";else stack.push(o.value)}else if(!stack.length)status="EMPTY";else value=stack.pop();return {status,value,state:[...stack]}})
}

function pixelDiff(base,current,threshold=0){
 const good=x=>x&&Number.isInteger(x.width)&&x.width>0&&Number.isInteger(x.height)&&x.height>0&&x.width*x.height<=262144&&Array.isArray(x.rgba)&&x.rgba.length===x.width*x.height*4&&x.rgba.every(v=>Number.isInteger(v)&&v>=0&&v<=255);
 requireOK(good(base)&&good(current)&&Number.isInteger(threshold)&&threshold>=0&&threshold<=255,"Invalid bounded RGBA input");if(base.width!==current.width||base.height!==current.height)return {status:"DIMENSION_MISMATCH",changed_fraction:null};
 let changed=0,maxDelta=0;for(let i=0;i<base.rgba.length;i+=4){let d=0;for(let j=0;j<4;j++)d=Math.max(d,Math.abs(base.rgba[i+j]-current.rgba[i+j]));maxDelta=Math.max(maxDelta,d);if(d>threshold)changed++}return {status:"COMPARED",changed_pixels:changed,total_pixels:base.width*base.height,changed_fraction:changed/(base.width*base.height),max_channel_delta:maxDelta}
}

function audit(input){
 const {data,source,control,development,manifest=null}=input,issues=[];const flag=(code,id,detail)=>issues.push({code,id,detail});
 const read=k=>csv(data[k]),pages=read("pages"),components=read("components"),props=read("properties"),visual=read("visual"),actions=read("actions"),trace=read("actionTrace"),sources=read("sources"),scope=read("scope"),papers=read("papers"),knowledge=read("knowledge"),quality=read("quality"),scenes=read("scenes"),mv=read("modelVisual");
 const by=(rows,key)=>{const m=new Map();for(const row of rows){const k=row[key];if(!k){flag("EMPTY_ID",key,"Missing id");continue}if(m.has(k))flag("DUPLICATE_ID",k,key);else m.set(k,row)}return m};
 const count=(rows,key)=>{const out={};for(const row of rows){const k=row[key]||"(blank)";out[k]=(out[k]||0)+1}return out};
 const pageSet=new Set(pages.map(x=>x.page_ref)),comp=by(components,"historical_component_id"),prop=by(props,"r4_property_ref"),acts=by(actions,"action_group_id"),tr=by(trace,"action_group_id"),src=by(sources,"id"),kn=by(knowledge,"id"),sc=by(scenes,"scene_id");by(papers,"q");by(scope,"module");by(quality,"id");by(mv,"trace_id");
 for(const c of components)if(!pageSet.has(c.page_ref))flag("ORPHAN_COMPONENT",c.historical_component_id,c.page_ref);
 for(const p of props)if(!comp.has(p.component_id))flag("ORPHAN_PROPERTY",p.r4_property_ref,p.component_id);
 for(const a of actions){const t=tr.get(a.action_group_id);if(!t)flag("MISSING_ACTION_TRACE",a.action_group_id,"No P11 record");else if(a.capability!==t.capability||a.boundary!==t.boundary||a.candidate_intents!==t.intents)flag("ACTION_TRACE_DRIFT",a.action_group_id,"Capability/boundary/intents mismatch")}
 for(const a of trace)if(!acts.has(a.action_group_id))flag("ORPHAN_ACTION_TRACE",a.action_group_id,"No P16 record");
 for(const [kind,rows] of [["scope",scope],["paper",papers]])for(const x of rows)if(!src.has(x.source))flag("UNKNOWN_SOURCE",x.module||x.q,kind);
 const validManifest=manifest&&manifest.schema_version===1&&manifest.implementation_sha===development;
 if(manifest&&!validManifest)flag("STALE_OR_INVALID_MANIFEST","manifest","Version or implementation SHA mismatch");
 const m=validManifest?manifest:{},visualChecks=[],actionChecks=[],knowledgeChecks=[],modelChecks=[];
 const evidenceRef=x=>typeof x==="string"&&x.trim().length>0&&x.length<=500;
 for(const x of Array.isArray(m.visual_cases)?m.visual_cases:[]){try{requireOK(pageSet.has(x.page_ref),"Unknown page");requireOK(evidenceRef(x.baseline_ref)&&evidenceRef(x.current_ref)&&evidenceRef(x.browser)&&evidenceRef(x.viewport),"Missing screenshot context");requireOK(typeof x.allowed_fraction==="number"&&x.allowed_fraction>=0&&x.allowed_fraction<=1,"Invalid threshold");const d=pixelDiff(x.baseline,x.current,x.channel_threshold??0);visualChecks.push({page_ref:x.page_ref,viewport:x.viewport,baseline_ref:x.baseline_ref,current_ref:x.current_ref,...d,within_declared_threshold:d.status==="COMPARED"&&d.changed_fraction<=x.allowed_fraction})}catch(e){flag("VISUAL_INPUT_INVALID",x?.page_ref??"unknown",String(e.message))}}
 const actionSeen=new Set();
 for(const x of Array.isArray(m.action_cases)?m.action_cases:[]){const a=acts.get(x.group_id),key=x.group_id+"|"+x.intent_id;if(actionSeen.has(key)){flag("DUPLICATE_ACTION_CASE",key,"Repeated case");continue}actionSeen.add(key);if(!a||!evidenceRef(x.intent_id)||!String(a.candidate_intents).split(";").map(v=>v.trim()).includes(x.intent_id)){flag("INVALID_ACTION_CASE",key,"Unknown group or unmapped candidate intent");continue}
 const required=["schema_ref","handler_ref","acl_ref","approval_ref","billing_ref","receipt_ref"],negative=["unauthorized","exam_locked","revoked","duplicate","unknown_receipt"];const missing=required.filter(k=>!evidenceRef(x[k])),missingNegative=negative.filter(k=>!evidenceRef(x.negative_cases?.[k]?.evidence_ref)||x.negative_cases[k].observed!=="PASS");
 const pos=evidenceRef(x.positive_case?.evidence_ref)&&x.positive_case.observed==="PASS";const modeKnown=["READ","PREVIEW","HUMAN_HANDOFF","DIRECT_AI_MUTATION","UI_ONLY"].includes(x.execution_mode);const humanViolation=x.execution_mode==="DIRECT_AI_MUTATION"&&a.boundary!=="DIRECT";
 actionChecks.push({group_id:x.group_id,intent_id:x.intent_id,missing_refs:missing,missing_negative_cases:missingNegative,positive_declared_pass:pos,human_boundary_violation:humanViolation,execution_mode_known:modeKnown,declared_evidence_complete:!missing.length&&!missingNegative.length&&pos&&!humanViolation&&modeKnown})}
 const assetSeen=new Set();for(const x of Array.isArray(m.knowledge_assets)?m.knowledge_assets:[]){if(!x||!evidenceRef(x.asset_id)||assetSeen.has(x.asset_id)){flag("INVALID_OR_DUPLICATE_ASSET",x?.asset_id??"unknown","Missing/duplicate asset");continue}assetSeen.add(x.asset_id);const required=["content_version","content_sha256","official_scope_ref","source_locator","rights_ref","review_ref","mapping_ref"];const missing=required.filter(k=>!evidenceRef(x[k]));if(!/^[a-f0-9]{64}$/.test(x.content_sha256??"")&&!missing.includes("content_sha256"))missing.push("content_sha256");const qualified=!missing.length&&x.rights==="ALLOW_PUBLISH"&&x.review==="APPROVED"&&x.scope_verified===true;knowledgeChecks.push({asset_id:x.asset_id,missing,declared_release_prerequisites:qualified,actual_release_verified:false})}
 const oracles={LRU:x=>replayPages(x.pages,x.capacity),FIFO:x=>replayPages(x.pages,x.capacity,"FIFO"),DIRECT_CACHE:x=>cacheTrace(x.addresses,x.block,x.sets),SIGNED_ADD:x=>signedAdd(x.a,x.b,x.bits),STACK:x=>stackTrace(x.ops,x.capacity)};const oracleScenes={LRU:"E10",FIFO:"E10",DIRECT_CACHE:"E05",SIGNED_ADD:"E06",STACK:"E01"};
 for(const x of Array.isArray(m.model_cases)?m.model_cases:[]){try{requireOK(sc.has(x.scene_id)&&Object.hasOwn(oracles,x.oracle)&&oracleScenes[x.oracle]===x.scene_id&&evidenceRef(x.run_ref)&&evidenceRef(x.engine_version),"Unknown scene/oracle or missing provenance");const expected=oracles[x.oracle](x.input);modelChecks.push({scene_id:x.scene_id,oracle:x.oracle,run_ref:x.run_ref,match:equal(expected,x.observed),expected})}catch(e){flag("MODEL_INPUT_INVALID",x?.scene_id??"unknown",String(e.message))}}
 const original=JSON.parse(data.lru),replay=replayPages(original.map(x=>x.page),4),matches=replay.filter((x,i)=>equal(x,original[i])).length;
 return {schema_version:1,kind:"STATIC_AND_REFERENCE_AUDIT_NOT_SOFTWARE_ACCEPTANCE",control_sha:control,development_sha:development,source,
 E04:{page_bindings:pages.length,distinct_pages:pageSet.size,user_pages:[...pageSet].filter(x=>/^U\d+$/.test(x)).length,owner_pages:[...pageSet].filter(x=>/^O\d+$/.test(x)).length,registered_components:comp.size,property_candidates:prop.size,property_statuses:count(props,"status"),property_classes:count(props,"candidate_class"),property_review_required:props.filter(x=>x.candidate_class==="REVIEW_REQUIRED").length,learning_visual_criteria:visual.length,actual_browser_coverage:null,declared_pixel_comparisons:validManifest?visualChecks:null},
 E05:{action_groups:acts.size,trace_groups:tr.size,boundaries:count(actions,"boundary"),freeze_states:count(actions,"freeze_gate"),actual_states:count(actions,"actual"),declared_intent_cases:validManifest?actionChecks:null,actual_action_coverage:null},
 E06:{source_registrations:src.size,university_scope_modules:scope.length,university_scope_release:count(scope,"release"),paper_topic_rows:papers.length,paper_reference_states:count(papers,"reference_status"),knowledge_drafts:kn.size,knowledge_states:count(knowledge,"state"),subjects_in_draft_ledger:[...new Set(knowledge.map(x=>x.subject))],quality_gates:quality.length,formal_syllabus_coverage:null,full_paper_verified:null,declared_asset_checks:validManifest?knowledgeChecks:null},
 E07:{scene_candidates:sc.size,model_reference_rows:mv.filter(x=>x.role==="MODEL_REFERENCE_CANDIDATE").length,visual_trace_rows:mv.length-mv.filter(x=>x.role==="MODEL_REFERENCE_CANDIDATE").length,reference_oracles:Object.keys(oracles),reference_lru:{steps:replay.length,matched:matches,faults:replay.at(-1)?.faults,replacements:replay.at(-1)?.replacements,match:matches===original.length,capacity:4,actual_software_acceptance:"NOT_RUN"},declared_model_checks:validManifest?modelChecks:null,actual_engine_coverage:null},
 issues,limitations:["No browser, screenshots, live AI handlers, published curriculum, real engine or production accessed.","Raw RGBA comparison is bounded offline input comparison, not browser screenshot capture or full accessibility review.","Action and asset declarations are evidence-completeness checks, not verified authority, approval, billing or release.","R11 804 scope is institution-specific; 2019 408 entries are topic/reference rows, not verified complete exam; seven drafts are not complete courses.","Reference algorithms are bounded educational models; compare real run exports only after provenance review."]};
}

function selfTest(){
 let n=0;const t=(v,msg)=>{requireOK(v,msg);n++};const reject=fn=>{try{fn();return false}catch{return true}};
 t(equal({a:1,b:[2]},{b:[2],a:1}),"key order");t(!equal([1],[2]),"array mismatch");t(csv('\uFEFFa,b\r\n"x,y","z""q"\r\n')[0].b==='z"q',"CSV");t(reject(()=>csv("a,b\n1\n")),"CSV width");
 const pix={width:1,height:1,rgba:[0,0,0,255]},pix2={width:1,height:1,rgba:[10,0,0,255]};
 t(pixelDiff(pix,pix).changed_fraction===0,"identical pixels");t(pixelDiff(pix,pix2).changed_fraction===1,"different pixels");t(pixelDiff(pix,pix2,10).changed_fraction===0,"threshold");t(pixelDiff(pix,{width:2,height:1,rgba:[0,0,0,255,0,0,0,255]}).status==="DIMENSION_MISMATCH","dimensions");t(reject(()=>pixelDiff(pix,{...pix,rgba:[-1,0,0,255]})),"invalid pixels");
 t(replayPages([1,2,1,3],2).at(-1).evicted===2,"LRU");t(replayPages([1,2,1,3],2,"FIFO").at(-1).evicted===1,"FIFO hit no reorder");t(reject(()=>replayPages([1],0)),"capacity zero");t(replayPages([],1).length===0,"empty trace");
 t(cacheTrace([0,1,16,0]).map(x=>x.hit).join(",")==="false,true,false,false","cache conflict");t(reject(()=>cacheTrace([0],3,4)),"cache block invalid");t(cacheTrace([19])[0].offset===3,"offset");
 t(signedAdd(127,1).overflow&&signedAdd(127,1).signed_result===-128&&!signedAdd(127,1).carry,"positive overflow");t(!signedAdd(-1,1).overflow&&signedAdd(-1,1).carry,"carry vs overflow");t(signedAdd(-128,-1).overflow&&signedAdd(-128,-1).signed_result===127,"negative overflow");t(reject(()=>signedAdd(128,1)),"operand range");
 const s=stackTrace([{op:"pop"},{op:"push",value:1},{op:"push",value:2},{op:"pop"}],1);
 t(s[0].status==="EMPTY"&&s[0].state.length===0,"empty stack");t(s[2].status==="FULL"&&equal(s[2].state,[1]),"full stack preserves state");t(s[3].value===1&&s[3].state.length===0,"pop");t(reject(()=>stackTrace([],0)),"stack capacity");
 return {assertions:n,status:"PASS"}
}
function main(){
 const a=process.argv.slice(2);if(a.length===1&&a[0]==="--self-test"){console.log(JSON.stringify(selfTest()));return}
 requireOK([8,10].includes(a.length)&&a[0]==="--repo"&&a[2]==="--control"&&a[4]==="--development"&&a[6]==="--out"&&(a.length===8||a[8]==="--manifest"),"Usage: node audit.mjs --repo REPO --control SHA --development SHA --out NEW_DIR [--manifest JSON]");
 const repo=resolve(a[1]),control=a[3],development=a[5],out=resolve(a[7]);requireOK(/^[a-f0-9]{40}$/.test(control)&&/^[a-f0-9]{40}$/.test(development),"Full commit SHA required");requireOK(out!==repo&&!out.startsWith(repo+"/")&&!out.startsWith(repo+"\\")&&!existsSync(out),"New output directory outside repository required");
 function git(...args){return execFileSync("git",["-C",repo,"--no-pager",...args],{maxBuffer:32*1024*1024,env:{...process.env,GIT_OPTIONAL_LOCKS:"0",GIT_NO_REPLACE_OBJECTS:"1",GIT_CONFIG_NOSYSTEM:"1",GIT_CONFIG_GLOBAL:process.platform==="win32"?"NUL":"/dev/null"}})}
 for(const sha of [control,development])requireOK(git("cat-file","-t",sha).toString().trim()==="commit","Not a commit");
 const data={},source={};for(const [k,p] of Object.entries(paths)){const b=git("cat-file","blob",control+":"+p);data[k]=b.toString("utf8");source[k]={path:p,git_blob_sha:createHash("sha1").update("blob "+b.length+"\0").update(b).digest("hex")}}
 const manifest=a.length===10?JSON.parse(readFileSync(resolve(a[9]),"utf8")):null;
 const result=audit({data,source,control,development,manifest});mkdirSync(out);writeFileSync(join(out,"audit.json"),JSON.stringify(result,null,2)+"\n",{flag:"wx"});console.log(JSON.stringify({out,issues:result.issues.length,kind:result.kind}));
}
try{main()}catch(e){console.error(String(e.message??e));process.exitCode=1}
