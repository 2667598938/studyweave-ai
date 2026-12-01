"""Deterministic sandbox: code-point budget, lexical hash features, exact cosine.
Not a tokenizer, neural embedding, ANN implementation, or production ACL.
Only trusted synthetic inputs and copied 03B test IR; no network or execution.
"""
from dataclasses import dataclass, asdict
import hashlib, json, re, math, unicodedata
from collections import Counter

def digest(obj):
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',',':'), allow_nan=False).encode()).hexdigest()

def table_text(p):
    rows,cols=p['rows'],p['cols']
    if not (type(rows) is int and type(cols) is int and 0<rows<=1000 and 0<cols<=1000 and rows*cols<=100000): raise ValueError('BAD_GRID')
    seen=set(); lines=[]
    for c in sorted(p['cells'],key=lambda c:(c['row'],c['col'])):
        r,k,rs,cs=(c[x] for x in ('row','col','rowspan','colspan'))
        if any(type(x) is not int for x in (r,k,rs,cs)) or min(r,k)<0 or min(rs,cs)<1 or r+rs>rows or k+cs>cols: raise ValueError('BAD_CELL')
        for i in range(r,r+rs):
            for j in range(k,k+cs):
                if (i,j) in seen: raise ValueError('OVERLAP')
                seen.add((i,j))
        lines.append(json.dumps([r,k,rs,cs,c['text']],ensure_ascii=False,separators=(',',':')))
    if len(seen)!=rows*cols: raise ValueError('GAP')
    return f'GRID {rows}x{cols}\n'+'\n'.join(lines)

# Fail closed on unsupported boundaries; production segmentation has typed dependency groups.
def split_prose(t,cap):
    start=0; result=[]
    while start<len(t):
        if len(t)-start<=cap: end=len(t)
        else:
            cuts=[m.end()+start for m in re.finditer(r'[。！？；!?;\n]|\.\s',t[start:start+cap])]
            if not cuts: raise ValueError('NO_SAFE_BOUNDARY')
            end=cuts[-1]
        result.append((start,end,t[start:end]));start=end
    return result

@dataclass(frozen=True)
class Chunk:
    id:str; scope:str; owner:str|None; revision:str; epoch:int; kind:str; text:str; context:str; spans:tuple; sandbox:bool; profile:str
    @property
    def index_text(self):return self.context+'\n'+self.text if self.context else self.text

def chunk_doc(doc,*,scope,owner,revision,epoch,cap=400,sandbox=True,profile='cp-v1'):
    if type(cap) is not int or cap<16 or type(epoch) is not int or epoch<1 or not scope or not revision: raise ValueError('BAD_CONTEXT')
    if not sandbox and (doc['state']!='READY' or doc.get('warnings')): raise ValueError('NOT_READY')
    chunks=[]; issues=[]; heading=''; heading_span=None
    blocks=doc['blocks']; ords=[b['ordinal'] for b in blocks]
    if ords!=list(range(len(blocks))):raise ValueError('BAD_ORDINALS')
    for b in blocks:
        if digest({k:v for k,v in b.items() if k!='hash'})!=b['hash']:raise ValueError('BLOCK_HASH')
        if b['review'] in ('REJECTED','NEEDS_REVIEW') or (not sandbox and b['review']!='ACCEPTED'):
            issues.append({'ordinal':b['ordinal'],'reason':'BLOCK_NOT_ACCEPTED'})
            if b['kind']=='heading': heading=''; heading_span=None
            continue
        if b['review'] not in ('UNREVIEWED','ACCEPTED'):raise ValueError('UNKNOWN_REVIEW')
        p=b['payload'];kind=b['kind'];t=p.get('text','')
        def span(a=None,z=None):return {'ordinal':b['ordinal'],'block_hash':b['hash'],'begin_cp':a,'end_cp':z,'block_cp_length':len(p.get('text','')) if a is not None else None,'locator':b['locator']}
        if kind=='heading':
            heading=t;heading_span=span(0,len(t)); continue
        try:
            if kind=='table':t=table_text(p);pieces=[(None,None,t)]
            elif kind in ('code','formula'):pieces=[(0,len(t),t)]
            elif kind=='text':
                # Conservative protected-text heuristic: not a general formula/condition detector.
                protected=bool(re.search(r'[$\\=<>≤≥∑∫√]|条件|定理|当且仅当|if and only if|provided that',t,re.I))
                pieces=[(0,len(t),t)] if protected else split_prose(t,cap-len(heading)-(1 if heading else 0)) if cap>len(heading)+(1 if heading else 0) else (_ for _ in ()).throw(ValueError('CONTEXT_OVER_BUDGET'))
            else:raise ValueError('UNSUPPORTED_KIND')
            if not pieces or any(not s.strip() or len(s)+(len(heading)+1 if heading else 0)>cap for _,_,s in pieces):raise ValueError('ATOMIC_OR_CONTEXT_OVER_BUDGET')
            for a,z,s in pieces:
                spans=tuple(([heading_span] if heading_span else [])+[span(a,z)])
                key={'scope':scope,'owner':owner,'revision':revision,'epoch':epoch,'profile':profile,'spans':spans,'text':s,'context':heading,'sandbox':sandbox,'kind':kind}
                chunks.append(Chunk(digest(key),**key))
        except ValueError as e:issues.append({'ordinal':b['ordinal'],'reason':str(e)})
    # A heading with no child is not silently called indexed knowledge. Document manifest accounts for every block.
    covered={s['ordinal'] for c in chunks for s in c.spans}
    reported={i['ordinal'] for i in issues}
    issues.extend({'ordinal':b['ordinal'],'reason':'NO_INDEXABLE_CHILD'} for b in blocks if b['ordinal'] not in covered|reported)
    return chunks,issues

@dataclass(frozen=True)
class Encoder:
    dim:int=256; revision:str='lexhash-v1'; metric:str='cosine'; normalize:bool=True
    def __post_init__(self):
        if type(self.dim) is not int or not 8<=self.dim<=4096 or self.metric!='cosine' or self.normalize is not True:raise ValueError('BAD_ENCODER')
    @property
    def fingerprint(self):return digest(asdict(self))
    def encode(self,t):
        # CJK char/bigram + ASCII words; no trained semantics. Positive hashing collisions possible.
        t=unicodedata.normalize('NFKC',t).lower()
        toks=re.findall(r'[a-z0-9_]+|[\u3400-\u9fff]',t)
        features=toks+['b:'+a+b for a,b in zip(toks,toks[1:]) if len(a)==len(b)==1]
        v=[0.0]*self.dim
        for k,n in Counter(features).items():v[int(hashlib.sha256(k.encode()).hexdigest(),16)%self.dim]+=n
        norm=math.sqrt(sum(x*x for x in v))
        if not norm:raise ValueError('EMPTY_VECTOR')
        return tuple(x/norm for x in v)

def validate_vector(v,encoder):
    if len(v)!=encoder.dim or any(type(x) not in (int,float) or not math.isfinite(x) for x in v):raise ValueError('VECTOR_INVALID')
    if not math.isclose(sum(x*x for x in v),1.,rel_tol=1e-6,abs_tol=1e-6):raise ValueError('VECTOR_NORM')

class ExactIndex:
    def __init__(self,encoder,generation,partition, sandbox=True):
        if not sandbox:raise ValueError('REFERENCE_SANDBOX_ONLY')
        self.encoder=encoder;self.generation=generation;self.partition=partition;self.sandbox=sandbox;self.points={}
    def add(self,c,v,fp):
        if fp!=self.encoder.fingerprint or c.sandbox!=self.sandbox or c.owner!=self.partition:raise ValueError('INDEX_MISMATCH')
        validate_vector(v,self.encoder)
        old=self.points.get(c.id)
        if old and old!=(c,tuple(v)):raise ValueError('POINT_CONFLICT')
        self.points[c.id]=(c,tuple(v))
    def query(self,q,*,principal,allowed_scopes,authority,active_generation,k=5):
        if type(k) is not int or not 1<=k<=100:raise ValueError('BAD_K')
        if self.partition is not None and principal!=self.partition:raise PermissionError('PARTITION')
        if active_generation!=self.generation:raise PermissionError('GENERATION')
        if authority is None:raise PermissionError('AUTHORITY_UNAVAILABLE')
        qv=self.encoder.encode(q);validate_vector(qv,self.encoder)
        scored=[]
        for c,v in self.points.values():
            if c.scope not in allowed_scopes or authority.get(c.scope)!=(c.revision,c.epoch,'READY'):continue
            score=sum(a*b for a,b in zip(qv,v));scored.append((c,score))
        return sorted(scored,key=lambda x:(-x[1],x[0].id))[:k]

def revalidate(hits,authority,allowed_scopes,principal,active_generation,expected_generation):
    if authority is None or active_generation!=expected_generation:raise PermissionError('STALE_OR_UNAVAILABLE')
    return [(c,s) for c,s in hits if c.scope in allowed_scopes and (c.owner is None or c.owner==principal) and authority.get(c.scope)==(c.revision,c.epoch,'READY')]

def combine_group(parts, expected_ordinals, cap=400):
    """Explicit reviewer-selected atomic group, contiguous ordered body blocks.
    Does not discover dependencies or prove the group is complete.
    """
    if not parts or type(cap) is not int or cap<16:raise ValueError('BAD_GROUP')
    first=parts[0]; key=('scope','owner','revision','epoch','sandbox','profile','context')
    if any(any(getattr(c,k)!=getattr(first,k) for k in key) for c in parts):raise ValueError('GROUP_CONTEXT')
    ordinals=[c.spans[-1]['ordinal'] for c in parts]
    if ordinals!=list(expected_ordinals) or ordinals!=list(range(ordinals[0],ordinals[0]+len(ordinals))):raise ValueError('GROUP_ORDER')
    if any(c.spans[-1]['begin_cp'] not in (None,0) or c.spans[-1]['end_cp']!=c.spans[-1]['block_cp_length'] for c in parts):raise ValueError('PARTIAL_GROUP')
    text='\n'.join(c.text for c in parts)
    spans=tuple(list(first.spans[:-1])+[c.spans[-1] for c in parts]); args={k:getattr(first,k) for k in key}
    if len(text)+(len(first.context)+1 if first.context else 0)>cap:raise ValueError('GROUP_OVER_BUDGET')
    args.update(kind='group',text=text,spans=spans)
    return Chunk(digest(args),**args)
