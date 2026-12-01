"""Sandbox reference; not a semantic model or production authorization service."""
import math,re,unicodedata
from collections import Counter,defaultdict
from index_reference_03c import Encoder

def tokens(text):
    # Preserve ASCII technical tokens and CJK contiguous bigrams, never bridge spaces.
    norm=unicodedata.normalize('NFC',text).lower()
    out=[]
    for s in re.findall(r'[a-z0-9_]+(?:\+\+|#)?|[\u3400-\u9fff]+|[=±∩∪≤≥√∫∑<>-]',norm):
        if re.fullmatch(r'[\u3400-\u9fff]+',s):out.extend(s);out.extend('b:'+a+b for a,b in zip(s,s[1:]))
        else:out.append(s)
    return out

def validate_query(q,k):
    if not isinstance(q,str) or not q.strip() or len(q)>1000 or not tokens(q):raise ValueError('BAD_QUERY')
    if type(k) is not int or not 1<=k<=100:raise ValueError('BAD_K')

def eligible(d,auth,principal,scopes,subject,generation):
    if auth is None:raise PermissionError('AUTHORITY_UNAVAILABLE')
    return (d['sandbox'] is True and d['eligible'] is True and d['generation']==generation and d['scope'] in scopes and (d['owner'] is None or d['owner']==principal) and (subject is None or d['subject']==subject) and auth.get(d['scope'])==(d['revision'],d['epoch'],'READY'))

def allowed(docs,auth,principal,scopes,subject,generation):
    if auth is None:raise PermissionError('AUTHORITY_UNAVAILABLE')
    ids=[d['id'] for d in docs]
    if len(ids)!=len(set(ids)):raise ValueError('DUPLICATE_ID')
    return [d for d in docs if eligible(d,auth,principal,scopes,subject,generation)]

def text(d):return d['title']+'\n'+d['text']
def rank(scores,k):
    if any(not math.isfinite(v) for v in scores.values()):raise ValueError('NONFINITE_SCORE')
    return sorted(((i,v) for i,v in scores.items() if v>0),key=lambda x:(-x[1],x[0]))[:k]

def bm25(q,docs,k=10,k1=1.2,b=.75):
    validate_query(q,k)
    if not (math.isfinite(k1) and k1>0 and 0<=b<=1):raise ValueError('BAD_BM25_PARAMS')
    if not docs:return []
    cs={d['id']:Counter(tokens(text(d))) for d in docs}; lens={i:sum(c.values()) for i,c in cs.items()}; avg=sum(lens.values())/len(cs)
    if not avg:return []
    df=Counter(t for c in cs.values() for t in c); scores={}
    for i,c in cs.items():
        scores[i]=sum(math.log1p((len(cs)-df[t]+.5)/(df[t]+.5))*c[t]*(k1+1)/(c[t]+k1*(1-b+b*lens[i]/avg)) for t in sorted(set(tokens(q))) if c[t])
    return rank(scores,k)

def lexhash(q,docs,k=10):
    validate_query(q,k); enc=Encoder()
    try:qv=enc.encode(q)
    except ValueError:return []
    scores={}
    for d in docs:
        try:v=enc.encode(text(d))
        except ValueError:continue
        scores[d['id']]=sum(a*b for a,b in zip(v,qv))
    return rank(scores,k)

def rrf(lists,k=10,c=60):
    if type(c) is not int or c<1 or type(k) is not int or not 1<=k<=100:raise ValueError('BAD_RRF_PARAMS')
    scores=defaultdict(float)
    for route in lists:
        seen=set()
        for n,(i,v) in enumerate(route,1):
            if i in seen or not math.isfinite(v):raise ValueError('BAD_ROUTE')
            seen.add(i);scores[i]+=1/(c+n)
    return rank(scores,k)

def rerank(q,hits,docs,k=5):
    # Heuristic baseline, NOT a cross-encoder. RRF score only for tie breaking.
    validate_query(q,k); m={d['id']:d for d in docs}; qt=set(tokens(q)); qbig={t for t in qt if t.startswith('b:')}; scores=[]
    for i,r in hits:
        if i not in m:raise PermissionError('UNAUTHORIZED_CANDIDATE')
        dt=set(tokens(text(m[i]))); common=qt&dt
        cov=len(common)/len(qt); phrase=len(qbig&dt)/len(qbig) if qbig else cov
        if not common:continue
        scores.append((i,.65*cov+.35*phrase,r))
    return [(i,v) for i,v,_ in sorted(scores,key=lambda x:(-x[1],-x[2],x[0]))[:k]]

def search(q,docs,*,auth,principal,scopes,subject,generation,method='hybrid',k=5,depth=10,threshold=.35,final_auth=None,final_generation=None):
    validate_query(q,k);validate_query(q,depth)
    if depth<k or not math.isfinite(threshold) or not 0<=threshold<=1:raise ValueError('BAD_POLICY')
    pool=allowed(docs,auth,principal,scopes,subject,generation)
    b=bm25(q,pool,depth); h=lexhash(q,pool,depth)
    if method=='bm25':hits=b[:k]
    elif method=='lexhash':hits=h[:k]
    elif method=='rrf':hits=rrf([b,h],k)
    elif method=='hybrid':hits=rerank(q,rrf([b,h],depth),pool,k)
    else:raise ValueError('UNKNOWN_METHOD')
    # Explicit recheck; None means authority unavailable (not fallback to prior snapshot).
    if final_generation!=generation:raise PermissionError('GENERATION_CHANGED')
    final=allowed(pool,final_auth,principal,scopes,subject,generation); final_ids={d['id'] for d in final}; hits=[(i,s) for i,s in hits if i in final_ids]
    gate='INSUFFICIENT'
    if method=='hybrid' and hits and hits[0][1]>=threshold:gate='CANDIDATE_ONLY'
    # Even CANDIDATE_ONLY never authorizes an answer or external transmission.
    return {'hits':hits,'gate':gate,'formal_publication':'BLOCKED'}

def metrics(hits,qrels,k):
    if type(k) is not int or k<1 or len(hits)!=len(set(hits)):raise ValueError('BAD_METRICS_INPUT')
    relevant={i for i,g in qrels.items() if g>=2}
    if not relevant:return None
    top=hits[:k]; dcg=sum((2**qrels.get(i,0)-1)/math.log2(j+2) for j,i in enumerate(top));ideal=sum((2**g-1)/math.log2(j+2) for j,g in enumerate(sorted(qrels.values(),reverse=True)[:k]))
    return {'recall':len(set(top)&relevant)/len(relevant),'mrr':next((1/(j+1) for j,i in enumerate(top) if i in relevant),0),'ndcg':dcg/ideal,'hit':int(bool(set(top)&relevant))}
