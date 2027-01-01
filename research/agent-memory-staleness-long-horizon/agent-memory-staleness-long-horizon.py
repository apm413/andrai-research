import csv
import sys
from collections import defaultdict


def pct(n: int, d: int) -> float:
    return (n / d * 100.0) if d else 0.0


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else "agent-memory-staleness-long-horizon.csv"
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    by_h = defaultdict(list)
    for r in rows:
        by_h[r["horizon"]].append(r)

    def summarize(label, sub):
        n = len(sub)
        n_upd = sum(int(r["fact_updated"]) for r in sub)
        n_keep = n - n_upd
        ac = sum(int(r["append_correct"]) for r in sub)
        ast = sum(int(r["append_stale"]) for r in sub)
        wc = sum(int(r["window_correct"]) for r in sub)
        wf = sum(int(r["window_forgot"]) for r in sub)
        uc = sum(int(r["upsert_correct"]) for r in sub)
        ust = sum(int(r["upsert_stale"]) for r in sub)
        print(f"{label} (n={n}, upd={n_upd}, keep={n_keep}):")
        print(f"  append_only    | Acc={ac:2d}/{n} ({pct(ac,n):6.2f}%) | Stale={ast:2d}/{n_upd} ({pct(ast,n_upd):6.2f}%)")
        print(f"  recency_window | Acc={wc:2d}/{n} ({pct(wc,n):6.2f}%) | Forgot={wf:2d}/{n} ({pct(wf,n):6.2f}%)")
        print(f"  versioned_ups  | Acc={uc:2d}/{n} ({pct(uc,n):6.2f}%) | Stale={ust:2d}/{n_upd} ({pct(ust,n_upd):6.2f}%)")

    print("=== AGENT MEMORY BY HORIZON ===")
    for h in ("5_turns", "15_turns", "30_turns"):
        summarize(h, by_h[h])

    print("\n=== OVERALL ===")
    summarize("total", rows)


if __name__ == "__main__":
    main()
