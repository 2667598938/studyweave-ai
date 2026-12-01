// Pure reference state transitions; caller must serialize by document and authenticate receipts.
export function begin(doc, targets) {
 if(doc.state!=='ACTIVE'||!Number.isSafeInteger(doc.epoch)||doc.epoch<1||doc.epoch===Number.MAX_SAFE_INTEGER||!Array.isArray(targets)||!targets.length||targets.some(x=>typeof x!=='string'||!x)||new Set(targets).size!==targets.length) throw Error('invalid manifest');
 return {...doc,state:'DELETING',epoch:doc.epoch+1,targets:Object.fromEntries(targets.map(x=>[x,null]))};
}
export function acknowledge(doc,epoch,target,evidence) {
 if(!['DELETING','DELETED'].includes(doc.state)||epoch!==doc.epoch||!Object.hasOwn(doc.targets,target)||typeof evidence!=='string'||!evidence)throw Error('invalid receipt');
 if(doc.targets[target]!==null&&doc.targets[target]!==evidence)throw Error('conflict');
 const targets={...doc.targets,[target]:evidence};return {...doc,targets,state:Object.values(targets).every(x=>x!==null)?'DELETED':'DELETING'};
}
export function workerCanWrite(doc,epoch,revision){return doc.state==='ACTIVE'&&doc.epoch===epoch&&doc.version===revision;}
