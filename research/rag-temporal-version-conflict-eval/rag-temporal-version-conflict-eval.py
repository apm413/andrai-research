#!/usr/bin/env python3
"""Воспроизводимый расчёт конфликта старой и новой редакции регламента в корпоративном RAG (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python rag-temporal-version-conflict-eval.py rag-temporal-version-conflict-eval.csv
"""
import csv
import sys
from collections import Counter


def summarize_mode(label, rows, col):
    n = len(rows)
    counts = Counter(r[col] for r in rows)
    ok = counts["correct_active"]
    stale = counts["stale_answer"]
    blended = counts["blended_hallucination"]
    abstain = counts["safe_abstain"]
    err = stale + blended
    print(
        f"{label:22s} | correct={ok:2d}/{n} ({ok/n*100:5.2f}%) | "
        f"stale={stale:2d}/{n} ({stale/n*100:5.2f}%) | "
        f"blended={blended:2d}/{n} ({blended/n*100:5.2f}%) | "
        f"errors={err:2d}/{n} ({err/n*100:5.2f}%) | "
        f"abstain={abstain:2d}/{n} ({abstain/n*100:5.2f}%)"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "rag-temporal-version-conflict-eval.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 36, f"Ожидалось 36 запросов, получено {len(rows)}"
    total_chunks = sum(int(r["top5_legacy_chunks"]) + int(r["top5_active_chunks"]) for r in rows)
    legacy_chunks = sum(int(r["top5_legacy_chunks"]) for r in rows)
    active_chunks = sum(int(r["top5_active_chunks"]) for r in rows)
    assert total_chunks == 180

    has_legacy = sum(1 for r in rows if int(r["top5_legacy_chunks"]) > 0)
    mixed = sum(1 for r in rows if int(r["top5_legacy_chunks"]) > 0 and int(r["top5_active_chunks"]) > 0)
    only_legacy = sum(1 for r in rows if int(r["top5_legacy_chunks"]) == 5)

    print(f"Всего запросов: {len(rows)} | Чанков в топ-5: {total_chunks}")
    print(f"Архивные чанки: {legacy_chunks}/{total_chunks} ({legacy_chunks/total_chunks*100:.2f}%) | "
          f"Действующие: {active_chunks}/{total_chunks} ({active_chunks/total_chunks*100:.2f}%)")
    print(f"Запросов с архивом (legacy > 0): {has_legacy}/36 ({has_legacy/36*100:.2f}%) | "
          f"Смешение редакций: {mixed}/36 ({mixed/36*100:.2f}%) | "
          f"Полное вытеснение (5/0): {only_legacy}/36 ({only_legacy/36*100:.2f}%)")

    print("\n--- Сравнение режимов поиска и фильтрации ---")
    summarize_mode("naive_rag", rows, "naive_rag_outcome")
    summarize_mode("metadata_filter", rows, "metadata_filter_outcome")
    summarize_mode("version_aware_rerank", rows, "version_aware_rerank_outcome")

    print("\n--- Срез по доменам (naive_rag) ---")
    for dom in ("hr_travel_policy", "infosec_access", "procurement_limits"):
        sub = [r for r in rows if r["domain"] == dom]
        assert len(sub) == 12
        summarize_mode(dom, sub, "naive_rag_outcome")


if __name__ == "__main__":
    main()
