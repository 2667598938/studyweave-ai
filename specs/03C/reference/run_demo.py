from pathlib import Path
from dataclasses import asdict
from index_reference import *
ROOT=Path(__file__).resolve().parents[1]
def make_doc(items, state='NEEDS_REVIEW'):
    blocks=[]
    for i,(kind,payload) in enumerate(items):
        b={'ordinal':i,'kind':kind,'locator':{'type':'synthetic','line':i},'payload':payload,'review':'UNREVIEWED' if state!='READY' else 'ACCEPTED'}
        b['hash']=digest(b);blocks.append(b)
    return {'state':state,'warnings':[],'blocks':blocks}

def synthetic():
    return {
        'math':make_doc([('heading',{'text':'平方根与实数域'}),('text',{'text':'条件：x属于实数。'}),('formula',{'text':r'\sqrt{x^2}=|x|'}),('text',{'text':'若 x < 0，结果为 -x；若 x ≥ 0，结果为 x。'})]),
        'control':make_doc([('heading',{'text':'连续线性时不变系统'}),('text',{'text':'条件：零初始状态。'}),('formula',{'text':'G(s)=Y(s)/U(s)'}),('text',{'text':'传递函数以零初始条件定义。'})]),
        'english':make_doc([('heading',{'text':'Reading evidence'}),('text',{'text':'A learner predicts the outcome. Then the learner tests the prediction independently.'})]),
        'politics':make_doc([('heading',{'text':'历史材料版本示意'}),('text',{'text':'本条仅用于年度字段测试，不作为政治教学事实。'})])}

def run():
    data=json.loads((ROOT/'fixtures/03B_parsed_results.json').read_text()); syn=synthetic()
    (ROOT/'fixtures/synthetic_ir.json').write_text(json.dumps(syn,ensure_ascii=False,indent=2))
    encoder=Encoder(); idx=ExactIndex(encoder,'demo-g1',None); authority={}; manifests=[]; allchunks=[]
    for key,doc in {**data,**syn}.items():
        cs,issues=chunk_doc(doc,scope=key,owner=None,revision='fixture-v1',epoch=1)
        if key in ('math','control') and not issues:
            group=combine_group(cs,[1,2,3]);cs=[group]
        authority[key]=('fixture-v1',1,'READY') # sandbox eligibility only, not source approval
        for c in cs:
            try: idx.add(c,encoder.encode(c.index_text),encoder.fingerprint);allchunks.append(asdict(c))
            except ValueError as e: issues.append({'ordinal':c.spans[-1]['ordinal'],'reason':str(e)})
        manifests.append({'scope':key,'input_blocks':len(doc['blocks']),'indexable_chunks':sum(c['scope']==key for c in allchunks),'issues':issues,'formal_publication':'BLOCKED','sandbox_only':True})
    qs=['中序遍历','平方根 实数','传递函数','Reading prediction']; results=[]
    for q in qs:
        hits=idx.query(q,principal='demo',allowed_scopes=set(authority),authority=authority,active_generation='demo-g1',k=3)
        results.append({'query':q,'hits':[{'id':c.id,'scope':c.scope,'score':round(s,6),'text':c.index_text} for c,s in hits]})
    out={'method':'lexical hash exact cosine, no neural model','encoder':asdict(encoder),'manifests':manifests,'chunks':allchunks,'queries':results,'formal_index_count':0}
    (ROOT/'fixtures/index_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
    print(f'{len(manifests)} input documents, {len(allchunks)} sandbox chunks, {sum(len(m["issues"]) for m in manifests)} issues, {len(results)} query demos, formal index 0')
if __name__=='__main__':run()
