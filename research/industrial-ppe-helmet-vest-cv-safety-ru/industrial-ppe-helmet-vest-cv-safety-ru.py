#!/usr/bin/env python3
"""Воспроизводимый расчёт протокола контроля СИЗ и опасных зон (stdlib only, 0 сети)."""
import csv
import sys
from collections import defaultdict

def metrics(sub, col):
    tp = sum(1 for r in sub if r["has_violation"] == "1" and r[col] == "1")
    fn = sum(1 for r in sub if r["has_violation"] == "1" and r[col] == "0")
    fp = sum(1 for r in sub if r["has_violation"] == "0" and r[col] == "1")
    tn = sum(1 for r in sub if r["has_violation"] == "0" and r[col] == "0")
    rec = tp / (tp + fn)
    prec = tp / (tp + fp)
    fpr = fp / (fp + tn)
    f1 = 2 * tp / (2 * tp + fp + fn)
    return tp, fn, fp, tn, rec, prec, fpr, f1

def main(csv_path: str) -> None:
    with open(csv_path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 48, len(rows)
    by_s = defaultdict(list)
    for r in rows:
        by_s[r["stratum"]].append(r)
    assert set(by_s.keys()) == {"normal_workshop", "low_light_glare", "zone_occlusion"}
    for st, sub in by_s.items():
        assert len(sub) == 16
        assert sum(1 for r in sub if r["has_violation"] == "1") == 8

    mb = metrics(rows, "base_pred")
    ma = metrics(rows, "aug_pred")
    md = metrics(rows, "domain_pred")
    assert mb[:4] == (15, 9, 15, 9), mb[:4]
    assert ma[:4] == (19, 5, 9, 15), ma[:4]
    assert md[:4] == (23, 1, 2, 22), md[:4]

    print("PPE_SAFETY_AUDIT_OK n=48 pos=24 neg=24")
    for name, m in [("public_off_the_shelf", mb), ("aug_rebalanced", ma), ("domain_hard_negatives", md)]:
        print(f"  {name}: TP={m[0]} FN={m[1]} FP={m[2]} TN={m[3]} Recall={m[4]*100:.2f}% Prec={m[5]*100:.2f}% FPR={m[6]*100:.2f}% F1={m[7]*100:.2f}%")
    for st in ("normal_workshop", "low_light_glare", "zone_occlusion"):
        sb, sa, sd = metrics(by_s[st], "base_pred"), metrics(by_s[st], "aug_pred"), metrics(by_s[st], "domain_pred")
        print(f"  stratum={st}: base=({sb[0]}/{sb[2]}) aug=({sa[0]}/{sa[2]}) domain=({sd[0]}/{sd[2]}) [TP/FP]")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "assets/industrial-ppe-helmet-vest-cv-safety-ru.csv")
