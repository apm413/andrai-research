#!/usr/bin/env python3
"""Воспроизводимая оценка детекции пустот (OOS) и привязки ценников на полке (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "shelf-out-of-stock-detection-qa.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    tp = sum(1 for r in rows if r["gold_oos"] == "1" and r["pred_oos"] == "1")
    fp = sum(1 for r in rows if r["gold_oos"] == "0" and r["pred_oos"] == "1")
    fn = sum(1 for r in rows if r["gold_oos"] == "1" and r["pred_oos"] == "0")
    tn = sum(1 for r in rows if r["gold_oos"] == "0" and r["pred_oos"] == "0")
    p = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * p * rec / (p + rec)) if (p + rec) else 0.0
    acc = (tp + tn) / n
    e2e_oos = sum(1 for r in rows if r["gold_oos"] == "1" and r["pred_oos"] == "1" and r["price_tag_matched"] == "1")
    fp_occ = sum(1 for r in rows if r["gold_oos"] == "0" and r["pred_oos"] == "1" and r["occlusion_flag"] == "1")
    fn_occ = sum(1 for r in rows if r["gold_oos"] == "1" and r["pred_oos"] == "0" and r["occlusion_flag"] == "1")
    tag_ok = sum(1 for r in rows if r["price_tag_matched"] == "1")
    gold_oos_n = tp + fn
    print(f"Slots: {n} (in_stock={tn+fp}, gold_OOS={gold_oos_n})")
    print(f"TP={tp} FP={fp} FN={fn} TN={tn} | Accuracy={acc*100:.2f}%")
    print(f"OOS Precision={tp}/{tp+fp} ({p*100:.2f}%) | Recall={tp}/{gold_oos_n} ({rec*100:.2f}%) | F1={f1*100:.2f}%")
    print(f"Actionable OOS (OOS + price tag matched): {e2e_oos}/{gold_oos_n} ({pct(e2e_oos, gold_oos_n):.2f}%)")
    print(f"Price tag linked overall: {tag_ok}/{n} ({pct(tag_ok, n):.2f}%)")
    print(f"Occlusion-driven FP={fp_occ}/{fp} ({pct(fp_occ, fp):.2f}%) | Occlusion-driven FN={fn_occ}/{fn} ({pct(fn_occ, fn):.2f}%)")


if __name__ == "__main__":
    main()
