#!/usr/bin/env python3
"""Воспроизводимый расчёт точности многошаговых числовых запросов по таблицам в RAG (допуск ±0,5%, синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python rag-table-multihop-numeric-reasoning.py rag-table-multihop-numeric-reasoning.csv
"""
import csv
import sys


def evaluate(label, rows, col, tol=0.005):
    n = len(rows)
    hits = 0
    ape_sum = 0.0
    for r in rows:
        gold = float(r["gold_value"])
        pred = float(r[col])
        rel_err = abs(pred - gold) / abs(gold)
        ape_sum += rel_err
        if rel_err <= tol + 1e-9:
            hits += 1
    mape = ape_sum / n * 100.0
    print(f"{label:24s} | Acc@0.5%={hits:2d}/{n:2d} ({hits/n*100:6.2f}%) | MAPE={mape:7.2f}%")
    return hits, mape


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "rag-table-multihop-numeric-reasoning.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 30
    print(f"Всего числовых запросов: {len(rows)} (3 страты по 10, допуск ±0,5%)")
    print("\n--- Итоговое сравнение ---")
    h_a, m_a = evaluate("chunk_rag_llm_math", rows, "chunk_llm_pred")
    h_b, m_b = evaluate("schema_cell_code_exec", rows, "schema_exec_pred")
    print(f"Прирост точности: +{h_b - h_a} (+{(h_b - h_a)/len(rows)*100:.2f} п.п.) | Снижение MAPE: -{m_a - m_b:.2f} п.п.")

    print("\n--- Разрез по 3 стратам ---")
    for st in ("single_table_sum", "cross_table_ratio", "unit_scale_mismatch"):
        sub = [r for r in rows if r["stratum"] == st]
        assert len(sub) == 10
        print(f"  [{st}]")
        evaluate("  chunk_rag_llm_math", sub, "chunk_llm_pred")
        evaluate("  schema_cell_code_exec", sub, "schema_exec_pred")


if __name__ == "__main__":
    main()
