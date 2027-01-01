#!/usr/bin/env python3
"""Точный геометрический расчёт поперечного смещения (м) и пиксельного сдвига проекции 3D->2D при угловом дрейфе экстринсиков LiDAR–камера (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python lidar-camera-extrinsic-calibration-drift.py lidar-camera-extrinsic-calibration-drift.csv
"""
import csv
import math
import sys

FOCAL_PX = 1000.0
LIMIT_M = 0.25


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "lidar-camera-extrinsic-calibration-drift.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 20
    passed = 0
    for r in rows:
        dist_m = float(r["distance_m"])
        ang_deg = float(r["drift_deg"])
        lat_csv = float(r["lateral_err_m"])
        px_csv = float(r["proj_shift_px"])
        lat_calc = dist_m * math.tan(math.radians(ang_deg))
        px_calc = FOCAL_PX * math.tan(math.radians(ang_deg))
        assert abs(lat_calc - lat_csv) < 0.002, f"lat mismatch {r}"
        assert abs(px_calc - px_csv) < 0.1, f"px mismatch {r}"
        ok = 1 if lat_calc <= LIMIT_M + 1e-9 else 0
        assert ok == int(r["pass_025m"])
        passed += ok

    print(f"Всего сценариев: {len(rows)} (4 угла × 5 дальностей, порог ≤ {LIMIT_M:.2f} м, f={FOCAL_PX:.0f} px)")
    print(f"Проходят порог ≤ 0,25 м: {passed}/{len(rows)} ({passed/len(rows)*100:.2f}%)")
    print(f"Нарушают порог > 0,25 м: {len(rows)-passed}/{len(rows)} ({(len(rows)-passed)/len(rows)*100:.2f}%)")

    print("\n--- Сводка по углу дрейфа ---")
    for ang in (0.2, 0.5, 1.0, 1.5):
        sub = [r for r in rows if abs(float(r["drift_deg"]) - ang) < 1e-6]
        px = float(sub[0]["proj_shift_px"])
        p_ok = sum(int(r["pass_025m"]) for r in sub)
        max_lat = max(float(r["lateral_err_m"]) for r in sub)
        lat_10 = float([r for r in sub if float(r["distance_m"]) == 10.0][0]["lateral_err_m"])
        print(f"  Δθ={ang:3.1f}° | dx={px:5.2f} px | err@10m={lat_10:.4f} м | err@50m={max_lat:.4f} м | pass={p_ok}/{len(sub)} ({p_ok/len(sub)*100:6.2f}%)")


if __name__ == "__main__":
    main()
