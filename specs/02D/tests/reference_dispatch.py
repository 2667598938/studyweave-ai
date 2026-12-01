"""Pure reference semantics. No DB/Redis/network; production implementation must independently validate."""
from dataclasses import dataclass,replace
from fractions import Fraction
from math import ceil

def route(*,authorized=True,exam=False,answer_tool=False,mode='AUTO',local=False,ambiguous=False,explicit=False,model_available=True,consent=False):
    if not authorized or (exam and answer_tool): return 'DENY'
    if ambiguous: return 'CLARIFY'
    if local and not explicit: return 'LOCAL_EXECUTE'
    if mode=='LOCAL_ONLY': return 'LOCAL_EXECUTE' if local else 'UNAVAILABLE'
    if not model_available: return 'UNAVAILABLE'
    return 'CLOUD_EXECUTE' if consent else 'NEED_BUDGET'

def rank(candidates,weights):
    if len(weights)!=3 or any(type(w)!=int or w<0 for w in weights) or sum(weights)!=10000: raise ValueError('weights')
    rows=[]
    for model,eligible,scores in candidates:
        if not eligible or scores is None:continue
        if len(scores)!=3 or any(type(s)!=int or not 0<=s<=10000 for s in scores):raise ValueError('scores')
        rows.append((model,sum(w*s for w,s in zip(weights,scores))))
    return sorted(rows,key=lambda x:(-x[1],x[0]))

@dataclass(frozen=True)
class Bucket:
    tokens:Fraction
    cap:int
    per_ms:Fraction
    last_ms:int

def take(buckets,costs,now):
    if len(buckets)!=len(costs) or not buckets or any(c<0 for c in costs):raise ValueError('costs')
    updated=[replace(b,tokens=min(Fraction(b.cap),b.tokens+max(0,now-b.last_ms)*b.per_ms),last_ms=max(b.last_ms,now)) for b in buckets]
    if any(c>b.cap for b,c in zip(updated,costs)):return 'DENY',updated,None
    failed=[(b,c) for b,c in zip(updated,costs) if b.tokens<c]
    if failed:
        if any(b.per_ms<=0 for b,c in failed):return 'DENY',updated,None
        return 'WAIT',updated,max(ceil((c-b.tokens)/b.per_ms) for b,c in failed)
    return 'OK',[replace(b,tokens=b.tokens-c) for b,c in zip(updated,costs)],0

@dataclass(frozen=True)
class Permit:
    state:str='ISSUED'; mode_version:int=1; cancel_epoch:int=0; policy:int=1; expiry:int=100

def claim(p,*,mode='AUTO',version=1,epoch=0,policy=1,now=0,core=True,capacity=True,circuit='CLOSED',budget=True,acl=True,release=True,payload=True):
    if (p.state!='ISSUED' or mode=='LOCAL_ONLY' or p.mode_version!=version or p.cancel_epoch!=epoch or p.policy!=policy or now>=p.expiry or not all((core,capacity,budget,acl,release,payload)) or circuit!='CLOSED'):
        return False,p
    return True,replace(p,state='CLAIMED')

def retry(state,never_claimed_proof=False):
    if state=='CLAIMED' or state=='UNKNOWN':return 'RECONCILE'
    if never_claimed_proof:return 'REQUEUE_NO_SEND'
    return 'DENY'

def pack(required,optional,window,output,overhead):
    if min([window,output,overhead,*required,*optional])<0:raise ValueError('negative')
    used=sum(required)+output+overhead
    if used>window:return None
    chosen=[]
    for i,n in enumerate(optional):
        if used+n<=window:chosen.append(i);used+=n
    return chosen,used

def open_circuit(known,fail,min_samples=20,threshold_bps=5000):
    if not 0<=fail<=known:raise ValueError('samples')
    return known>=min_samples and fail*10000>=known*threshold_bps

def cache_allowed(*,public=True,exam=False,version=True,acl=True,expired=False,semantic_only=False):
    return public and not exam and version and acl and not expired and not semantic_only

def apply_event(cursor,seq):
    if seq<=cursor:return 'DUPLICATE',cursor
    if seq!=cursor+1:return 'GAP',cursor
    return 'APPLY',seq
