#!/usr/bin/env python3
"""Воспроизводимая оценка визуального граундинга VLM (Text-only против Box IoU и Grounded Acc, без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "vlm-bounding-box-grounding-eval.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    for ttype in ("large_isolated", "dense_table_cell", "small_defect_icon"):
        sub = [r for r in rows if r["target_type"] == ttype]
        ns = len(sub)
        txt = sum(int(r["text_answer_correct"]) for r in sub)
        b50 = sum(1 for r in sub if float(r["box_iou"]) >= 0.50)
        b75 = sum(1 for r in sub if float(r["box_iou"]) >= 0.75)
        gr = sum(1 for r in sub if int(r["text_answer_correct"]) == 1 and float(r["box_iou"]) >= 0.50)
        nb = sum(int(r["neighbor_box_hit"]) for r in sub)
        print(
            f"{ttype:18s} n={ns:2d} | text={txt}/{ns} ({pct(txt, ns):.0f}%) "
            f"| IoU>=0.50={b50}/{ns} ({pct(b50, ns):.0f}%) "
            f"| IoU>=0.75={b75}/{ns} ({pct(b75, ns):.0f}%) "
            f"| Grounded={gr}/{ns} ({pct(gr, ns):.0f}%) | neighbor={nb}"
        )
    txt_all = sum(int(r["text_answer_correct"]) for r in rows)
    b50_all = sum(1 for r in rows if float(r["box_iou"]) >= 0.50)
    b75_all = sum(1 for r in rows if float(r["box_iou"]) >= 0.75)
    gr_all = sum(1 for r in rows if int(r["text_answer_correct"]) == 1 and float(r["box_iou"]) >= 0.50)
    nb_all = sum(int(r["neighbor_box_hit"]) for r in rows)
    false_ground = sum(1 for r in rows if int(r["text_answer_correct"]) == 1 and float(r["box_iou"]) < 0.50)
    print("-" * 92)
    print(f"TOTAL Text-only Acc:   {txt_all}/{n} ({pct(txt_all, n):.2f}%)")
    print(f"TOTAL Box Acc@0.50:    {b50_all}/{n} ({pct(b50_all, n):.2f}%)")
    print(f"TOTAL Box Acc@0.75:    {b75_all}/{n} ({pct(b75_all, n):.2f}%)")
    print(f"TOTAL Grounded@0.50:   {gr_all}/{n} ({pct(gr_all, n):.2f}%)")
    print(f"Right text, WRONG box: {false_ground}/{n} ({pct(false_ground, n):.2f}%) | of right text={false_ground}/{txt_all} ({pct(false_ground, txt_all):.2f}%)")
    print(f"Neighbor box misses:   {nb_all}/{n} ({pct(nb_all, n):.2f}%)")


if __name__ == "__main__":
    main()
