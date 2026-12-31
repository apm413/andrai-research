#!/usr/bin/env python3
"""Воспроизводимая оценка пунктуации и регистра (PC) для расшифровок ASR (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def prf(tp, fp, fn):
    p = tp / (tp + fp) if (tp + fp) else 0.0
    r = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * p * r / (p + r)) if (p + r) else 0.0
    return p * 100.0, r * 100.0, f1 * 100.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "asr-punctuation-capitalization-qa.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    punct_classes = ("PERIOD", "COMMA", "QUESTION")
    f1s = []
    sum_tp = sum_fp = sum_fn = 0
    print(f"Positions: {n}")
    for cls in punct_classes:
        tp = sum(1 for r in rows if r["gold_punct"] == cls and r["pred_punct"] == cls)
        fp = sum(1 for r in rows if r["gold_punct"] != cls and r["pred_punct"] == cls)
        fn = sum(1 for r in rows if r["gold_punct"] == cls and r["pred_punct"] != cls)
        sum_tp += tp
        sum_fp += fp
        sum_fn += fn
        p, rec, f1 = prf(tp, fp, fn)
        f1s.append(f1)
        print(f"{cls:9s} TP={tp:2d} FP={fp:2d} FN={fn:2d} | P={p:6.2f}% R={rec:6.2f}% F1={f1:6.2f}%")

    mp, mr, mf = prf(sum_tp, sum_fp, sum_fn)
    macro_f1 = sum(f1s) / len(f1s)
    print(f"MICRO(PC) TP={sum_tp:2d} FP={sum_fp:2d} FN={sum_fn:2d} | P={mp:6.2f}% R={mr:6.2f}% F1={mf:6.2f}%")
    print(f"MACRO-F1 (PERIOD/COMMA/QUESTION): {macro_f1:.2f}%")

    cap_tp = sum(1 for r in rows if int(r["gold_cap"]) == 1 and int(r["pred_cap"]) == 1)
    cap_fp = sum(1 for r in rows if int(r["gold_cap"]) == 0 and int(r["pred_cap"]) == 1)
    cap_fn = sum(1 for r in rows if int(r["gold_cap"]) == 1 and int(r["pred_cap"]) == 0)
    cp, cr, cf = prf(cap_tp, cap_fp, cap_fn)
    print(f"CAPITAL   TP={cap_tp:2d} FP={cap_fp:2d} FN={cap_fn:2d} | P={cp:6.2f}% R={cr:6.2f}% F1={cf:6.2f}%")

    exact_all = sum(1 for r in rows if r["gold_punct"] == r["pred_punct"] and r["gold_cap"] == r["pred_cap"])
    flips = sum(int(r["meaning_flip"]) for r in rows)
    punct_rows = [r for r in rows if r["gold_punct"] in punct_classes]
    flips_q = sum(int(r["meaning_flip"]) for r in rows if r["gold_punct"] == "QUESTION")
    print(f"Joint exact (punct+cap): {exact_all}/{n} ({pct(exact_all, n):.2f}%)")
    print(f"Meaning flips: {flips}/{n} ({pct(flips, n):.2f}%) | of punct-gold={flips}/{len(punct_rows)} ({pct(flips, len(punct_rows)):.2f}%) | on QUESTION={flips_q}/10 ({pct(flips_q, 10):.2f}%)")


if __name__ == "__main__":
    main()
