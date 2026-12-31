#!/usr/bin/env python3
"""Воспроизводимое сравнение Micro-F1, Weighted-F1 и Macro-F1 на несбалансированных тикетах (без сети)."""
import csv
import sys


def prf(tp, fp, fn):
    p = tp / (tp + fp) if (tp + fp) else 0.0
    r = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * p * r / (p + r)) if (p + r) else 0.0
    return p * 100.0, r * 100.0, f1 * 100.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "multilabel-macro-micro-imbalance.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    classes = ("billing_mass", "tech_bug", "fraud_critical")
    sum_tp = sum_fp = sum_fn = 0
    f1s = []
    weighted_sum = 0.0
    print(f"Total tickets: {n}")
    for cls in classes:
        support = sum(1 for r in rows if r["gold_label"] == cls)
        tp = sum(1 for r in rows if r["gold_label"] == cls and r["pred_label"] == cls)
        fp = sum(1 for r in rows if r["gold_label"] != cls and r["pred_label"] == cls)
        fn = sum(1 for r in rows if r["gold_label"] == cls and r["pred_label"] != cls)
        sum_tp += tp
        sum_fp += fp
        sum_fn += fn
        p, rec, f1 = prf(tp, fp, fn)
        f1s.append(f1)
        weighted_sum += f1 * support
        print(f"{cls:15s} n={support:2d} ({100.0*support/n:4.1f}%) TP={tp:2d} FP={fp:2d} FN={fn:2d} | P={p:6.2f}% R={rec:6.2f}% F1={f1:6.2f}%")

    _, _, micro_f1 = prf(sum_tp, sum_fp, sum_fn)
    macro_f1 = sum(f1s) / len(f1s)
    weighted_f1 = weighted_sum / n
    print("-" * 82)
    print(f"MICRO-F1 (== Accuracy): {micro_f1:.2f}% ({sum_tp}/{n})")
    print(f"WEIGHTED-F1:            {weighted_f1:.2f}%")
    print(f"MACRO-F1:               {macro_f1:.2f}%")
    print(f"Gap Micro - Macro:      {micro_f1 - macro_f1:.2f} pp")


if __name__ == "__main__":
    main()
