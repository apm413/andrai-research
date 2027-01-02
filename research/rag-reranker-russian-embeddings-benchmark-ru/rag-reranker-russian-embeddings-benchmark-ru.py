#!/usr/bin/env python3
"""Воспроизводимый расчёт протокола RAG (BM25 vs Dense vs Гибрид RRF + реранкер, 0 сети)."""
import csv
import sys
from collections import defaultdict

def agg(sub, pfx):
    n = len(sub)
    hits = sum(int(r[f"{pfx}_hit5"]) for r in sub)
    rr_sum = round(sum(float(r[f"{pfx}_rr5"]) for r in sub), 4)
    return n, hits, rr_sum, round(rr_sum / n, 4)

def main(csv_path: str) -> None:
    with open(csv_path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 60, f"Expected 60 rows, got {len(rows)}"
    by_s = defaultdict(list)
    for r in rows:
        for pfx in ("bm25", "dense", "hybrid"):
            rk = int(r[f"{pfx}_rank"])
            h = int(r[f"{pfx}_hit5"])
            rr = float(r[f"{pfx}_rr5"])
            assert h == (1 if 1 <= rk <= 5 else 0), (r["query_id"], pfx)
            exp_rr = round(1.0 / rk, 4) if 1 <= rk <= 5 else 0.0
            assert abs(rr - exp_rr) < 1e-6, (r["query_id"], pfx, rr, exp_rr)
        by_s[r["stratum"]].append(r)

    assert set(by_s.keys()) == {"morph_inflection", "abbr_gost_1c", "negation_clause"}
    for k, v in by_s.items():
        assert len(v) == 20, f"{k}: {len(v)}"

    t_b = agg(rows, "bm25")
    t_d = agg(rows, "dense")
    t_h = agg(rows, "hybrid")
    assert t_b == (60, 36, 26.1, 0.435), t_b
    assert t_d == (60, 45, 34.8, 0.58), t_d
    assert t_h == (60, 57, 51.6, 0.86), t_h

    assert agg(by_s["morph_inflection"], "bm25") == (20, 14, 10.5, 0.525)
    assert agg(by_s["morph_inflection"], "dense") == (20, 18, 15.5, 0.775)
    assert agg(by_s["morph_inflection"], "hybrid") == (20, 20, 19.0, 0.95)
    assert agg(by_s["abbr_gost_1c"], "bm25") == (20, 13, 10.4, 0.52)
    assert agg(by_s["abbr_gost_1c"], "dense") == (20, 13, 9.4, 0.47)
    assert agg(by_s["abbr_gost_1c"], "hybrid") == (20, 19, 17.2, 0.86)
    assert agg(by_s["negation_clause"], "bm25") == (20, 9, 5.2, 0.26)
    assert agg(by_s["negation_clause"], "dense") == (20, 14, 9.9, 0.495)
    assert agg(by_s["negation_clause"], "hybrid") == (20, 18, 15.4, 0.77)

    print("RAG_RERANKER_AUDIT_OK n=60")
    for name, (n, h, s, mrr) in [("bm25", t_b), ("dense", t_d), ("hybrid", t_h)]:
        print(f"  {name}: Recall@5={h}/{n} ({h/n*100:.2f}%), sum_RR={s:.2f}, MRR@5={mrr:.4f}")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "assets/rag-reranker-russian-embeddings-benchmark-ru.csv")
