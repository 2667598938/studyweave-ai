import assert from "node:assert/strict";
import {allow,revoke,receipt,COPIES} from "../reference/policy.mjs";
const d={id:"d",owner:"a",scope:"PRIVATE",state:"ACTIVE",epoch:1,version:"v1",externalConsent:true};
const c={principal:"a",authority:true,exam:false,purpose:"READ",now:1};
const s={doc:"d",principal:"a",epoch:1,version:"v1",purpose:"READ",exp:2};
let n=0;const check=(name,fn)=>{fn();n++;console.log("PASS "+name)};
check("owner read",()=>assert.equal(allow(d,c,s),true));
for(const [name,dd,cc,ss] of [
["other owner",d,{...c,principal:"b"},{...s,principal:"b"}],["unknown authority",d,{...c,authority:false},s],["exam",d,{...c,exam:true},s],["unknown exam",d,{...c,exam:undefined},s],["expired",d,{...c,now:2},s],["wrong version",d,c,{...s,version:"v0"}],["wrong epoch",d,c,{...s,epoch:0}],["wrong purpose",d,c,{...s,purpose:"SEARCH"}],["wrong document",d,c,{...s,doc:"x"}],["sandbox",{...d,scope:"SANDBOX"},c,s],["public unreviewed",{...d,scope:"PUBLIC",owner:null},c,s],["public owner conflict",{...d,scope:"PUBLIC",reviewed:true},c,s],["invalid clock",d,{...c,now:NaN},s],["unknown purpose",d,{...c,purpose:"ADMIN"},{...s,purpose:"ADMIN"}],["missing owner",{...d,owner:null},c,s]])check(name,()=>assert.equal(allow(dd,cc,ss),false));
check("reviewed public",()=>assert.equal(allow({...d,scope:"PUBLIC",owner:null,reviewed:true},c,s),true));
const send={...c,purpose:"SEND",localOnly:false,externalPermit:true},ss={...s,purpose:"SEND"};
check("authorized send",()=>assert.equal(allow(d,send,ss),true));
for(const [name,dd,cc] of [["local only",d,{...send,localOnly:true}],["no permit",d,{...send,externalPermit:false}],["no consent",{...d,externalConsent:false},send]])check(name,()=>assert.equal(allow(dd,cc,ss),false));
let x=revoke(d);check("revoked old snapshot",()=>assert.equal(allow(x,c,s),false));check("idempotent revoke",()=>assert.equal(revoke(x),x));check("stale receipt",()=>assert.throws(()=>receipt(x,"object",1,"CLEARED")));check("unknown copy",()=>assert.throws(()=>receipt(x,"other",2,"CLEARED")));x=receipt(x,"backup",2,"FAILED");check("failed backup pending",()=>assert.equal(x.state,"DELETING"));for(const k of COPIES.filter(k=>k!=="backup"))x=receipt(x,k,2,"CLEARED");check("backup blocks completion",()=>assert.equal(x.state,"DELETING"));check("conflicting receipt",()=>assert.throws(()=>receipt(x,"object",2,"FAILED")));x=receipt(x,"backup",2,"CLEARED");check("all cleared",()=>assert.equal(x.state,"DELETED"));check("deleted cannot read",()=>assert.equal(allow(x,c,{...s,epoch:2}),false));console.log(n+" passed");
