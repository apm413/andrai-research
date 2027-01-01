#!/usr/bin/env python3
"""Воспроизводимый расчёт влияния DICOM windowing (WL/WW) на межэкспертный Dice и ошибку площади (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python medical-dicom-windowing-annotation-qa.py medical-dicom-windowing-annotation-qa.csv
"""
import csv
import sys


def summarize(label, rows):
    n = len(rows)
    d8 = sum(float(r["dice_8bit_png"]) for r in rows) / n
    df = sum(float(r["dice_free_window"]) for r in rows) / n
    dp = sum(float(r["dice_locked_preset"]) for r in rows) / n
    e8 = sum(float(r["area_err_8bit_pct"]) for r in rows) / n
    ef = sum(float(r["area_err_free_pct"]) for r in rows) / n
    ep = sum(float(r["area_err_preset_pct"]) for r in rows) / n
    print(
        f"{label:15s} | n={n:2d} | Dice: 8bit={d8:.4f} | free={df:.4f} | preset={dp:.4f} | "
        f"AreaErr%: 8bit={e8:5.2f}% | free={ef:5.2f}% | preset={ep:4.2f}%"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "medical-dicom-windowing-annotation-qa.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 30
    print(f"Всего срезов КТ-фантома: {len(rows)} (3 типа тканей × 10 срезов)")
    summarize("ALL", rows)
    print("\n--- По типам тканей ---")
    for t in ("lung_nodule", "liver_lesion", "bone_cortical"):
        sub = [r for r in rows if r["tissue"] == t]
        assert len(sub) == 10
        summarize(t, sub)

    e8 = sum(float(r["area_err_8bit_pct"]) for r in rows) / len(rows)
    ep = sum(float(r["area_err_preset_pct"]) for r in rows) / len(rows)
    d8 = sum(float(r["dice_8bit_png"]) for r in rows) / len(rows)
    dp = sum(float(r["dice_locked_preset"]) for r in rows) / len(rows)
    print(f"\nПрирост Dice (locked_preset vs 8-bit PNG): +{dp - d8:.4f} ({d8:.2f} -> {dp:.2f})")
    print(f"Снижение ошибки площади: {(e8 - ep) / e8 * 100:.2f}% ({e8:.2f}% -> {ep:.2f}%)")


if __name__ == "__main__":
    main()
