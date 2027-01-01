#!/usr/bin/env python3
"""Воспроизводимый расчёт длины шлейфа (ghost points) и 3D IoU при накоплении сканов LiDAR 10 Гц.

Синтетический учебный протокол (Python 3.8+, без сторонних библиотек):
    python lidar-dynamic-ghost-points-filtering.py lidar-dynamic-ghost-points-filtering.csv
"""
import csv
import sys


DT_SEC = 0.1  # 10 Гц LiDAR
IOU_PASS = 0.70


def summarize(label, rows):
    n = len(rows)
    trails = [(float(r["speed_kmh"]) / 3.6) * (int(r["sweeps"]) - 1) * DT_SEC for r in rows]
    stretches = [(float(r["car_len_m"]) + t) / float(r["car_len_m"]) for r, t in zip(rows, trails)]
    ghosts = [float(r["ghost_points_ratio"]) for r in rows]
    raw_iou = [float(r["raw_box_iou"]) for r in rows]
    flt_iou = [float(r["dynamic_filtered_iou"]) for r in rows]

    raw_pass = sum(1 for x in raw_iou if x >= IOU_PASS)
    flt_pass = sum(1 for x in flt_iou if x >= IOU_PASS)
    print(
        f"{label:14s} (n={n:2d}) | "
        f"mean_trail={sum(trails)/n:5.2f}m | max_trail={max(trails):5.2f}m | "
        f"stretch=x{sum(stretches)/n:.2f} | ghost={sum(ghosts)/n*100:5.2f}% | "
        f"IoU: raw={sum(raw_iou)/n:.4f}, flt={sum(flt_iou)/n:.4f} | "
        f"IoU>=0.70: raw={raw_pass:2d}/{n} ({raw_pass/n*100:6.2f}%), flt={flt_pass:2d}/{n} ({flt_pass/n*100:6.2f}%)"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "lidar-dynamic-ghost-points-filtering.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 30
    print(f"Всего сцен LiDAR: {len(rows)} (частота сканов 10 Гц, dt={DT_SEC} c, порог 3D IoU >= {IOU_PASS:.2f})")
    for band in ("static_parked", "urban_traffic", "highway_speed"):
        summarize(band, [r for r in rows if r["speed_band"] == band])
    summarize("ALL", rows)

    s24 = next(r for r in rows if r["scene_id"] == "s24")
    t24 = (float(s24["speed_kmh"]) / 3.6) * (int(s24["sweeps"]) - 1) * DT_SEC
    print(f"Пример s24 (90 км/ч, 10 сканов): шлейф={t24:.2f} м при длине авто {s24['car_len_m']} м, raw_IoU={s24['raw_box_iou']}, flt_IoU={s24['dynamic_filtered_iou']}")


if __name__ == "__main__":
    main()
