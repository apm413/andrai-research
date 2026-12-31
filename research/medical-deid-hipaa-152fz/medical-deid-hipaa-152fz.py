#!/usr/bin/env python3
"""Воспроизводимый аудит обезличивания клинических текстов (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "medical-deid-hipaa-152fz.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    tp = sum(int(r["tp"]) for r in rows)
    fn = sum(int(r["fn_missed"]) for r in rows)
    fp = sum(int(r["fp_overmasked"]) for r in rows)
    by_doc = {}
    for r in rows:
        by_doc[r["card_id"]] = by_doc.get(r["card_id"], 0) + int(r["fn_missed"])
    clean = sum(1 for v in by_doc.values() if v == 0)
    print(f"Карт: {len(by_doc)}, сущностей: {tp+fn}, TP={tp} FN={fn} FP={fp}")
    print(f"Precision: {tp}/{tp+fp} ({pct(tp,tp+fp):.2f}%)")
    print(f"Recall:    {tp}/{tp+fn} ({pct(tp,tp+fn):.2f}%)")
    print(f"Clean:     {clean}/{len(by_doc)} ({pct(clean,len(by_doc)):.2f}%) | Leak: {len(by_doc)-clean}/{len(by_doc)} ({pct(len(by_doc)-clean,len(by_doc)):.2f}%)")
    for c in ("MED_RECORD_ID", "PATIENT_STAFF_FIO", "DATES_AGE_89", "CLINIC_WARD_QUASI"):
        sub = [r for r in rows if r["category"] == c]
        ct = sum(int(r["tp"]) for r in sub)
        cf = sum(int(r["fn_missed"]) for r in sub)
        cp = sum(int(r["fp_overmasked"]) for r in sub)
        print(f"  {c:18s} TP={ct} FN={cf} FP={cp} Recall={pct(ct,ct+cf):.2f}%")


if __name__ == "__main__":
    main()
