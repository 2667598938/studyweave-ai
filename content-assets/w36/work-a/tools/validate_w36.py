import csv,json,os,hashlib,sys
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(n):
 p=os.path.join(BASE,n)
 return list(csv.DictReader(open(p,encoding="utf-8-sig"))) if n.endswith(".csv") else [json.loads(l) for l in open(p,encoding="utf-8") if l.strip()] if n.endswith(".jsonl") else json.load(open(p,encoding="utf-8"))
def sh(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def chk(c,m):
 if not c: raise SystemExit("FAIL: "+m)
 print("PASS: "+m)
man=json.load(open(os.path.join(BASE,"manifest.json"),encoding="utf-8")) if os.path.exists(os.path.join(BASE,"manifest.json")) else None
if not man: raise SystemExit("FAIL: manifest missing")
ch=man["scope"][0].lower(); smf=f"{ch}-source-map.csv"; diff=f"syllabus-diff-{ch}.md"; outl=f"{ch}-research-outline.md"
REQ=["README.md","SCOPE-DECISION.md","BATCH-RECORD.md",diff,outl,"catalog-issues.md","QUALITY-REPORT.md","source-registry.csv","rights-register.csv","source-verification.jsonl","syllabus-item-map.csv","knowledge-catalog.csv",smf,"exam-source-register.csv","exam-question-mapping.csv","exam-coverage.csv","taxonomy-crosswalk.csv","terminology.csv","formula-source-clues.csv","missing-evidence.csv","HANDOFF-TO-WORK-B.md","HANDOFF-TO-WORK-C.md","coverage-report.json","manifest.json","SHA256SUMS.txt"]
chk(all(os.path.isfile(os.path.join(BASE,f)) for f in REQ),"25 required files")
cov=rd("coverage-report.json"); sr=rd("source-registry.csv"); rr=rd("rights-register.csv"); sv=rd("source-verification.jsonl")
n=cov["source"]["total"]; chk(len(sr)==len(rr)==len(sv)==n,f"source/rights/verify={n}")
ids={r["source_id"] for r in sr}; chk(ids=={r["source_id"] for r in rr}=={r["source_id"] for r in sv},"source_id closed")
chk(all(r["license_status"]!="RIGHTS_CLEARED" for r in rr),"no RIGHTS_CLEARED")
sm=rd("syllabus-item-map.csv"); kc=rd("knowledge-catalog.csv"); maps=rd(smf)
chk(len(sm)==cov["syllabus_coverage"]["exact"]+cov["syllabus_coverage"]["partial"]+cov["syllabus_coverage"]["no_candidate"],f"syllabus {len(sm)}")
chk(len(kc)==cov["knowledge"]["total"],f"knowledge {len(kc)}")
chk({r["knowledge_id"] for r in maps}=={r["knowledge_id"] for r in kc},"source map covers knowledge")
chk({r["source_id"] for r in maps}<=ids,"source map source closed")
exs=rd("exam-source-register.csv"); qs=rd("exam-question-mapping.csv"); ec=rd("exam-coverage.csv")
chk(len(exs)==3 and len(qs)==cov["exam_coverage"]["direct"]+cov["exam_coverage"]["supporting"],"exam counts")
chk(len(ec)==len(kc),"exam coverage rows")
chk({q["exam_source_id"] for q in qs}<={e["exam_source_id"] for e in exs},"exam source closed")
chk(all(q["answer_status"]=="NOT_OFFICIAL_VERIFIED" for q in qs),"answer unverified")
chk({q["primary_knowledge_ids"] for q in qs}<={r["knowledge_id"] for r in kc},"question knowledge closed")
tax=rd("taxonomy-crosswalk.csv"); tr=rd("terminology.csv"); fo=rd("formula-source-clues.csv"); gp=rd("missing-evidence.csv")
chk(len(tax)==len(kc) and len(ec)==len(kc),"taxonomy/coverage rows")
chk(len(tr)==man["counts"]["terms"] and len(fo)==man["counts"]["formulas"] and len(gp)==man["counts"]["gaps"],"term/formula/gap counts")
chk(all(t["related_knowledge_ids"] in {r["knowledge_id"] for r in kc} for t in tr),"term knowledge closed")
chk(all(set(f["source_ids"].split(";"))<=ids for f in fo),"formula source closed")
chk(man["file_count"]==24,"manifest file_count 24")
chk(all(r["review_status"]=="NOT_REVIEWED" and r["import_status"]=="NOT_IMPORTABLE" for r in kc),"catalog status")
shf={l.split("  ")[1].strip() for l in open(os.path.join(BASE,"SHA256SUMS.txt"),encoding="utf-8") if l.strip()}
chk(len(shf)==25,"SHA covers 25")
for f in sorted(shf):
 p=os.path.join(BASE,f)
 chk(os.path.isfile(p),"exists "+f)
 exp=next(l.split("  ")[0] for l in open(os.path.join(BASE,"SHA256SUMS.txt"),encoding="utf-8") if l.strip().endswith("  "+f))
 chk(sh(p)==exp,"SHA "+f)
print("ALL CHECKS PASSED")
