
import {execFileSync} from "node:child_process";
import {writeFileSync,mkdirSync,existsSync,readFileSync} from "node:fs";
import {resolve,join} from "node:path";
import {createHash} from "node:crypto";
const paths={
  "queue": "project-management/IMPLEMENTATION-QUEUE.json",
  "families": "project-management/preparation/P1-FAMILY-SOURCE-INDEX.csv",
  "routes": "project-management/preparation/P16-02-API-ROUTE-AUTHORITY-CANDIDATES.csv",
  "schemas": "project-management/preparation/P16-02-SCHEMA-NAMESPACE-CANDIDATES.csv",
  "entities": "project-management/preparation/P16-03-ENTITY-AUTHORITY-CANDIDATES.csv",
  "actions": "project-management/preparation/P16-04-ACTION-PERMISSION-CANDIDATES.csv",
  "s7": "project-management/preparation/P16-06-S7-OPEN-GATE-ROUTING.csv",
  "owner": "project-management/preparation/P15-05-OWNER-CROSS-REMEDIATION-ROUTING.csv",
  "conflicts": "project-management/preparation/P16-05-HISTORICAL-CONFLICT-ROUTING.csv",
  "a0": "project-management/preparation/P2-A0-ACCEPTANCE-EVIDENCE-TEMPLATE.csv"
};
function csv(raw){
  const rows=[]; let row=[],field="",quoted=false,closed=false;
  function end(){row.push(field);field="";closed=false}
  function line(){end();if(row.some(x=>x!==""))rows.push(row);row=[]}
  raw=raw.replace(/^\uFEFF/,"");
  for(let i=0;i<raw.length;i++){const c=raw[i];if(quoted){if(c==='"'&&raw[i+1]==='"'){field+='"';i++}else if(c==='"'){quoted=false;closed=true}else field+=c;continue}
    if(c===',' ){end();continue}if(c==="\n"||c==="\r"){if(c==="\r"&&raw[i+1]==="\n")i++;line();continue}
    if(c==='"'&&!field&&!closed){quoted=true;continue}if(closed||c==='"')throw Error("Malformed CSV quoting");field+=c;
  }if(quoted)throw Error("Unclosed CSV quote");if(field||row.length||closed)line();const h=rows.shift();if(!h||new Set(h).size!==h.length)throw Error("Invalid CSV header");return rows.map((r,i)=>{if(r.length!==h.length)throw Error("CSV width mismatch at record "+(i+2));return Object.fromEntries(h.map((k,j)=>[k,r[j]]))});
}
function audit(input){
  const {data,source,control,development,declared,verifyPath}=input;const issues=[];const issue=(code,id,detail)=>issues.push({code,id,detail});
  const q=JSON.parse(data.queue);if(!Array.isArray(q.tasks)||!Array.isArray(q.allowed_implementation_task_ids))throw Error("Invalid queue");
  const fs=csv(data.families),rs=csv(data.routes),ss=csv(data.schemas),es=csv(data.entities),as=csv(data.actions);
  function groups(rows,key){const m=new Map();for(const x of rows){const k=key(x);if(!m.has(k))m.set(k,[]);m.get(k).push(x)}return m}
  function duplicates(rows,key,code){for(const [id,v] of groups(rows,key))if(v.length>1)issue(code,id,String(v.length))}
  const tasks=new Map(q.tasks.map(t=>[t.id,t]));duplicates(q.tasks,t=>t.id,"DUPLICATE_TASK");duplicates(fs,t=>t.family,"DUPLICATE_FAMILY");
  const allowed=new Set(q.allowed_implementation_task_ids);for(const id of allowed)if(!tasks.has(id)||tasks.get(id).executor!=="Muse")issue("INVALID_AUTHORIZED_ID",id,"Not a Muse task");
  for(const t of q.tasks){if(t.executor==="Muse"&&!allowed.has(t.id))issue("MUSE_TASK_NOT_AUTHORIZED",t.id,"Absent in allowed list");if(t.contract?.source_locator_state==="MISSING")issue("MISSING_CONTRACT",t.id,t.contract.source_locator);for(const d of t.dependencies??[])if(d.id===t.id)issue("SELF_DEPENDENCY",t.id,d.id);duplicates(t.dependencies??[],d=>d.id,"DUPLICATE_DEPENDENCY:"+t.id)}
  const edges=q.tasks.flatMap(t=>(t.dependencies??[]).filter(d=>tasks.has(d.id)).map(d=>[t.id,d.id]));const visiting=new Set(),done=new Set();function dfs(id){if(visiting.has(id)){issue("DEPENDENCY_CYCLE",id,"Queue-internal cycle");return}if(done.has(id))return;visiting.add(id);for(const [a,b] of edges)if(a===id)dfs(b);visiting.delete(id);done.add(id)}for(const id of tasks.keys())dfs(id);
  const split=x=>String(x??"").split(";").filter(Boolean);
  const expected=new Set(fs.flatMap(f=>split(f.requirements).map(r=>f.family+"|"+r)));
  for(const f of fs){const t=tasks.get(f.family);if(!t){issue("FAMILY_NOT_QUEUED",f.family,"Absent");continue}if([...split(t.requirements)].sort().join(";")!==split(f.requirements).sort().join(";"))issue("REQ_MAP_DRIFT",f.family,"Queue vs P1");if(!t.contract?.refs?.some(x=>x.path===f.signoff_path&&x.git_blob_sha===f.signoff_git_blob))issue("SIGNOFF_POINTER_DRIFT",f.family,"Queue vs P1");if(f.product_status_reported==="PARTIAL_Q7_DEFERRED"&&t.owner_authorization?.state!=="APPROVED_CONTINUOUS_PARTIAL_EXCLUDE_Q7")issue("PARTIAL_SCOPE_DRIFT",f.family,"Q7 exclusion missing")}
  const mapped=new Set(),filesChecked=new Set();let validMapRows=0;
  const manifestOK=declared&&declared.schema_version===1&&declared.implementation_sha===development&&Array.isArray(declared.requirement_links);
  if(declared&&!manifestOK)issue("INVALID_EVIDENCE_MANIFEST","manifest","Version, implementation SHA or requirement_links invalid");
  function checkFiles(paths,prefixes){
    if(!Array.isArray(paths)||!paths.length)return false;
    return paths.every(p=>{if(typeof p!=="string"||!prefixes.some(prefix=>p.startsWith(prefix))||!verifyPath(p)){issue("MISSING_OR_INVALID_EVIDENCE_PATH",String(p),"No tracked file at evidence commit");return false}filesChecked.add(p);return true})
  }
  if(manifestOK)for(const x of declared.requirement_links){const key=x.family_id+"|"+x.requirement_id;if(!expected.has(key)){issue("UNKNOWN_REQUIREMENT_LINK",key,"Not in P1");continue}if(mapped.has(key)){issue("DUPLICATE_REQUIREMENT_LINK",key,"Already counted");continue}const code=checkFiles(x.code_paths,["apps/"]),test=checkFiles(x.test_paths,["tests/","apps/"]);if(code&&test){mapped.add(key);validMapRows++}}
  const routeGroups=groups(rs,x=>x.normalized_candidate_key), schemaGroups=groups(ss,x=>x.schema_name),entityGroups=groups(es,x=>x.domain+"|"+x.candidate_entity);
  const overlaps=[...routeGroups].filter(([,v])=>v.length>1).map(([key,v])=>({key,operations:v.map(x=>({source:x.source,operation_id:x.original_operation_id}))}));
  const schemaOverlaps=[...schemaGroups].filter(([,v])=>v.length>1).map(([key,v])=>({key,sources:v.map(x=>x.source)}));duplicates(es,x=>x.domain+"|"+x.candidate_entity,"DUPLICATE_ENTITY_ID");
  function gate(name,id,status,pass){const rows=csv(data[name]);duplicates(rows,x=>x[id],"DUPLICATE_"+name.toUpperCase());return {name,total:rows.length,closed:rows.filter(x=>pass(x[status])).length,not_run:rows.filter(x=>x.actual==="NOT_RUN").length}}
  const gates=[gate("s7","blocker_id","closure_status",v=>v==="CLOSED"),gate("owner","id","closure",v=>v==="CLOSED"),gate("conflicts","conflict_id","closure_status",v=>v==="CLOSED"),gate("actions","action_group_id","freeze_gate",v=>v==="FROZEN"),gate("a0","id","actual",v=>v==="PASS")];
  const states={};for(const t of q.tasks)states[t.state]=(states[t.state]??0)+1;const domains={};for(const f of fs){const k=f.family.split("-")[0],v=domains[k]??(domains[k]={families:0,states:{},requirement_links:0,mapped_links:0});v.families++;const st=tasks.get(f.family)?.state??"MISSING";v.states[st]=(v.states[st]??0)+1;for(const req of split(f.requirements)){v.requirement_links++;if(mapped.has(f.family+"|"+req))v.mapped_links++}}
  const contractChecks={status:"NOT_VERIFIED",expected_operations:null,observed_operations:null,missing_routes:[],unexpected_routes:[],operation_id_mismatch:[],missing_tables:[],missing_columns:[],duplicate_routes:[],duplicate_tables:[]};
  // Explicit structured exports only; no guessing SQL/Java mappings or claiming runtime truth.
  if(manifestOK&&declared.api_db){const a=declared.api_db;
    if(a.contract_status!=="FROZEN"||!Array.isArray(a.expected_operations)||!Array.isArray(a.observed_operations)||!Array.isArray(a.observed_tables)){issue("INVALID_API_DB_EXPORT","api_db","Requires frozen contract and structured exports")}
    else{
      const routeKey=x=>String(x.method).toUpperCase()+" "+x.path;
      const exp=groups(a.expected_operations,routeKey),obs=groups(a.observed_operations,routeKey),tbl=groups(a.observed_tables,x=>x.table);
      contractChecks.status="DECLARED_EXPORT_COMPARISON_ONLY";contractChecks.expected_operations=exp.size;contractChecks.observed_operations=obs.size;
      for(const [k,v] of exp){if(v.length>1)contractChecks.duplicate_routes.push("expected:"+k);const o=obs.get(k);if(!o)contractChecks.missing_routes.push(k);else if(o[0].operation_id!==v[0].operation_id)contractChecks.operation_id_mismatch.push(k);
        for(const x of v)for(const ref of x.persistence??[]){const t=tbl.get(ref.table);if(!t)contractChecks.missing_tables.push(k+"|"+ref.table);else for(const col of ref.columns??[])if(!Array.isArray(t[0].columns)||!t[0].columns.includes(col))contractChecks.missing_columns.push(k+"|"+ref.table+"."+col)}}
      for(const [k,v] of obs){if(v.length>1)contractChecks.duplicate_routes.push("observed:"+k);if(!exp.has(k))contractChecks.unexpected_routes.push(k)}
      for(const [k,v] of tbl)if(v.length>1)contractChecks.duplicate_tables.push(k);
    }
  }
  return {schema_version:1,kind:"STATIC_AUDIT_NOT_RUNTIME_ACCEPTANCE",control_sha:control,development_sha:development,source,queue:{tasks:q.tasks.length,authorized:allowed.size,internal_dependency_edges:edges.length,states,production_authorized:q.release_authorized},coverage:{families:fs.length,unique_requirements:new Set(fs.flatMap(f=>split(f.requirements))).size,requirement_family_links:expected.size,verified_declared_links:manifestOK?validMapRows:null,tracked_files_checked:filesChecked.size,unmapped_links:manifestOK?[...expected].filter(x=>!mapped.has(x)):null,implementation_completion_rate:null,runtime_completion_rate:null},domains,gates,api_db:{candidate_declarations:rs.length,candidate_route_keys:routeGroups.size,relative_overlap_groups:overlaps.length,overlaps,schema_overlap_groups:schemaOverlaps.length,schema_overlaps:schemaOverlaps,candidate_entities:es.length,unique_domain_entity_keys:entityGroups.size,declared_export_checks:contractChecks},issues,limitations:["Candidate inventories do not establish frozen API, deployed routes or physical tables.","A verified declared link proves tracked path existence, not semantic requirement coverage or test success.","Gate results are source-ledger states, not independently rerun tests.","No code, build scripts, CI or SQL executed; no production access."]};
}
function html(report){
  const esc=s=>String(s??"—").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const tr=(...a)=>"<tr>"+a.map(x=>"<td>"+esc(x)+"</td>").join("")+"</tr>";
  const table=(head,rows)=>"<table><thead><tr>"+head.map(x=>"<th>"+esc(x)+"</th>").join("")+"</tr></thead><tbody>"+rows.join("")+"</tbody></table>";
  const bar=(n,total)=>'<div class="bar"><span style="width:'+Math.max(0,Math.min(100,total?100*n/total:0))+'%"></span></div>';
  const r=report,c=r.coverage,a=r.api_db;
  return '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>StudyWeave 研发审计</title><style>body{font:16px system-ui,sans-serif;background:#f5f7fa;color:#17253a;max-width:1120px;margin:28px auto;padding:0 20px}h1{font-size:28px}h2{margin-top:32px;font-size:21px}.notice{background:#fff3db;padding:14px;border-radius:8px}section{background:white;padding:18px;border-radius:10px;margin:16px 0;overflow:auto}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px}.metric{background:#e8eef5;padding:14px;border-radius:8px}.metric b{display:block;font-size:26px}table{border-collapse:collapse;width:100%;font-size:14px}td,th{padding:9px;text-align:left;border-bottom:1px solid #e3e7ee;overflow-wrap:anywhere}th{background:#eef2f7}.bar{width:100%;background:#dfe5ec;height:9px;border-radius:7px}.bar span{display:block;height:9px;background:#137b73;border-radius:7px}code{overflow-wrap:anywhere}small{color:#44566b}</style><body><h1>StudyWeave · 研发证据看板</h1><p class="notice">静态审计，非实际软件验收。未验证的完成率：未知。不会自动解除门禁。</p><small>控制提交：<code>'+esc(r.control_sha)+'</code><br>开发提交：<code>'+esc(r.development_sha)+'</code></small><section class="grid">'+[["任务",r.queue.tasks],["授权实施",r.queue.authorized],["产品能力族",c.families],["需求族关联",c.requirement_family_links],["已验证声明关联",c.verified_declared_links??"未知"],["实际完成率","未知"]].map(([k,v])=>'<div class="metric">'+esc(k)+'<b>'+esc(v)+'</b></div>').join("")+'</section><section><h2>任务状态</h2>'+table(["状态","数量"],Object.entries(r.queue.states).map(([k,v])=>tr(k,v)))+'<h2>分领域</h2>'+table(["领域","能力族","任务状态","需求关联","有文件声明"],Object.entries(r.domains).map(([k,v])=>tr(k,v.families,JSON.stringify(v.states),v.requirement_links,c.verified_declared_links===null?"未知":v.mapped_links)))+'</section><section><h2>原始门禁状态</h2>'+r.gates.map(g=>'<p>'+esc(g.name)+'：'+g.closed+'/'+g.total+'；NOT_RUN '+g.not_run+'</p>'+bar(g.closed,g.total)).join("")+'</section><section><h2>API / 数据库候选合同</h2><p>声明 '+a.candidate_declarations+'，相对路径键 '+a.candidate_route_keys+'，重叠组 '+a.relative_overlap_groups+'，Schema 同名组 '+a.schema_overlap_groups+'，候选实体 '+a.candidate_entities+'。</p><p>实际导出比对：'+esc(a.declared_export_checks.status)+'</p>'+table(["相对路径","来源声明"],a.overlaps.map(x=>tr(x.key,x.operations.map(y=>y.source+" # "+y.operation_id).join("; "))))+'<details><summary>结构化导出核查详情</summary><pre>'+esc(JSON.stringify(a.declared_export_checks,null,2))+'</pre></details></section><section><h2>异常及限制</h2>'+table(["异常","定位","说明"],r.issues.map(x=>tr(x.code,x.id,x.detail)))+'<p>'+r.limitations.map(esc).join("<br>")+'</p></section></body></html>';
}
function selfTest(){
 const assert=(v,m)=>{if(!v)throw Error(m)};
 const base={queue:JSON.stringify({tasks:[{id:"PLAN-01",executor:"Muse",state:"CONDITIONAL",requirements:"REQ-01",contract:{refs:[{path:"signoff",git_blob_sha:"abc"}]}}],allowed_implementation_task_ids:["PLAN-01"],release_authorized:false}),families:'family,requirements,signoff_path,signoff_git_blob,product_status_reported\nPLAN-01,REQ-01,signoff,abc,APPROVED_REPORTED_IN_STATUS\n',routes:'normalized_candidate_key,source,original_operation_id\nGET /x,a,x\nGET /x,b,y\n',schemas:'schema_name,source\nA,a\nA,b\n',entities:'domain,candidate_entity\nCore,users\n',actions:'action_group_id,freeze_gate,actual\nA,UNFROZEN,NOT_RUN\n',s7:'blocker_id,closure_status,actual\nB,OPEN,NOT_RUN\n',owner:'id,closure,actual\nO,OPEN,NOT_RUN\n',conflicts:'conflict_id,closure_status,actual\nC,OPEN,NOT_RUN\n',a0:'id,actual\nX,NOT_RUN\n'};
 let n=0;function check(x,m){assert(x,m);n++}
 const input={data:base,source:{},control:"a",development:"b",verifyPath:p=>p==="apps/a.java"||p==="tests/a.java"};
 const r=audit(input);check(r.coverage.verified_declared_links===null,"missing manifest must unknown");check(r.api_db.relative_overlap_groups===1,"relative collision");check(r.api_db.schema_overlap_groups===1,"schema collision");check(r.gates.every(g=>g.closed===0),"open gates");
 const declared={schema_version:1,implementation_sha:"b",requirement_links:[{family_id:"PLAN-01",requirement_id:"REQ-01",code_paths:["apps/a.java"],test_paths:["tests/a.java"]}],api_db:{contract_status:"FROZEN",expected_operations:[{method:"GET",path:"/x",operation_id:"x",persistence:[{table:"users",columns:["id","name"]}]}],observed_operations:[{method:"GET",path:"/x",operation_id:"wrong"}],observed_tables:[{table:"users",columns:["id"]}]}};
 const r2=audit({...input,declared});check(r2.coverage.verified_declared_links===1,"linked files");check(r2.api_db.declared_export_checks.operation_id_mismatch.length===1,"operation mismatch");check(r2.api_db.declared_export_checks.missing_columns.length===1,"column mismatch");check(r2.coverage.runtime_completion_rate===null,"runtime unknown");
 const bad=audit({...input,declared:{...declared,implementation_sha:"old"}});check(bad.issues.some(x=>x.code==="INVALID_EVIDENCE_MANIFEST"),"stale evidence");
 const miss=audit({...input,declared:{...declared,requirement_links:[{family_id:"PLAN-01",requirement_id:"REQ-01",code_paths:["apps/absent"],test_paths:["tests/a.java"]}]}});check(miss.coverage.verified_declared_links===0,"missing path");
 const cycle=JSON.parse(base.queue);cycle.tasks[0].dependencies=[{id:"PLAN-01"}];check(audit({...input,data:{...base,queue:JSON.stringify(cycle)}}).issues.some(x=>x.code==="DEPENDENCY_CYCLE"),"cycle");
 check(csv('a,b\r\n"x,y","z""q"\r\n')[0].b==='z"q',"CSV escaping");
 let thrown=false;try{csv('a,b\n1\n')}catch(e){thrown=true}check(thrown,"CSV malformed width");check(html({...r,control_sha:"<script>"}).includes("&lt;script&gt;"),"HTML escape");
 return {assertions:n,status:"PASS"};
}
function main(){
  const args=process.argv.slice(2);if(args.length===1&&args[0]==="--self-test"){console.log(JSON.stringify(selfTest()));return}
  if(![8,10].includes(args.length)||args[0]!=="--repo"||args[2]!=="--control"||args[4]!=="--development"||args[6]!=="--out"||(args.length===10&&args[8]!=="--manifest"))throw Error("Usage: node audit.mjs --repo REPO --control SHA --development SHA --out NEW_DIR [--manifest EXTERNAL_JSON]; or --self-test");
  const repo=resolve(args[1]),control=args[3],development=args[5],out=resolve(args[7]);
  if(!/^[a-f0-9]{40}$/.test(control)||!(/^[a-f0-9]{40}$/).test(development))throw Error("Require full SHA-1 commits");
  if(out===repo||out.startsWith(repo+"/")||out.startsWith(repo+"\\"))throw Error("Output directory must be outside repository");
  if(existsSync(out))throw Error("Output directory already exists; use a new directory");
  function git(...a){return execFileSync("git",["-C",repo,"--no-pager",...a],{maxBuffer:32*1024*1024,encoding:"buffer",env:{...process.env,GIT_OPTIONAL_LOCKS:"0",GIT_NO_REPLACE_OBJECTS:"1",GIT_CONFIG_NOSYSTEM:"1",GIT_CONFIG_GLOBAL:process.platform==="win32"?"NUL":"/dev/null"}})}
  function read(sha,p){return git("cat-file","blob",sha+":"+p)}
  function verifyPath(p){if(typeof p!=="string"||!(/^[A-Za-z0-9_./-]+$/).test(p)||p.split("/").some(x=>!x||x===".."||x===".")||p.length>300)return false;try{return /^100(?:644|755) blob [a-f0-9]{40}\t/.test(git("ls-tree",development,"--",p).toString())}catch{return false}}
  for(const sha of [control,development])if(git("cat-file","-t",sha).toString().trim()!=="commit")throw Error("Not a commit");
  const data={},source={};for(const [k,p] of Object.entries(paths)){const bytes=read(control,p);data[k]=bytes.toString("utf8");source[k]={path:p,git_blob_sha:createHash("sha1").update("blob "+bytes.length+"\0").update(bytes).digest("hex")}}
  // Explicit external evidence avoids requiring a committed manifest to contain its own commit SHA.
  let declared=null;if(args.length===10)declared=JSON.parse(readFileSync(resolve(args[9]),"utf8"));
  const report=audit({data,source,control,development,declared,verifyPath});
  mkdirSync(out,{recursive:false});writeFileSync(join(out,"audit.json"),JSON.stringify(report,null,2)+"\n",{flag:"wx"});writeFileSync(join(out,"dashboard.html"),html(report),{flag:"wx"});console.log(JSON.stringify({out,issues:report.issues.length,kind:report.kind}));
}
try{main()}catch(e){console.error(String(e.message??e));process.exitCode=1}
