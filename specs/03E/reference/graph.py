"""Deterministic offline candidate graph; no production authority."""
from collections import defaultdict, deque
from dataclasses import dataclass
import heapq,json,hashlib,unicodedata
from pathlib import Path
REL={'REQ','REC','RELATED','CLOSE_MATCH','EXACT_MATCH','BROADER'}
SYMMETRIC={'RELATED','CLOSE_MATCH','EXACT_MATCH'}
def digest(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def norm(s):return unicodedata.normalize('NFC',s).strip().casefold()
class GraphError(ValueError):pass
@dataclass(frozen=True)
class Snapshot:
 graph_hash:str
 epoch:int
 visible:frozenset
 sandbox:bool=True
class Graph:
 def __init__(self,nodes,edges,aliases=()):
  self.nodes={n['id']:dict(n) for n in nodes}
  if len(self.nodes)!=len(nodes):raise GraphError('DUP_NODE')
  self.edges=[];keys=set();ids=set();self.parents=defaultdict(list);self.adj=defaultdict(list)
  for e in edges:
   s,t,k=e['from'],e['to'],e['type']
   if k not in REL or s not in self.nodes or t not in self.nodes or s==t:raise GraphError('BAD_EDGE')
   if not e.get('reason','').strip() or e.get('review')!='CANDIDATE':raise GraphError('BAD_EVIDENCE')
   pair=tuple(sorted((s,t))) if k in SYMMETRIC else (s,t);key=(k,*pair)
   if key in keys or e['id'] in ids:raise GraphError('DUP_EDGE')
   ids.add(e['id']);keys.add(key);e=dict(e);self.edges.append(e);self.adj[s].append((t,e))
   if k in SYMMETRIC:self.adj[t].append((s,e))
   if k=='REQ':self.parents[t].append(e)
  self.topo=set_topo(self.nodes,self.edges);self.alias=defaultdict(set)
  for n in nodes:self.alias[norm(n['label'])].add(n['id'])
  for a in aliases:
   if a['id'] not in self.nodes or not norm(a['label']):raise GraphError('BAD_ALIAS')
   self.alias[norm(a['label'])].add(a['id'])
  self.hash=digest({'nodes':sorted(nodes,key=lambda x:x['id']),'edges':sorted(edges,key=lambda x:x['id']),'aliases':sorted(aliases,key=lambda x:(x['id'],x['label']))})
 def snapshot(self,scope=None,deny=(),epoch=1):return Snapshot(self.hash,epoch,frozenset(n for n,v in self.nodes.items() if (scope is None or scope in v['scopes']) and n not in deny))
 def check(self,snap,current_epoch):
  if not snap.sandbox or snap.graph_hash!=self.hash or snap.epoch!=current_epoch or not snap.visible<=self.nodes.keys():raise GraphError('STALE_OR_INVALID_SNAPSHOT')
 def resolve(self,query,snap,current_epoch):
  self.check(snap,current_epoch);ids=sorted(self.alias.get(norm(query),set())&snap.visible);return {'state':'UNKNOWN' if not ids else 'UNIQUE' if len(ids)==1 else 'AMBIGUOUS','ids':ids}
 def path(self,target,snap,current_epoch,mastered=(),max_nodes=80):
  self.check(snap,current_epoch)
  if target not in snap.visible:return {'state':'UNAVAILABLE','steps':[]}
  if type(max_nodes)!=int or not 1<=max_nodes<=500:raise GraphError('BAD_LIMIT')
  done=set(mastered)&snap.visible;need=set();stack=[target];links={};blocked=False
  while stack:
   n=stack.pop()
   if n in need or n in done:continue
   need.add(n)
   if len(need)>max_nodes:return {'state':'LIMIT','steps':[]}
   for e in self.parents[n]:
    p=e['from']
    if p not in snap.visible:blocked=True;continue
    links[e['id']]=e;stack.append(p)
  if blocked:return {'state':'DEPENDENCY_UNAVAILABLE','steps':[]}
  steps=[{'id':n,'label':self.nodes[n]['label'],'incoming':[e['id'] for e in sorted(self.parents[n],key=lambda x:x['id']) if e['from'] in need or e['from'] in done]} for n in self.topo if n in need]
  return {'state':'CANDIDATE_PLAN' if steps else 'ALREADY_ASSUMED_MASTERED','steps':steps,'assumption':'SANDBOX_ONLY; no verified mastery or syllabus; no edge does not prove no prerequisite','edge_ids':sorted(links)}
 def expand(self,seed,snap,current_epoch,depth=1,max_nodes=20,kinds=('REQ','REC','RELATED')):
  self.check(snap,current_epoch)
  if type(depth)!=int or type(max_nodes)!=int or not 0<=depth<=3 or not 1<=max_nodes<=100 or not set(kinds)<=REL:raise GraphError('BAD_LIMIT')
  if seed not in snap.visible:return {'state':'UNAVAILABLE','nodes':[],'edges':[]}
  seen={seed};q=deque([(seed,0)]);out={};truncated=False
  while q:
   n,d=q.popleft()
   if d>=depth:continue
   for other,e in sorted(self.adj[n],key=lambda x:(x[0],x[1]['id'])):
    if other not in snap.visible or e['type'] not in kinds:continue
    if other not in seen:
     if len(seen)>=max_nodes:truncated=True;continue
     seen.add(other);q.append((other,d+1))
    out[e['id']]=e
  return {'state':'CANDIDATE_ONLY','nodes':sorted(seen),'edges':sorted(out),'truncated':truncated}
def set_topo(nodes,edges):
 indeg={n:0 for n in nodes};adj=defaultdict(list)
 for e in edges:
  if e['type']=='REQ':indeg[e['to']]+=1;adj[e['from']].append(e['to'])
 heap=[n for n,d in indeg.items() if d==0];heapq.heapify(heap);ordered=[]
 while heap:
  n=heapq.heappop(heap);ordered.append(n)
  for t in adj[n]:
   indeg[t]-=1
   if indeg[t]==0:heapq.heappush(heap,t)
 if len(ordered)!=len(nodes):raise GraphError('REQUIRED_CYCLE')
 return ordered
def load(path):
 x=json.loads(Path(path).read_text(encoding='utf-8'));return Graph(x['nodes'],x['edges'],x['aliases'])
