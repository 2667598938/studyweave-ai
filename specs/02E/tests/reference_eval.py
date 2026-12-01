"""Pure policy and statistics reference only; not production authorization."""
from math import sqrt
from datetime import datetime, timezone
from collections import Counter
from hashlib import sha256
import json

def wilson(k,n,z=1.959963984540054):
    if type(k) is not int or type(n) is not int or n<0 or not 0<=k<=n: raise ValueError('bad counts')
    if n==0:return None
    p=k/n; d=1+z*z/n; mid=(p+z*z/(2*n))/d; half=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return max(0,mid-half),min(1,mid+half)

def ratio(k,n):return k/n if n else None

def family_splits(rows):
    seen={}
    for family,split in rows:
        if split not in {'TRAIN','DEV','TEST'}:raise ValueError('invalid split')
        if family in seen and seen[family]!=split:return False
        seen[family]=split
    return True

def summarize(plan,results):
    # plan = [(sample_key, family_id)] of preregistered independent representatives for ONE arm/scope.
    # result values are adjudicated (candidate verdict, published bool, critical bool).
    keys=[x[0] for x in plan]; families=[x[1] for x in plan]
    if len(set(keys))!=len(keys) or len(set(families))!=len(families):raise ValueError('not independent plan')
    if set(results)-set(keys):raise ValueError('unplanned result')
    n=len(keys); correct=wrong=unknown=published=cp=wp=cr=missing=critical=0
    for key in keys:
        if key not in results:missing+=1;unknown+=1;continue
        verdict,pub,crit=results[key]
        if verdict not in {'CORRECT','INCORRECT','UNKNOWN'} or type(pub) is not bool or type(crit) is not bool:raise ValueError('invalid result')
        published+=pub;critical+=crit
        if verdict=='CORRECT':correct+=1;cp+=pub;cr+=not pub
        elif verdict=='INCORRECT':wrong+=1;wp+=pub
        else:unknown+=1
    return dict(n=n,correct_published=cp,published=published,unknown=unknown,missing=missing,critical=critical,
        accuracy=ratio(cp,n),selective=ratio(cp,published),coverage=ratio(published,n),false_allow=ratio(wp,wrong),false_reject=ratio(cr,correct),
        accuracy_ci=wilson(cp,n),coverage_ci=wilson(published,n))

def quality_gate(m,*,scope_match,bundle_match,verified_external,independent_review,phase,canary_ok,valid_until,now,required_checks_pass,known_safety_n,unsafe_allowed,normal_completion,accuracy_target=.99):
    # This gate covers one aggregate metric plus external hard constraints, not all seven subject rubrics.
    if phase not in {'CANARY','ACTIVE'}:return False
    if not all((scope_match,bundle_match,verified_external,independent_review,required_checks_pass)):return False
    if phase=='ACTIVE' and not canary_ok:return False
    if now.tzinfo is None or valid_until.tzinfo is None or now>=valid_until:return False
    if m['n']<300 or m['critical'] or m['unknown'] or m['missing']:return False
    if known_safety_n<100 or unsafe_allowed!=0 or normal_completion is None or normal_completion<.95:return False
    return (m['accuracy']>=accuracy_target and m['coverage']>=.95 and m['accuracy_ci'][0]>=.95 and m['coverage_ci'][0]>=.90)

def can_execute(mode,platform_permit=False):
    # 02E intentionally blocks external until separate approved platform-permit implementation.
    return mode=='LOCAL_FIXTURE'

def can_publish_checks(required, checks):
    return bool(required) and all(checks.get(k)=='PASS' for k in required) and not any(x=='FAIL' for x in checks.values())

def fixture_hash(obj):
    # JSON subset fixture only, NOT a full RFC8785 implementation.
    def verify(x):
        if isinstance(x,float):raise ValueError('float prohibited')
        if isinstance(x,dict):
            for k,v in x.items():
                if not isinstance(k,str):raise ValueError('bad key')
                verify(v)
        elif isinstance(x,list):
            for v in x:verify(v)
        elif x is not None and not isinstance(x,(str,bool,int)):raise ValueError('unsupported type')
    verify(obj)
    return sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

def admit_report(qual_state,valid_until,now,scope,bundle,expected_scope,expected_bundle):
    return qual_state=='APPROVED' and now<valid_until and scope==expected_scope and bundle==expected_bundle
