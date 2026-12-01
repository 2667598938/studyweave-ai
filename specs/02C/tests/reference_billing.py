"""Pure reference model, NOT production ledger or concurrency proof."""
from dataclasses import dataclass
from fractions import Fraction
from decimal import Decimal
from math import ceil

MAX_Q=10**12
MAX_YC=10**15-1
DIMS={'INPUT_UNCACHED','INPUT_CACHE_READ','INPUT_CACHE_WRITE','OUTPUT_VISIBLE','OUTPUT_REASONING','IMAGE','AUDIO_SECOND','SEARCH','REQUEST'}
def integer(x,cap=MAX_Q):
    if type(x) is not int or not 0<=x<=cap: raise ValueError('invalid integer')
    return x

def validate(q,r):
    if not r or set(q)!=set(r) or not set(q)<=DIMS: raise ValueError('unknown or missing dimension')
    for v in q.values():integer(v)

def yc(q,r):
    validate(q,r)
    return integer(ceil(Fraction(sum(q[k]*integer(r[k]) for k in r),10**6)),MAX_YC)

def minor(q,r):
    validate(q,r)
    total=Fraction(0)
    for k,(rate,block) in r.items():
        if not isinstance(rate,str): raise ValueError('decimal string required')
        d=Decimal(rate)
        if not d.is_finite() or d<0 or d.as_tuple().exponent < -8 or d>=10**16:raise ValueError('invalid rate')
        if integer(block)==0:raise ValueError('zero block')
        total+=q[k]*Fraction(d)/block
    n=ceil(total*10**8)
    if n>=10**24:raise ValueError('cost overflow')
    return Decimal(n).scaleb(-8)

def normalize_inclusive(*,input_total,cache_read,cache_write,output_total,reasoning):
    # ONLY fixture whose approved vendor mapping says both caches are disjoint subsets of input,
    # reasoning is a separately billable disjoint subset of output.
    for x in [input_total,cache_read,cache_write,output_total,reasoning]:integer(x)
    if cache_read+cache_write>input_total or reasoning>output_total:raise ValueError('overlap contradiction')
    return dict(INPUT_UNCACHED=input_total-cache_read-cache_write,INPUT_CACHE_READ=cache_read,INPUT_CACHE_WRITE=cache_write,OUTPUT_VISIBLE=output_total-reasoning,OUTPUT_REASONING=reasoning)
@dataclass
class Grant:
    id:str; expires:int|None; issued:int; available:int; reserved:int=0; consumed:int=0; expired:int=0; revoked:int=0
    def valid(self):
        return min(self.available,self.reserved,self.consumed,self.expired,self.revoked)>=0 and self.issued==self.available+self.reserved+self.consumed+self.expired+self.revoked

def allocate(gs,amount,now):
    integer(amount,MAX_YC)
    if len({g.id for g in gs})!=len(gs) or any(not g.valid() for g in gs):raise ValueError('invalid grants')
    gsort=sorted([g for g in gs if g.expires is None or g.expires>now],key=lambda g:(g.expires is None,g.expires or 0,g.id))
    if sum(g.available for g in gsort)<amount:raise ValueError('insufficient')
    out=[]
    for g in gsort:
        n=min(g.available,amount)
        if n:out.append((g,n));g.available-=n;g.reserved+=n;amount-=n
    return out

def expire(gs,now):
    for g in gs:
        if g.expires is not None and g.expires<=now:g.expired+=g.available;g.available=0

def settle(alloc,actual,now,*,state,verified=False,no_send=False):
    cap=sum(n for g,n in alloc)
    if state=='UNKNOWN':return None
    if state=='RELEASED':
        if not no_send:raise ValueError('no proof')
        actual=0
    elif state=='SETTLED':
        if not verified:raise ValueError('unverified')
    else:raise ValueError('invalid state')
    integer(actual,MAX_YC)
    if any(g.reserved<n for g,n in alloc):raise ValueError('not held')
    charged=min(cap,actual); remaining=charged; available=expired=0
    for g,n in alloc:
        u=min(remaining,n);r=n-u;remaining-=u;g.reserved-=n;g.consumed+=u
        if g.expires is not None and g.expires<=now:g.expired+=r;expired+=r
        else:g.available+=r;available+=r
    return dict(charged=charged,waived=actual-charged,released_available=available,released_expired=expired)

def cost_finish(cap,reserved,settled,overage,hold,actual):
    if not (0<=hold<=reserved and reserved+settled<=cap and min(settled,overage,actual)>=0):raise ValueError('invalid budget')
    return dict(reserved=reserved-hold,settled=settled+min(hold,actual),overage=overage+max(0,actual-hold),frozen=overage+max(0,actual-hold)>0)

def economics(lines,net,non_model,platform,target,proposed):
    # lines: (CNY minor per unit as Fraction, microYC per unit as int). no free positive-cost lines allowed in this simple reference.
    rates=[]
    for cost,micro in lines:
        integer(micro)
        if cost<0:raise ValueError('negative cost')
        if not micro and cost:return {'state':'UNBOUNDED'}
        if micro:rates.append(cost*10**6/micro)
    if not rates:return {'state':'MISSING_EVIDENCE'}
    worst=max(rates)
    if not worst:return {'state':'MISSING_EVIDENCE'}
    budget=net-non_model-platform-target
    limit=max(0,int(budget//worst))
    return dict(state='CALCULABLE',max_yc=limit,cost=proposed*worst,contribution=net-non_model-platform-proposed*worst)
