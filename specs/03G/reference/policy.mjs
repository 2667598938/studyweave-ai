export const COPIES=Object.freeze(["object","parse","chunks","vector","fulltext","cache","delivery_export","backup"]);
export function allow(doc,ctx,snapshot){
 if(!doc||!ctx||!snapshot||ctx.authority!==true||ctx.exam!==false||!ctx.principal||!["SEARCH","READ","SEND","PUBLISH","EXPORT"].includes(ctx.purpose))return false;
 if(doc.state!=="ACTIVE"||!Number.isSafeInteger(doc.epoch)||doc.epoch<0||!doc.version||snapshot.doc!==doc.id||snapshot.epoch!==doc.epoch||snapshot.version!==doc.version||snapshot.principal!==ctx.principal||snapshot.purpose!==ctx.purpose||!Number.isFinite(ctx.now)||!Number.isFinite(snapshot.exp)||ctx.now>=snapshot.exp)return false;
 if(doc.scope==="PRIVATE"){if(!doc.owner||doc.owner!==ctx.principal)return false;}else if(doc.scope==="PUBLIC"){if(doc.owner!==null||doc.reviewed!==true)return false;}else return false;
 if(ctx.purpose==="SEND"&&(ctx.localOnly!==false||ctx.externalPermit!==true||doc.externalConsent!==true))return false;
 return true;
}
export function revoke(doc){if(doc.state==="DELETING"||doc.state==="DELETED")return doc;if(doc.state!=="ACTIVE"||!Number.isSafeInteger(doc.epoch)||doc.epoch<0||doc.epoch>=Number.MAX_SAFE_INTEGER)throw Error("invalid state");return {...doc,state:"DELETING",epoch:doc.epoch+1,receipts:{}};}
export function receipt(doc,kind,epoch,status){if(doc.state!=="DELETING"||epoch!==doc.epoch||!COPIES.includes(kind)||!["CLEARED","PENDING","FAILED"].includes(status))throw Error("invalid receipt");if(doc.receipts[kind]==="CLEARED"&&status!=="CLEARED")throw Error("conflicting receipt");const receipts={...doc.receipts,[kind]:status};return {...doc,receipts,state:COPIES.every(k=>receipts[k]==="CLEARED")?"DELETED":"DELETING"};}
