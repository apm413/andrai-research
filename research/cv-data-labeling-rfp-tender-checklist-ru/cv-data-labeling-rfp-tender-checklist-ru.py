import csv
import sys
from collections import defaultdict


def mean(vals):
    return sum(vals) / len(vals) if vals else 0.0


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else "cv-data-labeling-rfp-tender-checklist-ru.csv"
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    by_t = defaultdict(list)
    for r in rows:
        by_t[r["rfp_tier"]].append(r)

    print("=== CV RFP / SLA TIERS (30 batches x 1000 items) ===")
    summary = {}
    for t in ("basic_tz", "standard_tz", "full_12_sla"):
        sub = by_t[t]
        n = len(sub)
        avg_sla = mean([float(r["sla_items_covered"]) for r in sub])
        disp = sum(int(r["disputes"]) for r in sub)
        avg_rework = mean([float(r["rework_pct"]) for r in sub])
        avg_cost = mean([float(r["extra_cost_pct"]) for r in sub])
        fpa = sum(int(r["first_pass_accept"]) for r in sub)
        summary[t] = (avg_sla, disp, avg_rework, avg_cost, fpa, n)
        print(
            f"{t:12s} | n={n} | SLA={avg_sla:4.1f}/12 | Disputes={disp:3d} ({disp/n:4.1f}/batch) "
            f"| Rework={avg_rework:5.2f}% | ExtraCost={avg_cost:5.2f}% | FirstPass={fpa:2d}/{n} ({fpa/n*100:6.2f}%)"
        )

    b = summary["basic_tz"]
    f = summary["full_12_sla"]
    print("\n=== FULL_12_SLA VS BASIC_TZ ===")
    print(f"Disputes delta:  {(f[1]-b[1])/b[1]*100:+.2f}% ({b[1]} -> {f[1]})")
    print(f"Rework delta:    {(f[2]-b[2])/b[2]*100:+.2f}% ({b[2]:.2f}% -> {f[2]:.2f}%)")
    print(f"ExtraCost delta: {(f[3]-b[3])/b[3]*100:+.2f}% ({b[3]:.2f}% -> {f[3]:.2f}%)")


if __name__ == "__main__":
    main()
