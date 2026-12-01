import json,collections
from pathlib import Path
from verify import run,digest
R=Path(__file__).resolve().parents[1]
a=json.loads((R/'fixtures/authority.json').read_text());c=json.loads((R/'fixtures/cases.json').read_text())
rows=[{'id':x['id'],'expected':x['expected_status'],'actual':run(x['case'],a)} for x in c]
counts=dict(collections.Counter(r['actual']['status'] for r in rows));correct=sum(r['expected']==r['actual']['status'] for r in rows)
result={'authority_hash':digest(a),'cases_hash':digest(c),'count':len(rows),'match':correct,'statuses':counts,'false_release':sum(r['expected']!='VERIFIED_FIXTURE' and r['actual']['status']=='VERIFIED_FIXTURE' for r in rows),'rows':rows}
(R/'fixtures/results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print({k:v for k,v in result.items() if k!='rows'})
