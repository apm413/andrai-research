#!/usr/bin/env python3
"""Воспроизводимый расчёт COCO OKS для ключевых точек при одинаковом сдвиге (без сети)."""
import csv
import math
import sys


def oks_single(d, s, sigma):
    k = 2.0 * sigma
    return math.exp(-(d * d) / (2.0 * s * s * k * k))


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "keypoint-pose-oks-tolerance.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["oks"] = oks_single(float(r["shift_px"]), float(r["scale_s"]), float(r["sigma"]))
    for grp in ("eye_nose", "wrist", "hip"):
        sub = [r for r in rows if r["joint_group"] == grp]
        mean_oks = sum(r["oks"] for r in sub) / len(sub)
        p50 = sum(1 for r in sub if r["oks"] >= 0.50)
        p75 = sum(1 for r in sub if r["oks"] >= 0.75)
        d8 = [r["oks"] for r in sub if float(r["shift_px"]) == 8.0][0]
        print(
            f"{grp:10s} n={len(sub):2d} mean_OKS={mean_oks:.4f} "
            f"OKS(8px)={d8:.4f} | >=0.50: {p50}/{len(sub)} ({pct(p50, len(sub)):.2f}%) "
            f"| >=0.75: {p75}/{len(sub)} ({pct(p75, len(sub)):.2f}%)"
        )
    all_mean = sum(r["oks"] for r in rows) / len(rows)
    a50 = sum(1 for r in rows if r["oks"] >= 0.50)
    a75 = sum(1 for r in rows if r["oks"] >= 0.75)
    print(f"ALL        n={len(rows):2d} mean_OKS={all_mean:.4f} | >=0.50: {a50}/{len(rows)} ({pct(a50, len(rows)):.2f}%) | >=0.75: {a75}/{len(rows)} ({pct(a75, len(rows)):.2f}%)")


if __name__ == "__main__":
    main()
