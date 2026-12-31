#!/usr/bin/env python3
"""Воспроизводимое сравнение фиксированного, с overlap и структурного чанкинга RAG (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "rag-chunking-overlap-table-split.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    for col, lbl in [
        ("fixed_no_overlap_hit", "Fixed (no ovlp)"),
        ("fixed_overlap_hit", "Fixed (+overlap)"),
        ("structural_hit", "Structural"),
    ]:
        tot = sum(int(r[col]) for r in rows)
        p = sum(int(r[col]) for r in rows if r["block_type"] == "prose_clause")
        t = sum(int(r[col]) for r in rows if r["block_type"] == "table_row")
        e = sum(int(r[col]) for r in rows if r["block_type"] == "exception_footnote")
        print(
            f"{lbl:17s} ALL={tot:2d}/{n} ({pct(tot, n):5.2f}%) | "
            f"prose={p}/10 ({pct(p, 10):.0f}%) | table={t}/10 ({pct(t, 10):.0f}%) | exc={e}/10 ({pct(e, 10):.0f}%)"
        )
    hdr_lost = sum(int(r["table_header_lost_fixed"]) for r in rows if r["block_type"] == "table_row")
    print(f"Table rows losing header in fixed chunking: {hdr_lost}/10 ({pct(hdr_lost, 10):.2f}%)")


if __name__ == "__main__":
    main()
