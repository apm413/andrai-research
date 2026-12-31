#!/usr/bin/env python3
"""Воспроизводимая оценка влияния флагов occlusion и truncation на Recall/Precision детектора (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "bbox-occlusion-truncation-flags.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    print(f"Total GT objects: {n}")
    for vis in ("clear", "occluded", "truncated"):
        sub = [r for r in rows if r["visibility"] == vis]
        r50 = sum(int(r["matched_iou50"]) for r in sub)
        r75 = sum(int(r["matched_iou75"]) for r in sub)
        print(f"{vis:10s} n={len(sub):2d} | R@0.50={r50}/{len(sub)} ({pct(r50, len(sub)):.2f}%) | R@0.75={r75}/{len(sub)} ({pct(r75, len(sub)):.2f}%)")

    # Все объекты в оценке (Hard-режим: без исключения перекрытых и обрезанных)
    tp50_all = sum(int(r["matched_iou50"]) for r in rows)
    tp75_all = sum(int(r["matched_iou75"]) for r in rows)
    # Исключили перекрытые и обрезанные из GT, но предсказания модели по ним остались и стали ложными FP
    clear = [r for r in rows if r["visibility"] == "clear"]
    tp50_clear = sum(int(r["matched_iou50"]) for r in clear)
    tp75_clear = sum(int(r["matched_iou75"]) for r in clear)
    spurious_fp = sum(int(r["matched_iou50"]) for r in rows if r["visibility"] != "clear")
    no_flag_missed = sum(int(r["flag_missing_in_eval"]) for r in rows)
    prec_naïve = pct(tp50_clear, tp50_clear + spurious_fp)
    print("-" * 78)
    print(f"ALL (Hard)   R@0.50={tp50_all}/{n} ({pct(tp50_all, n):.2f}%) | R@0.75={tp75_all}/{n} ({pct(tp75_all, n):.2f}%)")
    print(f"CLEAR (Easy) R@0.50={tp50_clear}/{len(clear)} ({pct(tp50_clear, len(clear)):.2f}%) | R@0.75={tp75_clear}/{len(clear)} ({pct(tp75_clear, len(clear)):.2f}%)")
    print(f"If occ/trunc dropped WITHOUT ignore-flag: spurious_FP={spurious_fp}, Precision@0.50={tp50_clear}/{tp50_clear + spurious_fp} ({prec_naïve:.2f}%)")
    print(f"Objects missing occluded/truncated flag in markup: {no_flag_missed}/{n} ({pct(no_flag_missed, n):.2f}%)")


if __name__ == "__main__":
    main()
