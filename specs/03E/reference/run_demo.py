from pathlib import Path
import json,collections
from graph import load
p=Path(__file__).resolve().parents[1]; g=load(p/'fixtures/graph.json'); old=json.loads((p/'fixtures/results.json').read_text());
paths=[]
for x in old['paths']:
 paths.append({'target':x['target'],'label':x['label'],'scope':x['scope'],**g.path(x['target'],g.snapshot(x['scope']),1)})
connected={e[k] for e in g.edges for k in ['from','to']}
print(json.dumps({'nodes':len(g.nodes),'edges':len(g.edges),'types':dict(collections.Counter(e['type'] for e in g.edges)),'connected_nodes':len(connected),'isolated_nodes':len(g.nodes)-len(connected),'paths':paths,'ambiguous_alias':g.resolve('TLB',g.snapshot('408'),1),'blocked_path':g.path('K-DS04-013',g.snapshot('408',deny=['K-DS04-009']),1)},ensure_ascii=False,indent=2))
