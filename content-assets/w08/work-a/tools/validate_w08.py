# -*- coding: utf-8 -*-
"""W08-A CO01 offline validation."""
import csv,json,hashlib,os,sys,collections
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails=[]
def fail(m):
 fails.append(m); print("FAIL:",m); return 1
def ck(name,n):
 rows=list(csv.DictReader(open(os.path.join(BASE,name),encoding="utf-8-sig")))
 print(f"{name}: rows={len(rows)} {'PASS' if len(rows)==n else 'FAIL'}")
 if len(rows)!=n: fail(f"{name} rows {len(rows)} != {n}")
 return rows
def uniq(rows,key):
 vals=[r[key] for r in rows]; dup=[k for k,v in collections.Counter(vals).items() if v>1]
 print(f"{key}: {len(vals)} rows, {len(set(vals))} unique {'PASS' if not dup else 'FAIL'}")
 if dup: fail(f"duplicate {key}: {dup}")
 return set(vals)
REQ=["README.md","SCOPE-DECISION.md","BATCH-RECORD.md","syllabus-diff-co01.md","co01-research-outline.md","catalog-issues.md","QUALITY-REPORT.md","source-registry.csv","rights-register.csv","source-verification.jsonl","syllabus-item-map.csv","knowledge-catalog.csv","co01-source-map.csv","exam-source-register.csv","exam-question-mapping.csv","exam-coverage.csv","taxonomy-crosswalk.csv","terminology.csv","formula-source-clues.csv","missing-evidence.csv","HANDOFF-TO-WORK-B.md","HANDOFF-TO-WORK-C.md","coverage-report.json","manifest.json","SHA256SUMS.txt"]
print("== 文件存在性 ==")
missing=[f for f in REQ if not os.path.exists(os.path.join(BASE,f))]
print(f"required={len(REQ)} missing={len(missing)} {'PASS' if not missing else 'FAIL'}")
if missing: fail(f"missing {missing}")
print("== CSV/JSONL ==")
syl=ck("syllabus-item-map.csv",5); kid=ck("knowledge-catalog.csv",11); src=ck("source-registry.csv",20)
rights=ck("rights-register.csv",20); sm=ck("co01-source-map.csv",20); exs=ck("exam-source-register.csv",3)
eq=ck("exam-question-mapping.csv",2); cov=ck("exam-coverage.csv",11); tx=ck("taxonomy-crosswalk.csv",11)
term=ck("terminology.csv",39); form=ck("formula-source-clues.csv",6); gap=ck("missing-evidence.csv",12)
sv=[json.loads(l) for l in open(os.path.join(BASE,"source-verification.jsonl"),encoding="utf-8") if l.strip()]
print(f"source-verification.jsonl: rows={len(sv)} {'PASS' if len(sv)==20 else 'FAIL'}")
if len(sv)!=20: fail("verification count")
print("== 主键/规模 ==")
kids=uniq(kid,"knowledge_id"); sids=uniq(syl,"syllabus_item_id"); srcids=uniq(src,"source_id"); uniq(rights,"source_id")
uniq(term,"term_id"); uniq(form,"clue_id"); uniq(eq,"mapping_id"); uniq(tx,"row_id"); uniq(cov,"knowledge_id"); uniq(gap,"gap_id"); uniq(sm,"map_id")
print("== 引用闭合 ==")
if not {s["source_id"] for s in sv} <= srcids: fail("verification source not in registry")
else: print("verification 闭合 PASS")
if {r["source_id"] for r in rights} != srcids: fail("rights source mismatch")
else: print("source/rights 20/20 闭合 PASS")
if not {r["source_id"] for r in sm} <= srcids: fail("map source missing")
else: print(f"source-map {len(sm)} 行闭合 PASS")
if not kids <= {r["knowledge_id"] for r in sm}: fail("knowledge not mapped")
else: print("11 点来源映射全覆盖 PASS")
if not kids <= {r["knowledge_id"] for r in tx}: fail("taxonomy missing knowledge")
else: print("11 点 taxonomy 全覆盖 PASS")
if {r["knowledge_id"] for r in cov} != kids: fail("exam coverage mismatch")
else: print("11 点真题覆盖全表 PASS")
nmiss=sum(1 for r in tx if r["atom_exists"]=="N")
if nmiss!=4: fail(f"taxonomy missing {nmiss} != 4")
else: print("taxonomy 4 缺失原子 PASS")
# mapping coverage counts
if sum(int(r["concept_count"]) for r in syl)!=9: fail("syllabus association != 9")
else: print("大纲关联 9 PASS")
print("== 统计 ==")
print("severity:",dict(collections.Counter(r["severity"] for r in gap)))
print("scope:",dict(collections.Counter(r["scope_match"] for r in kid)))
print("best:",dict(collections.Counter(r["best_evidence_level"] for r in kid)))
print("map:",dict(collections.Counter(r["evidence_level"] for r in sm)))
print("taxonomy:",dict(collections.Counter(r["match_type"] for r in tx)))
print("exam:",dict(collections.Counter(r["relevance"] for r in eq)))
print("syllabus:",dict(collections.Counter(r["mapping_type"] for r in syl)))
man=json.load(open(os.path.join(BASE,"manifest.json"),encoding="utf-8"))
if man["file_count"]!=24: fail(f"manifest file_count {man['file_count']} != 24")
else: print("manifest file_count=24 PASS")
print("== SHA256 ==")
bad=0; n=0
for line in open(os.path.join(BASE,"SHA256SUMS.txt"),encoding="utf-8"):
 if not line.strip(): continue
 h,f=line.strip().split("  ",1); n+=1
 p=os.path.join(BASE,f)
 if not os.path.exists(p) or hashlib.sha256(open(p,"rb").read()).hexdigest()!=h: bad+=1; print("BAD",f)
print(f"SHA256 {n} OK, {bad} BAD {'PASS' if bad==0 and n==25 else 'FAIL'}")
if bad or n!=25: fail("sha mismatch")
print("== 结果 ==")
print("PASS" if not fails else f"FAIL errors={len(fails)}")
sys.exit(0 if not fails else 1)
