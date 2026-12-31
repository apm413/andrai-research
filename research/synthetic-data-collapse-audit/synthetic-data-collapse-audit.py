#!/usr/bin/env python3
"""Воспроизводимый аудит синтетического SFT-датасета на повторы и утечку (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "synthetic-data-collapse-audit.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    for col, lbl in [
        ("schema_ok", "schema_ok"),
        ("near_duplicate", "near_duplicate"),
        ("test_leakage", "test_leakage"),
        ("unverified_claim", "unverified_claim"),
        ("tail_case", "tail_case"),
        ("clean_retained", "clean_retained"),
    ]:
        s = sum(int(r[col]) for r in rows)
        print(f"{lbl:18s} {s}/{n} ({pct(s, n):.2f}%)")


if __name__ == "__main__":
    main()
