#!/usr/bin/env python3
"""Воспроизводимое сравнение BM25, Dense и гибридного RRF (k=60) для RAG (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "rag-hybrid-bm25-dense-ru.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    for col, lbl in [("bm25_rank", "BM25"), ("dense_rank", "Dense"), ("rrf_rank", "RRF hybrid")]:
        r5 = sum(1 for r in rows if int(r[col]) <= 5)
        h1 = sum(1 for r in rows if int(r[col]) == 1)
        rc = sum(1 for r in rows if r["query_type"] == "exact_code" and int(r[col]) <= 5)
        rp = sum(1 for r in rows if r["query_type"] == "paraphrase" and int(r[col]) <= 5)
        print(f"{lbl:11s} Recall@5={r5}/{n} ({pct(r5,n):.2f}%) Hit@1={h1}/{n} ({pct(h1,n):.2f}%) | code={rc}/15 ({pct(rc,15):.2f}%) para={rp}/15 ({pct(rp,15):.2f}%)")


if __name__ == "__main__":
    main()
