#!/usr/bin/env python3
"""Воспроизводимый расчёт сегментации земли и редких препятствий в LiDAR (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "pointcloud-ground-segmentation-qa.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    def show(lbl, sub):
        n = len(sub)
        oa = sum(float(r["overall_acc"]) for r in sub) / n
        gi = sum(float(r["ground_iou"]) for r in sub) / n
        oi = sum(float(r["obstacle_iou"]) for r in sub) / n
        ok = sum(int(r["ground_merge_free"]) for r in sub)
        print(f"{lbl:8s} n={n:2d} OA={oa*100:.2f}% GroundIoU={gi*100:.2f}% ObsIoU={oi*100:.2f}% Clean={ok}/{n} ({pct(ok,n):.2f}%)")

    show("Всего", rows)
    show("0_30m", [r for r in rows if r["distance_zone"] == "0_30m"])
    show("30_60m", [r for r in rows if r["distance_zone"] == "30_60m"])


if __name__ == "__main__":
    main()
