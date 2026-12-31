#!/usr/bin/env python3
"""Воспроизводимое сравнение CER и Field Exact Match на рукописных полях (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def report(label, rows):
    n = len(rows)
    chars = sum(int(r["ref_chars"]) for r in rows)
    edits = sum(int(r["edit_dist"]) for r in rows)
    em = sum(int(r["exact_match"]) for r in rows)
    crit = sum(int(r["critical_digit_err"]) for r in rows)
    print(
        f"{label:12s} n={n:2d} chars={chars:3d} edits={edits:2d} "
        f"CER={pct(edits, chars):5.2f}% | Field EM={em}/{n} ({pct(em, n):.2f}%) | "
        f"crit_digit={crit}/{n} ({pct(crit, n):.2f}%)"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "ocr-handwriting-cyrillic-cer.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    report("TOTAL", rows)
    print("-" * 82)
    for ft in ("fio_cursive", "date_num", "id_amount"):
        report(ft, [r for r in rows if r["field_type"] == ft])
    numeric = [r for r in rows if r["field_type"] in ("date_num", "id_amount")]
    print("-" * 82)
    report("NUMERIC_ONLY", numeric)


if __name__ == "__main__":
    main()
