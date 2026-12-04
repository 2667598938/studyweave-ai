"""Offline synthetic research oracle, not production code or provider certification."""
import json
from fractions import Fraction
from pathlib import Path

class Unknown(Exception): pass

def integer(obj,k):
    v=obj.get(k)
    if type(v) is not int or not 0<=v<=2**63-1: raise Unknown(k)
    return v

def eq(a,b):
    if a!=b: raise Unknown('inconsistent totals')

def split(a,b):
    if b>a: raise Unknown('invalid subset')
    return a-b

def normal(dialect,u,final=True):
    if not final or not isinstance(u,dict): raise Unknown('final usage missing')
    if dialect in ('chat_text','responses_text'):
        p,o,detail,odetail=('prompt_tokens','completion_tokens','prompt_tokens_details','completion_tokens_details') if dialect=='chat_text' else ('input_tokens','output_tokens','input_tokens_details','output_tokens_details')
        i=integer(u,p); out=integer(u,o); eq(i+out,integer(u,'total_tokens'))
        c=integer(u.get(detail) or {},'cached_tokens'); r=integer(u.get(odetail) or {},'reasoning_tokens'); split(out,r)
        # Profile deliberately excludes cache writes, audio, images, prediction and separately priced modalities.
        for obj, allowed in [(u.get(detail) or {},{'cached_tokens'}),(u.get(odetail) or {},{'reasoning_tokens'})]:
            if set(obj)-allowed: raise Unknown('unapproved detail')
        return {'input':split(i,c),'read':c,'output':out}
    if dialect=='deepseek_text':
        i=integer(u,'prompt_tokens'); h=integer(u,'prompt_cache_hit_tokens'); m=integer(u,'prompt_cache_miss_tokens'); o=integer(u,'completion_tokens'); eq(i,h+m);eq(i+o,integer(u,'total_tokens'))
        if 'completion_tokens_details' in u: split(o,integer(u['completion_tokens_details'],'reasoning_tokens'))
        return {'input':m,'read':h,'output':o}
    if dialect=='anthropic_text':
        i=integer(u,'input_tokens'); r=integer(u,'cache_read_input_tokens'); w=integer(u,'cache_creation_input_tokens'); o=integer(u,'output_tokens'); ttl=u.get('cache_creation') or {}; a=integer(ttl,'ephemeral_5m_input_tokens');b=integer(ttl,'ephemeral_1h_input_tokens');eq(w,a+b)
        return {'input':i,'read':r,'write_5m':a,'write_1h':b,'output':o}
    if dialect=='gemini_text':
        i=integer(u,'promptTokenCount'); c=integer(u,'cachedContentTokenCount');o=integer(u,'candidatesTokenCount');t=integer(u,'thoughtsTokenCount');tool=integer(u,'toolUsePromptTokenCount');eq(i+o+t+tool,integer(u,'totalTokenCount'))
        if tool: raise Unknown('tool price not in restricted fixture profile')
        return {'input':split(i,c),'read':c,'output':o,'thought':t}
    raise Unknown('unapproved mapping')

def ceil(x): return -(-x.numerator//x.denominator)
def calc(lines,rates,unit=10**6):
    if set(lines)-set(rates): raise Unknown('missing tariff')
    return ceil(sum((Fraction(v*rates[k],unit) for k,v in lines.items()),Fraction(0)))

def cumulative(events):
    if not events: raise Unknown('missing events')
    last=-1
    for v in events:
        if type(v) is not int or v<last or v<0: raise Unknown('bad cumulative counter')
        last=v
    return last

chat={'prompt_tokens':100,'completion_tokens':50,'total_tokens':150,'prompt_tokens_details':{'cached_tokens':20},'completion_tokens_details':{'reasoning_tokens':15}}
resp={'input_tokens':100,'output_tokens':50,'total_tokens':150,'input_tokens_details':{'cached_tokens':20},'output_tokens_details':{'reasoning_tokens':15}}
deep={'prompt_tokens':100,'prompt_cache_hit_tokens':20,'prompt_cache_miss_tokens':80,'completion_tokens':50,'total_tokens':150,'completion_tokens_details':{'reasoning_tokens':15}}
ant={'input_tokens':70,'cache_read_input_tokens':20,'cache_creation_input_tokens':10,'cache_creation':{'ephemeral_5m_input_tokens':4,'ephemeral_1h_input_tokens':6},'output_tokens':50}
gem={'promptTokenCount':100,'cachedContentTokenCount':20,'candidatesTokenCount':35,'thoughtsTokenCount':15,'toolUsePromptTokenCount':0,'totalTokenCount':150}
results=[]
def test(id,description,fn,want):
    try: actual=fn()
    except Unknown as e: actual='UNKNOWN'
    results.append({'id':id,'description':description,'expected':want,'actual':actual,'pass':actual==want})
base={'input':80,'read':20,'output':50}
test('F01','Chat inclusive output',lambda:normal('chat_text',chat),base)
test('F02','Responses inclusive output',lambda:normal('responses_text',resp),base)
test('F03','DeepSeek disjoint cache',lambda:normal('deepseek_text',deep),base)
test('F04','Anthropic disjoint input/cache TTL',lambda:normal('anthropic_text',ant),{'input':70,'read':20,'write_5m':4,'write_1h':6,'output':50})
test('F05','Gemini distinct thought count',lambda:normal('gemini_text',gem),{'input':80,'read':20,'output':35,'thought':15})
test('F06','missing final',lambda:normal('chat_text',chat,False),'UNKNOWN')
test('F07','negative count',lambda:normal('chat_text',dict(chat,prompt_tokens=-1)),'UNKNOWN')
test('F08','cached exceeds input',lambda:normal('chat_text',dict(chat,prompt_tokens_details={'cached_tokens':101})),'UNKNOWN')
test('F09','reasoning exceeds output',lambda:normal('chat_text',dict(chat,completion_tokens_details={'reasoning_tokens':51})),'UNKNOWN')
test('F10','inconsistent total',lambda:normal('chat_text',dict(chat,total_tokens=151)),'UNKNOWN')
test('F11','missing cached count',lambda:normal('chat_text',dict(chat,prompt_tokens_details={})),'UNKNOWN')
test('F12','noninteger count',lambda:normal('chat_text',dict(chat,prompt_tokens=100.0)),'UNKNOWN')
test('F13','unapproved cache write semantics',lambda:normal('chat_text',dict(chat,prompt_tokens_details={'cached_tokens':20,'cache_write_tokens':5})),'UNKNOWN')
test('F14','DeepSeek mismatched cache',lambda:normal('deepseek_text',dict(deep,prompt_cache_miss_tokens=79)),'UNKNOWN')
test('F15','Anthropic inconsistent TTL',lambda:normal('anthropic_text',dict(ant,cache_creation_input_tokens=11)),'UNKNOWN')
test('F16','Gemini unregistered tool charges',lambda:normal('gemini_text',dict(gem,toolUsePromptTokenCount=5,totalTokenCount=155)),'UNKNOWN')
test('F17','unverified aggregator mapping',lambda:normal('678api_unverified',chat),'UNKNOWN')
test('F18','cumulative output not sum',lambda:cumulative([2,5,9,9]),9)
test('F19','cumulative count regression',lambda:cumulative([2,5,4]),'UNKNOWN')
test('F20','round once per unit 0.4+0.4',lambda:calc({'a':1,'b':1},{'a':400000,'b':400000}),1)
test('F21','missing tariff',lambda:calc({'a':1,'b':1},{'a':1000000}),'UNKNOWN')
test('F22','large exact integer',lambda:calc({'a':2**63-1},{'a':1000000}),2**63-1)
report={'scope':'synthetic restricted-profile oracle, no network, no real service or application tests','passed':sum(x['pass'] for x in results),'total':len(results),'results':results}
Path(__file__).with_name('reference-results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(f"{report['passed']}/{report['total']} offline reference checks passed")
if report['passed']!=report['total']: raise SystemExit(1)
