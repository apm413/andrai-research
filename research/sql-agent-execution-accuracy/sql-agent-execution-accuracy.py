#!/usr/bin/env python3
"""Воспроизводимый расчёт Exact Match, Execution Accuracy и эффективности SQL-агента (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def build_rows():
    rows = []
    # q-01..q-09: exact_match=1, exec_match=1, valid_sql=1, eff_ok=1 (9 шт.)
    for i in range(1, 10):
        rows.append((f"q-{i:02d}", 1, 1, 1, 1, "none"))
    # q-10..q-13: эквивалентный SQL (CTE/алиас/подзапрос) — exact=0, exec=1, valid=1, eff=1 (4 шт.)
    for i in range(10, 14):
        rows.append((f"q-{i:02d}", 0, 1, 1, 1, "equivalent_plan"))
    # q-14..q-15: эквивалентный результат, но медленный план — exact=0, exec=1, valid=1, eff=0 (2 шт.)
    rows.append(("q-14", 0, 1, 1, 0, "slow_full_scan"))
    rows.append(("q-15", 0, 1, 1, 0, "slow_correlated_subquery"))
    # q-16..q-19: синтаксически валидные SQL, но неверный результат (4 шт.)
    rows.append(("q-16", 0, 0, 1, 1, "null_filter_bug"))
    rows.append(("q-17", 0, 0, 1, 1, "join_row_multiplication"))
    rows.append(("q-18", 0, 0, 1, 1, "inner_vs_left_join"))
    rows.append(("q-19", 0, 0, 1, 1, "count_star_vs_distinct"))
    # q-20: синтаксическая ошибка (1 шт.)
    rows.append(("q-20", 0, 0, 0, 0, "syntax_error"))
    return [
        {
            "query_id": qid,
            "exact_match": str(em),
            "exec_match": str(ex),
            "valid_sql": str(vs),
            "eff_ok": str(ef),
            "error_type": et,
        }
        for qid, em, ex, vs, ef, et in rows
    ]


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--write-csv":
        rows = build_rows()
        with open(sys.argv[2], "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(f"Записано строк: {len(rows)} -> {sys.argv[2]}")
        return

    path = sys.argv[1] if len(sys.argv) > 1 else "sql-agent-execution-accuracy.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    n = len(rows)
    valid = sum(int(r["valid_sql"]) for r in rows)
    exact = sum(int(r["exact_match"]) for r in rows)
    exec_ok = sum(int(r["exec_match"]) for r in rows)
    equiv_false_neg = sum(1 for r in rows if int(r["exact_match"]) == 0 and int(r["exec_match"]) == 1)
    strict_ok = sum(1 for r in rows if int(r["exec_match"]) == 1 and int(r["eff_ok"]) == 1)
    silent_wrong = sum(1 for r in rows if int(r["valid_sql"]) == 1 and int(r["exec_match"]) == 0)

    print(f"SQL-задач: {n}")
    print(f"valid_sql:            {valid}/{n} ({pct(valid, n):.2f}%)")
    print(f"exact_match:          {exact}/{n} ({pct(exact, n):.2f}%)")
    print(f"exec_match (EX):      {exec_ok}/{n} ({pct(exec_ok, n):.2f}%)")
    print(f"Ложноотрицат. EM:     {equiv_false_neg}/{n} ({pct(equiv_false_neg, n):.2f}%)")
    print(f"Тихие неверные SQL:   {silent_wrong}/{n} ({pct(silent_wrong, n):.2f}%)")
    print(f"Strict Prod Pass:     {strict_ok}/{n} ({pct(strict_ok, n):.2f}%)")


if __name__ == "__main__":
    main()
