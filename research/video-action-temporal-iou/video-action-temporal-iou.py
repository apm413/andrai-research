#!/usr/bin/env python3
"""Воспроизводимый расчёт временного tIoU по корзинам длительности событий (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "video-action-temporal-iou.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    def show(label, sub):
        n = len(sub)
        avg = sum(float(r["tiou"]) for r in sub) / n
        p50 = sum(int(r["pass_050"]) for r in sub)
        p75 = sum(int(r["pass_075"]) for r in sub)
        print(f"{label:14s} n={n:2d} mean_tIoU={avg:.4f} >=0.50: {p50}/{n} ({pct(p50,n):.2f}%) >=0.75: {p75}/{n} ({pct(p75,n):.2f}%)")

    show("Всего", rows)
    for b in ("long_12_20s", "mid_4_8s", "short_1_5_2_5s"):
        show(b, [r for r in rows if r["duration_bucket"] == b])


if __name__ == "__main__":
    main()
