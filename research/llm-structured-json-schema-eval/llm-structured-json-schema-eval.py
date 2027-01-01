#!/usr/bin/env python3
"""Воспроизводимый расчёт 3 уровней валидации JSON-ответов LLM (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python llm-structured-json-schema-eval.py llm-structured-json-schema-eval.csv
"""
import csv
import sys
from collections import Counter


def summarize(label, rows):
    n = len(rows)
    p = sum(int(r["json_parse_ok"]) for r in rows)
    s = sum(int(r["schema_type_ok"]) for r in rows)
    f = sum(int(r["semantic_fact_ok"]) for r in rows)
    false_green = s - f
    print(
        f"{label:20s} (n={n:2d}) | "
        f"JSON_parse={p:2d}/{n} ({p/n*100:6.2f}%) | "
        f"Schema_type={s:2d}/{n} ({s/n*100:6.2f}%) | "
        f"Semantic_fact={f:2d}/{n} ({f/n*100:6.2f}%) | "
        f"Silent_bad_in_valid_schema={false_green}/{s} ({(false_green/s*100 if s else 0):.2f}%)"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "llm-structured-json-schema-eval.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 40
    print(f"Всего JSON-ответов LLM: {len(rows)}")
    for mode in ("prompt_only", "constrained_schema"):
        summarize(mode, [r for r in rows if r["mode"] == mode])
    summarize("ALL", rows)

    print("\nКатегории ошибок (ALL):")
    cnt = Counter(r["error_category"] for r in rows if r["error_category"] != "none")
    for k, v in cnt.most_common():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
