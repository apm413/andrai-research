#!/usr/bin/env python3
"""Воспроизводимый расчёт компромисса MRR@5 и задержки p95 для cross-encoder реранкера (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python rag-reranker-cross-encoder-latency.py rag-reranker-cross-encoder-latency.csv
"""
import csv
import math
import sys


SLA_MS = 150


def mrr_at_k(ranks, k=5):
    return sum((1.0 / r if 1 <= r <= k else 0.0) for r in ranks) / len(ranks)


def percentile(values, p):
    s = sorted(values)
    idx = max(0, math.ceil(p / 100.0 * len(s)) - 1)
    return s[idx]


def report_group(label, rows):
    n = len(rows)
    print(f"\n=== {label} (n={n}) ===")
    for name, rcol, lcol in (
        ("bi_only", "rank_bi_only", "lat_bi_ms"),
        ("rerank_top10", "rank_rerank_top10", "lat_top10_ms"),
        ("rerank_top50", "rank_rerank_top50", "lat_top50_ms"),
    ):
        ranks = [int(r[rcol]) for r in rows]
        lats = [int(r[lcol]) for r in rows]
        hit1 = sum(1 for r in ranks if r == 1)
        hit5 = sum(1 for r in ranks if 1 <= r <= 5)
        mrr5 = mrr_at_k(ranks, 5)
        mean_l = sum(lats) / n
        p50 = percentile(lats, 50)
        p95 = percentile(lats, 95)
        sla_ok = sum(1 for x in lats if x <= SLA_MS)
        print(
            f"  {name:12s} | MRR@5={mrr5:.4f} | Hit@1={hit1}/{n} ({hit1/n*100:.2f}%) | "
            f"Hit@5={hit5}/{n} ({hit5/n*100:.2f}%) | mean={mean_l:.1f}ms | p50={p50}ms | p95={p95}ms | "
            f"SLA<={SLA_MS}ms: {sla_ok}/{n} ({sla_ok/n*100:.2f}%)"
        )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "rag-reranker-cross-encoder-latency.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 40
    print(f"Всего запросов: {len(rows)} (SLA: <= {SLA_MS} мс)")
    report_group("simple_lexical", [r for r in rows if r["query_type"] == "simple_lexical"])
    report_group("hard_paraphrase", [r for r in rows if r["query_type"] == "hard_paraphrase"])
    report_group("ALL", rows)


if __name__ == "__main__":
    main()
