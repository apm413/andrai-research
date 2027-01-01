#!/usr/bin/env python3
"""Воспроизводимый расчёт избыточности кадров и утечки train/val при 1, 5 и 15 FPS (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python video-frame-sampling-fps-redundancy.py video-frame-sampling-fps-redundancy.csv
"""
import csv
import sys


def summarize(label, rows):
    tot_f = sum(int(r["frames_total"]) for r in rows)
    uniq_f = sum(int(r["unique_info_frames"]) for r in rows)
    dup_f = sum(int(r["near_duplicate_frames"]) for r in rows)
    r_leak = sum(int(r["random_split_val_leaked"]) for r in rows)
    g_leak = sum(int(r["group_split_val_leaked"]) for r in rows)
    val_est = round(tot_f * 0.20)
    print(
        f"{label:22s} | frames={tot_f:4d} | unique={uniq_f:4d} ({uniq_f/tot_f*100:5.2f}%) | "
        f"near_dup={dup_f:4d} ({dup_f/tot_f*100:5.2f}%) | "
        f"random_val_leaked={r_leak:3d}/{val_est} ({r_leak/val_est*100:5.2f}%) | "
        f"group_val_leaked={g_leak}/{val_est} ({g_leak/val_est*100:4.2f}%)"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "video-frame-sampling-fps-redundancy.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 27
    print(f"Всего конфигураций (9 клипов × 3 шага FPS): {len(rows)} (условная доля val = 20%)")
    print("\n--- По частоте выборки FPS ---")
    for fps in ("15", "5", "1"):
        summarize(f"FPS={fps}", [r for r in rows if r["fps"] == fps])

    print("\n--- По типу сцены и FPS ---")
    for st in ("static_warehouse", "urban_dashcam", "fast_conveyor"):
        for fps in ("15", "5", "1"):
            summarize(f"{st}@{fps}fps", [r for r in rows if r["scene_type"] == st and r["fps"] == fps])


if __name__ == "__main__":
    main()
