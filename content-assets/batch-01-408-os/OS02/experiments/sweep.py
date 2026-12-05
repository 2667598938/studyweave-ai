import scheduler_sim as s
for ds in ["D1","D2"]:
    print(ds)
    for q in range(1,10):
        r=s.round_robin(s.DATASETS[ds],q)
        print(q, r["avg_waiting"], r["avg_turnaround"], r["avg_response"], " ".join(f"{a}-{b}:{p}" for a,b,p,l in r["segments"]))
