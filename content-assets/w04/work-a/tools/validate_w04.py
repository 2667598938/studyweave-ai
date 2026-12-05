#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""W04-A DS04 offline validation: format, keys, coverage, closure, SHA256.
Machine-checkable facts only; no subject-matter review or source-authenticity claim.
"""
import csv, json, os, sys, hashlib, collections
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED = [
 "README.md","SCOPE-DECISION.md","BATCH-RECORD.md",
 "source-registry.csv","source-verification.jsonl","rights-register.csv",
 "syllabus-item-map.csv","knowledge-catalog.csv","ds04-source-map.csv",
 "exam-source-register.csv","exam-question-mapping.csv","exam-coverage.csv",
 "taxonomy-crosswalk.csv","terminology.csv","formula-source-clues.csv",
 "syllabus-diff-ds04.md","ds04-research-outline.md","catalog-issues.md",
 "missing-evidence.csv","HANDOFF-TO-WORK-B.md","HANDOFF-TO-WORK-C.md",
 "QUALITY-REPORT.md","coverage-report.json","manifest.json","SHA256SUMS.txt",
]
def fail(m):
    print("FAIL:",m); return 1
def load_csv(n):
    with open(os.path.join(BASE,n),encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))
def load_jsonl(n):
    out=[]
    with open(os.path.join(BASE,n),encoding="utf-8") as f:
        for i,line in enumerate(f,1):
            line=line.strip()
            if not line: continue
            try: out.append(json.loads(line))
            except json.JSONDecodeError as e: raise ValueError(f"{n}:{i}: {e}")
    return out
def main():
    e=0
    print("== 文件存在性 ==")
    missing=[fn for fn in REQUIRED if not os.path.exists(os.path.join(BASE,fn))]
    for fn in missing: e+=fail("缺失 "+fn)
    print(f"required={len(REQUIRED)} missing={len(missing)}")
    print("== CSV/JSONL 可解析性 ==")
    for fn in [x for x in REQUIRED if x.endswith(".csv")]:
        try: print(f"{fn}: rows={len(load_csv(fn))} PASS")
        except Exception as ex: e+=fail(f"{fn}: {ex}")
    for fn in [x for x in REQUIRED if x.endswith(".jsonl")]:
        try: print(f"{fn}: rows={len(load_jsonl(fn))} PASS")
        except Exception as ex: e+=fail(f"{fn}: {ex}")
    print("== 主键/规模 ==")
    cat=load_csv("knowledge-catalog.csv"); kids=[r["knowledge_id"] for r in cat]
    if len(kids)!=26 or len(set(kids))!=26: e+=fail(f"knowledge-catalog 26/unique，实际 {len(kids)}/{len(set(kids))}")
    else: print("knowledge-catalog 26 unique PASS")
    sim=load_csv("syllabus-item-map.csv"); sids=[r["syllabus_item_id"] for r in sim]
    if len(sim)!=11 or len(set(sids))!=11: e+=fail(f"syllabus-item-map 11/unique，实际 {len(sim)}/{len(set(sids))}")
    else: print("syllabus-item-map 11 unique PASS")
    for fn,col,n in [("source-registry.csv","source_id",16),("rights-register.csv","source_id",16),("terminology.csv","term_id",len(load_csv("terminology.csv"))),("formula-source-clues.csv","clue_id",3),("exam-question-mapping.csv","mapping_id",7),("taxonomy-crosswalk.csv","row_id",26),("exam-coverage.csv","knowledge_id",26),("missing-evidence.csv","gap_id",13),("ds04-source-map.csv","map_id",29)]:
        rows=load_csv(fn); ids=[r[col] for r in rows]
        if len(rows)!=n or len(set(ids))!=len(ids): e+=fail(f"{fn}: 期望{n}行/唯一{col}，实际{len(rows)}/{len(set(ids))}")
        else: print(f"{fn}: {n} unique PASS")
    print("== 引用闭合 ==")
    sreg=set(r["source_id"] for r in load_csv("source-registry.csv"))
    states=set(r["source_state_5"] for r in load_csv("source-registry.csv"))
    allowed={"LOCATED","BIBLIO_VERIFIED","EXCERPT_VERIFIED","RIGHTS_CLEARED","WITHDRAWN"}
    if states-allowed or "" in states: e+=fail(f"source_state_5 非法: {states-allowed}")
    else: print(f"source_state_5 五态 PASS: {states}")
    rights=set(r["source_id"] for r in load_csv("rights-register.csv"))
    if sreg!=rights: e+=fail(f"source/rights 不闭合: {sreg^rights}")
    else: print("source/rights 16/16 闭合 PASS")
    ver=load_jsonl("source-verification.jsonl")
    bad=[r["source_id"] for r in ver if r["source_id"] not in sreg]
    if bad: e+=fail(f"source-verification 未知来源 {bad}")
    else: print("source-verification 引用闭合 PASS")
    smap=load_csv("ds04-source-map.csv")
    bads=[r["source_id"] for r in smap if r["source_id"] not in sreg]
    badk=[r["knowledge_id"] for r in smap if r["knowledge_id"] not in set(kids)]
    if bads or badk: e+=fail(f"source-map 未知 source={bads[:3]} knowledge={badk[:3]}")
    else: print(f"source-map {len(smap)} 行引用闭合 PASS")
    covered=set(r["knowledge_id"] for r in smap)
    if covered!=set(kids): e+=fail(f"source-map 未覆盖: {sorted(set(kids)-covered)}")
    else: print("26 点来源映射全覆盖 PASS")
    for r in cat:
        for sid in [x for x in r["primary_source_ids"].split(";") if x]:
            if sid not in sreg: e+=fail(f"{r['knowledge_id']} 未知来源 {sid}")
    tx=load_csv("taxonomy-crosswalk.csv")
    if set(r["knowledge_id"] for r in tx)!=set(kids): e+=fail("taxonomy 未覆盖")
    else: print("26 点 taxonomy 全覆盖 PASS")
    missing_atoms=[r for r in tx if r["atom_exists"]=="N"]
    if len(missing_atoms)!=2: e+=fail(f"taxonomy 缺口期望2，实际{len(missing_atoms)}")
    else: print("taxonomy 2 个原子缺口 PASS")
    ec=load_csv("exam-coverage.csv")
    if set(r["knowledge_id"] for r in ec)!=set(kids): e+=fail("exam-coverage 未覆盖")
    else: print("26 点真题覆盖全表 PASS")
    exams=load_csv("exam-question-mapping.csv")
    for r in exams:
        if r["primary_knowledge_ids"]=="":
            if r["relevance"]!="NO_CANDIDATE": e+=fail(f"{r['mapping_id']} 空主引用但relevance={r['relevance']}")
        for kid in [x for x in r["primary_knowledge_ids"].split(";") if x]:
            if kid not in set(kids): e+=fail(f"{r['mapping_id']} 未知主引用 {kid}")
        for kid in [x for x in r["secondary_knowledge_ids"].split(";") if x]:
            if kid not in set(kids): e+=fail(f"{r['mapping_id']} 未知次引用 {kid}")
    for r in load_csv("terminology.csv"):
        for kid in [x for x in r["related_knowledge_ids"].split(";") if x]:
            if kid not in set(kids): e+=fail(f"{r['term_id']} 未知知识点 {kid}")
        for sid in [x for x in r["source_ids"].split(";") if x]:
            if sid not in sreg: e+=fail(f"{r['term_id']} 未知来源 {sid}")
    for r in load_csv("formula-source-clues.csv"):
        for kid in [x for x in r["knowledge_ids"].split(";") if x]:
            if kid not in set(kids): e+=fail(f"{r['clue_id']} 未知知识点 {kid}")
        for sid in [x for x in r["source_ids"].split(";") if x]:
            if sid not in sreg: e+=fail(f"{r['clue_id']} 未知来源 {sid}")
    for r in sim:
        for kid in [x for x in r["knowledge_ids"].split(";") if x]:
            if kid not in set(kids): e+=fail(f"{r['syllabus_item_id']} 未知候选 {kid}")
    if sum(1 for r in sim if r["mapping_type"]=="NO_CANDIDATE")!=1: e+=fail("syllabus NO_CANDIDATE 期望1 (堆)")
    print("== 统计口径 ==")
    print("severity:",dict(collections.Counter(r["severity"] for r in load_csv("missing-evidence.csv"))))
    print("scope:",dict(collections.Counter(r["scope_match"] for r in cat)))
    print("best_evidence:",dict(collections.Counter(r["best_evidence_level"] for r in cat)))
    print("map_levels:",dict(collections.Counter(r["evidence_level"] for r in smap)))
    print("taxonomy:",dict(collections.Counter(r["match_type"] for r in tx)))
    print("exam:",dict(collections.Counter(r["relevance"] for r in exams)))
    print("syllabus:",dict(collections.Counter(r["mapping_type"] for r in sim)))
    print("== SHA256 ==")
    sums=os.path.join(BASE,"SHA256SUMS.txt")
    if os.path.exists(sums):
        ok=bad=0
        for line in open(sums,encoding="utf-8"):
            line=line.strip()
            if not line: continue
            digest,fn=line.split("  ",1); p=os.path.join(BASE,fn)
            if not os.path.exists(p): bad+=1; print("MISSING",fn); continue
            if hashlib.sha256(open(p,"rb").read()).hexdigest()==digest: ok+=1
            else: bad+=1; print("MISMATCH",fn)
        print(f"SHA256 {ok} OK, {bad} BAD")
        if bad: e+=1
    print("== 结果 ==")
    print("PASS" if e==0 else f"FAIL errors={e}")
    return 0 if e==0 else 1
if __name__=="__main__":
    sys.exit(main())
