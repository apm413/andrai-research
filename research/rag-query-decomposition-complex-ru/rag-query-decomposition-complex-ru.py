import csv
import sys
from collections import defaultdict


def pct(num: int, den: int) -> float:
    return (num / den * 100.0) if den else 0.0


def mean(vals):
    return sum(vals) / len(vals) if vals else 0.0


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else "rag-query-decomposition-complex-ru.csv"
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    strata = defaultdict(list)
    for r in rows:
        strata[r["stratum"]].append(r)

    modes = [
        ("single_dense", "single_hits5", "single_latency_ms"),
        ("always_decompose", "always_hits5", "always_latency_ms"),
        ("routed_decompose", "routed_hits5", "routed_latency_ms"),
    ]

    def show(label, sub):
        gold = sum(int(r["gold_docs"]) for r in sub)
        print(f"{label} (queries={len(sub)}, gold_docs={gold}):")
        for m, hk, lk in modes:
            hits = sum(int(r[hk]) for r in sub)
            all_hit = sum(1 for r in sub if int(r[hk]) == int(r["gold_docs"]))
            lat = mean([float(r[lk]) for r in sub])
            print(
                f"  {m:18s} | Recall@5={hits:2d}/{gold:2d} ({pct(hits, gold):6.2f}%) "
                f"| Complete={all_hit:2d}/{len(sub):2d} ({pct(all_hit, len(sub)):6.2f}%) "
                f"| AvgLat={lat:6.2f} ms"
            )

    print("=== BY STRATUM ===")
    for st in ("single_hop", "two_hop_bridge", "three_hop_compare"):
        show(st, strata[st])

    print("\n=== OVERALL ===")
    show("all_queries", rows)

    total_gold = sum(int(r["gold_docs"]) for r in rows)
    s_rec = pct(sum(int(r["single_hits5"]) for r in rows), total_gold)
    a_rec = pct(sum(int(r["always_hits5"]) for r in rows), total_gold)
    r_rec = pct(sum(int(r["routed_hits5"]) for r in rows), total_gold)
    s_lat = mean([float(r["single_latency_ms"]) for r in rows])
    a_lat = mean([float(r["always_latency_ms"]) for r in rows])
    r_lat = mean([float(r["routed_latency_ms"]) for r in rows])
    print("\n=== DELTAS ===")
    print(f"routed vs single Recall@5: {r_rec - s_rec:+.2f} pp")
    print(f"routed vs always Recall@5: {r_rec - a_rec:+.2f} pp")
    print(f"routed vs always Latency:  {r_lat - a_lat:+.2f} ms ({(r_lat/a_lat - 1)*100:+.2f}%)")
    print(f"routed vs single Latency:  x{r_lat/s_lat:.2f}")


if __name__ == "__main__":
    main()
