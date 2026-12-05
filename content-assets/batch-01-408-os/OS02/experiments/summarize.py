import json
d=json.load(open("reference-runs.json",encoding="utf-8"))
for ds,v in d.items():
    print("###",ds, [(p["pid"],p["arrival"],p["burst"],p["priority"]) for p in v["processes"]])
    for name,r in v["runs"].items():
        seg=" ".join(f"{s}-{e}:{p}({l})" for s,e,p,l in r["segments"])
        print(f"[{name}] wait={r['avg_waiting']} tat={r['avg_turnaround']} resp={r['avg_response']} wgt={r['avg_weighted_turnaround']}")
        print("   ",seg)
        print("   ", " ".join(f"{m['pid']}:C{m['completion']}/W{m['waiting']}" for m in r["metrics"]))
