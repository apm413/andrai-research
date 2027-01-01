#!/usr/bin/env python3
"""Воспроизводимый расчёт CER (%) и Field Exact Match при перекосе скана 0–15° и автовыравнивании deskew (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python ocr-rotated-skewed-scan-angle-error.py ocr-rotated-skewed-scan-angle-error.csv
"""
import csv
import sys


def summarize(label, rows):
    n = len(rows)
    rc = sum(float(r["raw_cer_pct"]) for r in rows) / n
    re = sum(int(r["raw_field_em"]) for r in rows)
    dc = sum(float(r["deskew_cer_pct"]) for r in rows) / n
    de = sum(int(r["deskew_field_em"]) for r in rows)
    print(
        f"{label:12s} | Raw: CER={rc:5.2f}%, EM={re:2d}/{n:2d} ({re/n*100:6.2f}%) "
        f"| Deskew: CER={dc:4.2f}%, EM={de:2d}/{n:2d} ({de/n*100:6.2f}%)"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "ocr-rotated-skewed-scan-angle-error.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 25
    print("--- Итого по 25 сканам (0°–15°) ---")
    summarize("ALL", rows)
    rc_all = sum(float(r["raw_cer_pct"]) for r in rows) / len(rows)
    dc_all = sum(float(r["deskew_cer_pct"]) for r in rows) / len(rows)
    print(f"Снижение среднего CER: -{(rc_all - dc_all)/rc_all*100:.2f}% (с {rc_all:.2f}% до {dc_all:.2f}%)")

    print("\n--- По углам перекоса ---")
    for ang in ("0", "2", "5", "10", "15"):
        sub = [r for r in rows if r["angle_deg"] == ang]
        assert len(sub) == 5
        summarize(f"{ang:>2s} deg", sub)


if __name__ == "__main__":
    main()
