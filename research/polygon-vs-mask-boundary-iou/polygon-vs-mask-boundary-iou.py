#!/usr/bin/env python3
"""Воспроизводимый расчёт Mask IoU и Boundary IoU (без сети и внешних пакетов)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "polygon-vs-mask-boundary-iou.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    def show(label, sub):
        n = len(sub)
        mm = sum(float(r["mask_iou"]) for r in sub) / n
        mb = sum(float(r["boundary_iou"]) for r in sub) / n
        pm = sum(int(r["pass_mask_080"]) for r in sub)
        pb = sum(int(r["pass_boundary_070"]) for r in sub)
        print(f"{label:12s} n={n:2d} MaskIoU={mm*100:.2f}% BoundaryIoU={mb*100:.2f}% pass_m080={pm}/{n} ({pct(pm,n):.2f}%) pass_b070={pb}/{n} ({pct(pb,n):.2f}%)")

    show("Всего", rows)
    show("simple", [r for r in rows if r["group"] == "simple"])
    show("thin_defect", [r for r in rows if r["group"] == "thin_defect"])


if __name__ == "__main__":
    main()
