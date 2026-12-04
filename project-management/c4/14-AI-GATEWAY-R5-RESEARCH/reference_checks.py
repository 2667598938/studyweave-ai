"""Restricted synthetic research reference. No application integration, network or real model calls."""
import json, math
from fractions import Fraction
from pathlib import Path


def wilson(k,n,z=1.959963984540054):
    if type(k) is not int or type(n) is not int or not 0<=k<=n or n<=0: raise ValueError('invalid independent family counts')
    p=k/n; den=1+z*z/n; center=(p+z*z/(2*n))/den
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return max(0,center-half),min(1,center+half)


def exact_p(b,c):
    if type(b) is not int or type(c) is not int or min(b,c)<0: raise ValueError('invalid discordant counts')
    n=b+c
    if not n:return Fraction(1)
    return min(Fraction(1),Fraction(2*sum(math.comb(n,i) for i in range(min(b,c)+1)),2**n))


def holm(ps,alpha=Fraction(1,20)):
    if any(not isinstance(p,Fraction) or not 0<=p<=1 for p in ps.values()): raise ValueError('invalid p')
    out={k:False for k in ps}; m=len(ps)
    for i,(k,p) in enumerate(sorted(ps.items(),key=lambda kv:(kv[1],kv[0]))):
        if p>alpha/(m-i): break
        out[k]=True
    return out


def status(n,b,c,adjusted_reject,*,comparable=True,identity=True,critical=False,margin=Fraction(3,100),min_n=300):
    if critical:return 'RESTRICT_CRITICAL'
    if not identity:return 'REQUALIFICATION_REQUIRED'
    if not comparable:return 'INCOMPARABLE'
    if any(type(v) is not int for v in (n,b,c)) or min(n,b,c)<0 or b+c>n: raise ValueError('invalid pairs')
    if n<min_n:return 'INSUFFICIENT'
    if Fraction(b-c,n)>=margin:
        return 'REGRESSION_SIGNAL' if adjusted_reject else 'WATCH'
    return 'NO_SIGNAL' # not equivalence, not qualification


def score(candidate,weights):
    if set(weights)!={'quality','cost','latency'} or sum(weights.values())!=10000 or any(type(v) is not int or v<0 for v in weights.values()):raise ValueError('weights')
    return sum(weights[k]*candidate[k] for k in weights)


def rank(candidates,weights,qmin=9500,budget=100,mode='AUTO',selected=None,currency='CNY'):
    # Fixture projections only. In the actual system Core must verify each hard gate.
    score({'quality':0,'cost':0,'latency':0},weights)
    out=[]
    for a in candidates:
        if mode=='LOCAL_ONLY' and a.get('external') is not False:continue
        if mode=='SELECTED' and a.get('model')!=selected:continue
        if not all(a.get(k) is True for k in ('released','consent','eligible','healthy','capability','evidence_fresh','exam_allowed','price_known','version_ok')):continue
        if a.get('currency')!=currency:continue
        if any(type(a.get(k)) is not int or not 0<=a[k]<=10000 for k in ('quality','cost','latency')):continue
        if type(a.get('upper_cost')) is not int or not 0<=a['upper_cost']<=budget or a['quality']<qmin:continue
        out.append(a)
    return [a['id'] for a in sorted(out,key=lambda a:(-score(a,weights),a['model'],a['id']))]


def candidate(id,**changes):
    return dict(dict(id=id,model='M',external=True,released=True,consent=True,eligible=True,healthy=True,capability=True,evidence_fresh=True,exam_allowed=True,price_known=True,version_ok=True,currency='CNY',quality=9800,cost=6000,latency=6000,upper_cost=50),**changes)


W={'quality':5000,'cost':3000,'latency':2000}
A=candidate('A'); B=candidate('B',cost=9000,latency=8000,quality=9600)
checks=[]
def check(id,description,fn,expected):
    try:actual=fn()
    except ValueError:actual='INVALID'
    checks.append(dict(id=id,description=description,expected=expected,actual=actual,passed=actual==expected))

check('Q01','100/100 Wilson lower basis points rounded',lambda:round(wilson(100,100)[0]*10000),9630)
check('Q02','300/300 Wilson lower basis points rounded',lambda:round(wilson(300,300)[0]*10000),9874)
check('Q03','zero denominator invalid',lambda:wilson(0,0),'INVALID')
check('Q04','exact paired p 30 losses 3 gains < 0.001',lambda:exact_p(30,3)<Fraction(1,1000),True)
check('Q05','no discordant pairs',lambda:exact_p(0,0)==1,True)
check('Q06','Holm step-down stops after nonreject',lambda:holm({'a':Fraction(1,1000),'b':Fraction(3,100),'c':Fraction(4,100)}),{'a':True,'b':False,'c':False})
check('Q07','paired observed loss 9pp and adjusted rejection',lambda:status(300,30,3,True),'REGRESSION_SIGNAL')
check('Q08','large observed loss without significance',lambda:status(300,12,1,False),'WATCH')
check('Q09','insufficient n not passed',lambda:status(90,20,1,True),'INSUFFICIENT')
check('Q10','critical case restrict even at low n',lambda:status(1,1,0,False,critical=True),'RESTRICT_CRITICAL')
check('Q11','changed identity requires requalification',lambda:status(300,0,0,False,identity=False),'REQUALIFICATION_REQUIRED')
check('Q12','changed task/parameters incomparable',lambda:status(300,30,3,True,comparable=False),'INCOMPARABLE')
check('Q13','no signal is not equivalence',lambda:status(300,4,3,False),'NO_SIGNAL')
check('Q14','ranking within qualified candidates',lambda:rank([A,B],W),['B','A'])
check('Q15','cheap but poor quality excluded',lambda:rank([A,candidate('X',quality=9400,cost=10000)],W),['A'])
check('Q16','no consent excluded',lambda:rank([A,candidate('X',consent=False,cost=10000)],W),['A'])
check('Q17','unknown evidence excluded',lambda:rank([candidate('X',evidence_fresh=None)],W),[])
check('Q18','exam lock blocks all candidates',lambda:rank([candidate('X',exam_allowed=False)],W),[])
check('Q19','unknown price excluded',lambda:rank([candidate('X',price_known=None)],W),[])
check('Q20','over budget excluded despite low score price',lambda:rank([candidate('X',upper_cost=101,cost=10000)],W),[])
check('Q21','different currency not comparable',lambda:rank([candidate('X',currency='USD')],W),[])
check('Q22','local-only forbids external',lambda:rank([A,candidate('L',external=False)],W,mode='LOCAL_ONLY'),['L'])
check('Q23','selected model constrained',lambda:rank([A,candidate('X',model='N',cost=10000)],W,mode='SELECTED',selected='M'),['A'])
check('Q24','stable tie break',lambda:rank([candidate('B'),A],W),['A','B'])
check('Q25','invalid weights rejected',lambda:rank([A],dict(W,quality=6000)),'INVALID')
check('Q26','missing metric not zero',lambda:rank([candidate('X',latency=None)],W),[])
check('Q27','unknown upstream version excluded',lambda:rank([candidate('X',version_ok=None)],W),[])
check('Q28','unhealthy candidate excluded',lambda:rank([candidate('X',healthy=False)],W),[])
report={'scope':'Offline synthetic statistical and ranking reference only; no actual model, application, security or production qualification test','total':len(checks),'passed':sum(x['passed'] for x in checks),'checks':checks}
Path(__file__).with_name('reference-results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(f"{report['passed']}/{report['total']} offline checks passed")
if report['total']!=report['passed']:raise SystemExit(1)
