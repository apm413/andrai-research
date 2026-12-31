#!/usr/bin/env python3
"""Воспроизводимый геометрический расчёт смещения 3D-бокса при рассинхроне сенсоров (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "radar-lidar-camera-sync-drift.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        v_ms = float(r["speed_kmh"]) / 3.6
        dt = float(r["delay_ms"]) / 1000.0
        dx = v_ms * dt
        length = float(r["length_m"])
        overlap = max(0.0, length - dx)
        iou = overlap / (length + dx)
        r["dx"] = dx
        r["iou"] = iou

    n = len(rows)
    for dms in (50, 100, 150):
        sub = [r for r in rows if int(r["delay_ms"]) == dms]
        p70 = sum(1 for r in sub if r["iou"] >= 0.70)
        p50 = sum(1 for r in sub if r["iou"] >= 0.50)
        mean_iou = sum(r["iou"] for r in sub) / len(sub)
        max_dx = max(r["dx"] for r in sub)
        print(f"delay={dms:3d} ms n={len(sub)} | max_dx={max_dx:.2f} m | mean_IoU={mean_iou:.4f} | >=0.70: {p70}/{len(sub)} ({pct(p70, len(sub)):.2f}%) | >=0.50: {p50}/{len(sub)} ({pct(p50, len(sub)):.2f}%)")

    p70_all = sum(1 for r in rows if r["iou"] >= 0.70)
    p50_all = sum(1 for r in rows if r["iou"] >= 0.50)
    zero_all = sum(1 for r in rows if r["iou"] == 0.0)
    print("-" * 82)
    print(f"TOTAL n={n} | >=0.70: {p70_all}/{n} ({pct(p70_all, n):.2f}%) | >=0.50: {p50_all}/{n} ({pct(p50_all, n):.2f}%) | IoU=0: {zero_all}/{n} ({pct(zero_all, n):.2f}%)")
    print("\nKey points:")
    for cid in ("s02", "s05", "s11", "s12", "s17", "s18", "s23", "s24"):
        r = [x for x in rows if x["case_id"] == cid][0]
        print(f"  {cid} {r['object_type']:10s} L={r['length_m']}m v={r['speed_kmh']}km/h dt={r['delay_ms']}ms -> dx={r['dx']:.2f}m IoU={r['iou']:.4f}")


if __name__ == "__main__":
    main()
