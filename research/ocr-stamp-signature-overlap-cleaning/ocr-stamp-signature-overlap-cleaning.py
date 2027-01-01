#!/usr/bin/env python3
"""Воспроизводимый расчёт CER и Field EM на реквизитах под печатью и подписью (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python ocr-stamp-signature-overlap-cleaning.py ocr-stamp-signature-overlap-cleaning.csv
"""
import csv
import sys


def report(label, rows):
    n = len(rows)
    chars = sum(int(r["total_chars"]) for r in rows)
    raw_ed = sum(int(r["raw_ocr_edits"]) for r in rows)
    flt_ed = sum(int(r["filtered_ocr_edits"]) for r in rows)
    raw_em = sum(int(r["raw_ocr_em"]) for r in rows)
    flt_em = sum(int(r["filtered_ocr_em"]) for r in rows)
    unr = sum(int(r["human_marked_unreadable"]) for r in rows)
    print(
        f"{label:20s} (n={n:2d}, chars={chars:3d}) | "
        f"CER: raw={raw_ed/chars*100:5.2f}% ({raw_ed}/{chars}), flt={flt_ed/chars*100:5.2f}% ({flt_ed}/{chars}) | "
        f"EM: raw={raw_em:2d}/{n} ({raw_em/n*100:6.2f}%), flt={flt_em:2d}/{n} ({flt_em/n*100:6.2f}%) | "
        f"unreadable={unr}/{n}"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "ocr-stamp-signature-overlap-cleaning.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 30
    for grp in ("clean_print", "blue_stamp_overlap", "stamp_and_signature"):
        report(grp, [r for r in rows if r["overlap_type"] == grp])
    report("ALL", rows)


if __name__ == "__main__":
    main()
