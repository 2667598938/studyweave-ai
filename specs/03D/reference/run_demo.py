from pathlib import Path
import json,hashlib,statistics,time
from retrieval import search,metrics
P=Path(__file__).resolve().parents[1]/'fixtures'
def run():
    docs=json.loads((P/'corpus.json').read_text()); qs=json.loads((P/'qrels.json').read_text()); auth={d['scope']:(d['revision'],d['epoch'],'READY') for d in docs}; scopes=set(auth); gen='sandbox-v1'; out={}
    for regime in ['all_subjects','known_subject']:
        arms={}
        for method in ['bm25','lexhash','rrf','hybrid']:
            rows=[]
            for q in qs:
                kwargs=dict(auth=auth,principal='fixture',scopes=scopes,subject=q['subject'] if regime=='known_subject' else None,generation=gen,method=method,k=5,depth=10,threshold=.35,final_auth=auth,final_generation=gen)
                r=search(q['query'],docs,**kwargs); hits=[i for i,s in r['hits']]; row=dict(id=q['id'],hits=r['hits'],gate=r['gate'],answerable=q['answerable'],top_grade=q['qrels'].get(hits[0],0) if hits else 0,at1=metrics(hits,q['qrels'],1),at5=metrics(hits,q['qrels'],5));rows.append(row)
            positive=[r for r in rows if r['answerable']]; negative=[r for r in rows if not r['answerable']]; agg={f'{key}@{k}':statistics.mean(r[f'at{k}'][key] for r in positive) for k in [1,5] for key in ['recall','mrr','ndcg','hit']}
            gate=None
            if method=='hybrid': gate=dict(positive_candidate_count=sum(r['gate']=='CANDIDATE_ONLY' for r in positive),negative_candidate_count=sum(r['gate']=='CANDIDATE_ONLY' for r in negative),accepted_wrong_top_count=sum(r['gate']=='CANDIDATE_ONLY' and r['top_grade']<2 for r in rows),positive_total=len(positive),negative_total=len(negative))
            arms[method]={'metrics':agg,'gate_diagnostic':gate,'per_query':rows}
        out[regime]=arms
    return {'sandbox_only':True,'corpus_count':len(docs),'eligible_count':sum(d['eligible'] for d in docs),'query_count':len(qs),'answerable_count':sum(q['answerable'] for q in qs),'corpus_sha256':hashlib.sha256((P/'corpus.json').read_bytes()).hexdigest(),'qrels_sha256':hashlib.sha256((P/'qrels.json').read_bytes()).hexdigest(),'fixed_params':{'k':5,'depth':10,'rrf_c':60,'bm25_k1':1.2,'bm25_b':.75,'heuristic_threshold':.35},'regimes':out}
if __name__=='__main__':
    result=run();(P/'retrieval_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');
    for reg,arms in result['regimes'].items():
        print(reg)
        for m,a in arms.items():print(m,{k:round(v,4) for k,v in a['metrics'].items()},a['gate_diagnostic'])
