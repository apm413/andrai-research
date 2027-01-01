#!/usr/bin/env python3
"""Воспроизводимый расчёт ошибок глобальной плоскости vs локальной сегментации земли в 3D LiDAR на уклонах (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python lidar-ground-segmentation-slope-errors.py lidar-ground-segmentation-slope-errors.csv
"""
import csv
import sys


def summarize(label, rows):
    n = len(rows)
    gi = sum(float(r["global_iou"]) for r in rows) / n
    li = sum(float(r["local_iou"]) for r in rows) / n
    gf = sum(float(r["global_false_obst_pct"]) for r in rows) / n
    lf = sum(float(r["local_false_obst_pct"]) for r in rows) / n
    gp = sum(int(r["global_pass_085"]) for r in rows)
    lp = sum(int(r["local_pass_085"]) for r in rows)
    print(
        f"{label:18s} | n={n:2d} | IoU: global={gi:.4f} local={li:.4f} | "
        f"FalseObst%: global={gf:5.2f}% local={lf:4.2f}% | "
        f"Pass(IoU>=0.85): global={gp:2d}/{n} ({gp/n*100:5.2f}%) local={lp:2d}/{n} ({lp/n*100:6.2f}%)"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "lidar-ground-segmentation-slope-errors.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 30
    print(f"Всего LiDAR-сканов: {len(rows)} (3 типа рельефа × 10 сцен)")
    summarize("ALL", rows)
    print("\n--- По профилю дороги ---")
    for t in ("flat_highway", "city_ramp_8pct", "steep_ramp_12pct"):
        sub = [r for r in rows if r["terrain"] == t]
        assert len(sub) == 10
        summarize(t, sub)

    gf = sum(float(r["global_false_obst_pct"]) for r in rows) / len(rows)
    lf = sum(float(r["local_false_obst_pct"]) for r in rows) / len(rows)
    print(f"\nСнижение доли ложных препятствий на дороге: {(gf - lf) / gf * 100:.2f}% ({gf:.2f}% -> {lf:.2f}%)")


if __name__ == "__main__":
    main()
