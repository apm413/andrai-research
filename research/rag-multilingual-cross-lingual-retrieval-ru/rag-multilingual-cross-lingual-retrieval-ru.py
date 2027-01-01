#!/usr/bin/env python3
"""Воспроизводимый расчёт Recall@5, Top-1 и MRR@5 для кросс-языкового поиска в RAG (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python rag-multilingual-cross-lingual-retrieval-ru.py rag-multilingual-cross-lingual-retrieval-ru.csv
"""
import csv
import sys


def compute_metrics(rows, col, k=5):
    n = len(rows)
    assert n > 0
    hits = 0
    top1 = 0
    rr_sum = 0.0
    for r in rows:
        rank = int(r[col])
        assert rank >= 0 and rank <= k, f"Invalid rank {rank} in {r['query_id']}.{col}"
        if 1 <= rank <= k:
            hits += 1
            rr_sum += 1.0 / rank
            if rank == 1:
                top1 += 1
    recall = hits / n
    hit1 = top1 / n
    mrr = rr_sum / n
    assert 0.0 <= recall <= 1.0
    assert 0.0 <= hit1 <= 1.0
    assert 0.0 <= mrr <= 1.0
    return hits, top1, n, recall, hit1, mrr


def print_row(label, rows, col):
    hits, top1, n, recall, hit1, mrr = compute_metrics(rows, col, k=5)
    print(
        f"{label:20s} | Recall@5={hits:2d}/{n:2d} ({recall*100:6.2f}%) "
        f"| Top-1={top1:2d}/{n:2d} ({hit1*100:6.2f}%) | MRR@5={mrr:.4f}"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "rag-multilingual-cross-lingual-retrieval-ru.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 30
    print(f"Всего запросов: {len(rows)} (3 страты по 10)")
    print("\n--- Итоговое сравнение контуров поиска ---")
    for label, col in (
        ("mono_en_dense", "mono_en_rank"),
        ("mt_query_en_dense", "mt_en_rank"),
        ("multi_hybrid", "multi_hybrid_rank"),
    ):
        print_row(label, rows, col)

    print("\n--- Разрез по стратам запросов ---")
    for st in ("pure_ru_concept", "translit_jargon_ru", "mixed_ru_code_id"):
        sub = [r for r in rows if r["stratum"] == st]
        assert len(sub) == 10
        print(f"  [{st}]")
        for label, col in (
            ("  mono_en_dense", "mono_en_rank"),
            ("  mt_query_en_dense", "mt_en_rank"),
            ("  multi_hybrid", "multi_hybrid_rank"),
        ):
            print_row(label, sub, col)

    print("\n--- Распределение меток failure_mode ---")
    counts = {}
    for r in rows:
        fm = r["failure_mode"]
        counts[fm] = counts.get(fm, 0) + 1
    for fm, cnt in sorted(counts.items(), key=lambda x: (-x[1], x[0])):
        print(f"  {fm}: {cnt}/{len(rows)} ({cnt/len(rows)*100:.2f}%)")


if __name__ == "__main__":
    main()
