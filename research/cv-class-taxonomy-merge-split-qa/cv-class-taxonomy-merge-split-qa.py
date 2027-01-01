#!/usr/bin/env python3
"""Воспроизводимый аудит миграции таксономии классов CV v1 -> v2 (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python cv-class-taxonomy-merge-split-qa.py cv-class-taxonomy-merge-split-qa.csv
"""
import csv
import sys


def summarize(label, rows):
    n = len(rows)
    ok_naive = sum(1 for r in rows if r["naive_id_map_v2"] == r["true_v2_class"])
    ok_safe = sum(1 for r in rows if r["name_map_plus_split_v2"] == r["true_v2_class"])
    err_naive = n - ok_naive
    print(
        f"{label:18s} (n={n:2d}) | "
        f"naive_id_map={ok_naive}/{n} ({ok_naive/n*100:6.2f}%) | "
        f"errors_naive={err_naive:2d}/{n} ({err_naive/n*100:6.2f}%) | "
        f"safe_migration={ok_safe}/{n} ({ok_safe/n*100:6.2f}%)"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "cv-class-taxonomy-merge-split-qa.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 50
    print(f"Всего аннотаций v1 -> v2: {len(rows)}")
    for mt in ("unchanged", "split_1_to_2", "merge_2_to_1", "id_reindex_shift"):
        summarize(mt, [r for r in rows if r["migration_type"] == mt])
    summarize("ALL", rows)

    relabel_needed = sum(1 for r in rows if r["migration_type"] == "split_1_to_2")
    print(
        f"Требуют ручной переразметки (только split_1_to_2): {relabel_needed}/{len(rows)} "
        f"({relabel_needed/len(rows)*100:.2f}%) — экономия {len(rows)-relabel_needed}/{len(rows)} "
        f"({(len(rows)-relabel_needed)/len(rows)*100:.2f}%) бюджета разметки"
    )
    dropped = sum(1 for r in rows if r["naive_id_map_v2"] == "unmapped_drop")
    silent_wrong = sum(
        1 for r in rows
        if r["naive_id_map_v2"] != r["true_v2_class"] and r["naive_id_map_v2"] != "unmapped_drop"
    )
    print(f"Тихая подмена класса при naive_id_map: {silent_wrong}/50 | Потеря (unmapped_drop): {dropped}/50")


if __name__ == "__main__":
    main()
