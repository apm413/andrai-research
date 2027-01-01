#!/usr/bin/env python3
"""Воспроизводимый расчёт Exact Match (EM), Execution Accuracy (EX) и EX_strict для Text-to-SQL (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python rag-sql-text2sql-execution-accuracy.py rag-sql-text2sql-execution-accuracy.csv
"""
import csv
import sys


def summarize(label, rows):
    n = len(rows)
    em = sum(int(r["exact_match"]) for r in rows)
    ex = sum(int(r["exec_accuracy"]) for r in rows)
    st = sum(int(r["strict_business_ok"]) for r in rows)
    false_neg_em = sum(1 for r in rows if r["exact_match"] == "0" and r["strict_business_ok"] == "1")
    false_pos_ex = sum(1 for r in rows if r["exec_accuracy"] == "1" and r["strict_business_ok"] == "0")
    print(
        f"{label:20s} | n={n:2d} | EM={em:2d}/{n} ({em/n*100:5.2f}%) | "
        f"EX={ex:2d}/{n} ({ex/n*100:5.2f}%) | EX_strict={st:2d}/{n} ({st/n*100:5.2f}%) | "
        f"FN_EM={false_neg_em:2d} | FP_EX={false_pos_ex:2d}"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "rag-sql-text2sql-execution-accuracy.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 40
    print(f"Всего запросов Text-to-SQL: {len(rows)} (4 категории × 10 запросов)")
    summarize("ALL", rows)
    print("\n--- По категориям сложности ---")
    for cat in ("simple_filter", "join_alias", "window_cte", "business_null_edge"):
        sub = [r for r in rows if r["category"] == cat]
        assert len(sub) == 10
        summarize(cat, sub)


if __name__ == "__main__":
    main()
