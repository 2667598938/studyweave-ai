# -*- coding: utf-8 -*-
import csv,json,os,hashlib,sys
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQ=["README.md","SCOPE-DECISION.md","BATCH-RECORD.md","syllabus-diff-co02.md","co02-research-outline.md","catalog-issues.md","QUALITY-REPORT.md","source-registry.csv","rights-register.csv","source-verification.jsonl","syllabus-item-map.csv","knowledge-catalog.csv","co02-source-map.csv","exam-source-register.csv","exam-question-mapping.csv","exam-coverage.csv","taxonomy-crosswalk.csv","terminology.csv","formula-source-clues.csv","missing-evidence.csv","HANDOFF-TO-WORK-B.md","HANDOFF-TO-WORK-C.md","coverage-report.json","manifest.json","SHA256SUMS.txt"]
def rd(n):
 p=os.path.join(BASE,n)
 return list(csv.DictReader(open(p,encoding="utf-8-sig"))) if n.endswith(".csv") else [json.loads(l) for l in open(p,encoding="utf-8") if l.strip()] if n.endswith(".jsonl") else json.load(open(p,encoding="utf-8"))
def sh(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def chk(c,msg):
 if not c: raise SystemExit("FAIL: "+msg); print("PASS: "+msg)
def main():
 miss=[f for f in REQ if not os.path.isfile(os.path.join(BASE,f))]
 chk(not miss,"25 required files exist")
 sr=rd("source-registry.csv"); rr=rd("rights-register.csv"); sv=rd("source-verification.jsonl")
 chk(len(sr)==len(rr)==len(sv)==19,f"source/rights/verify = 19/19/19 (got {len(sr)}/{len(rr)}/{len(sv)})")
 ids={r["source_id"] for r in sr}
 chk(ids=={r["source_id"] for r in rr}=={r["source_id"] for r in sv},"source_id closed across three files")
 chk(all(r["license_status"]!="RIGHTS_CLEARED" for r in rr),"no RIGHTS_CLEARED")
 sm=rd("syllabus-item-map.csv"); kc=rd("knowledge-catalog.csv"); maps=rd("co02-source-map.csv")
 chk(len(sm)==9,f"syllabus 9 (got {len(sm)})"); chk(len(kc)==21,f"knowledge 21 (got {len(kc)})")
 chk(len(maps)>=21,f"source-map rows >=21 (got {len(maps)})")
 chk({r["knowledge_id"] for r in kc}=={r["knowledge_id"] for r in maps},"source-map covers all knowledge ids")
 chk({r["source_id"] for r in maps}<=ids,"source-map source ids closed")
 exs=rd("exam-source-register.csv"); qs=rd("exam-question-mapping.csv"); cov=rd("exam-coverage.csv")
 chk(len(exs)==3,f"exam sources 3 (got {len(exs)})"); chk(len(qs)==6,f"questions 6 (got {len(qs)})"); chk(len(cov)==21,"coverage 21")
 chk({r["exam_source_id"] for r in qs}<= {r["exam_source_id"] for r in exs},"question exam source closed")
 chk(all(q["relevance"] in ("DIRECT","SUPPORTING","NO_CANDIDATE") for q in qs),"question relevance values")
 chk(all(q["answer_status"]=="NOT_OFFICIAL_VERIFIED" for q in qs),"answer status unverified")
 chk({q["primary_knowledge_ids"] for q in qs}<={r["knowledge_id"] for r in kc},"question knowledge closed")
 tax=rd("taxonomy-crosswalk.csv"); term=rd("terminology.csv"); form=rd("formula-source-clues.csv"); gap=rd("missing-evidence.csv")
 chk(len(tax)==21,"taxonomy 21"); chk(len(term)==44,"terminology 44"); chk(len(form)==7,"formulas 7"); chk(len(gap)==14,"gaps 14")
 chk(all(t["related_knowledge_ids"] in {r["knowledge_id"] for r in kc} for t in term),"term knowledge closed")
 chk(all(set(f["source_ids"].split(";"))<=ids for f in form),"formula source closed")
 man=json.load(open(os.path.join(BASE,"manifest.json"),encoding="utf-8"))
 chk(man["file_count"]==24,"manifest file_count 24")
 chk(man["status"]=="DRAFT / NOT_REVIEWED / NOT_IMPORTABLE","manifest status")
 chk(all(r["review_status"]=="NOT_REVIEWED" and r["import_status"]=="NOT_IMPORTABLE" for r in kc),"catalog review/import status")
 covj=json.load(open(os.path.join(BASE,"coverage-report.json"),encoding="utf-8"))
 chk(covj["knowledge"]["total"]==21 and covj["syllabus_coverage"]["exact"]==9,"coverage counts")
 shf={l.split("  ")[1].strip() for l in open(os.path.join(BASE,"SHA256SUMS.txt"),encoding="utf-8") if l.strip()}
 chk(len(shf)==25,"SHA covers 25")
 for f in sorted(shf):
  p=os.path.join(BASE,f)
  if not os.path.isfile(p): raise SystemExit("FAIL: missing "+f)
  exp=next(l.split("  ")[0] for l in open(os.path.join(BASE,"SHA256SUMS.txt"),encoding="utf-8") if l.strip().endswith("  "+f))
  chk(sh(p)==exp,"SHA256 "+f)
 print("ALL CHECKS PASSED")
if __name__=="__main__": main()
