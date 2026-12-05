# -*- coding: utf-8 -*-
"""生成参考甘特图 CSV（可复算，非实验实测）。"""

from __future__ import annotations

import csv
from pathlib import Path

import scheduler_sim as s

OUT = Path(__file__).with_name("reference-gantt.csv")


def main() -> None:
    rows = []
    for ds, names in {
        "D1": ["FCFS", "SJF", "RR1", "RR2", "RR4"],
        "D2": ["FCFS", "SJF", "SRTF", "HRRN", "RR1", "RR2"],
        "D3": ["PRIO_NP", "PRIO_P", "FCFS"],
        "D4": ["SJF", "HRRN"],
        "D5": ["MLFQ"],
    }.items():
        for name in names:
            run = s.ALGOS[name](s.DATASETS[ds])
            for i, (start, end, pid, level) in enumerate(run["segments"], start=1):
                rows.append(
                    {
                        "dataset": ds,
                        "algorithm": name,
                        "segment_index": i,
                        "start": start,
                        "end": end,
                        "duration": end - start,
                        "pid": pid,
                        "level": level,
                        "avg_waiting": run["avg_waiting"],
                        "avg_turnaround": run["avg_turnaround"],
                        "avg_response": run["avg_response"],
                    }
                )
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} rows to {OUT.name}")


if __name__ == "__main__":
    main()
