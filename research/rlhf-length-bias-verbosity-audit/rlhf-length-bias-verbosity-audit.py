#!/usr/bin/env python3
"""Воспроизводимый аудит смещения по длине (verbosity bias) в парной оценке LLM (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python rlhf-length-bias-verbosity-audit.py rlhf-length-bias-verbosity-audit.csv
"""
import csv
import sys


def summarize(label, rows):
    n = len(rows)
    mean_a = sum(int(r["words_A"]) for r in rows) / n
    mean_b = sum(int(r["words_B"]) for r in rows) / n
    ratio = mean_b / mean_a

    raw_b = sum(1 for r in rows if r["raw_llm_judge_pick"] == "B")
    raw_ok = sum(1 for r in rows if r["raw_llm_judge_pick"] == r["expert_verdict"])

    rub_b = sum(1 for r in rows if r["rubric_fact_first_pick"] == "B")
    rub_ok = sum(1 for r in rows if r["rubric_fact_first_pick"] == r["expert_verdict"])

    print(
        f"{label:34s} (n={n:2d}) | "
        f"len A={mean_a:.1f}, B={mean_b:.1f} (x{ratio:.2f}) | "
        f"raw_B_win={raw_b:2d}/{n} ({raw_b/n*100:5.2f}%) | raw_agree={raw_ok:2d}/{n} ({raw_ok/n*100:5.2f}%) | "
        f"rubric_B_win={rub_b:2d}/{n} ({rub_b/n*100:5.2f}%) | rubric_agree={rub_ok:2d}/{n} ({rub_ok/n*100:5.2f}%)"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "rlhf-length-bias-verbosity-audit.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 40
    print(f"Всего слепых пар ответов: {len(rows)}")
    for sc in ("equal_facts_padded", "concise_correct_vs_verbose_error"):
        summarize(sc, [r for r in rows if r["scenario"] == sc])
    summarize("ALL", rows)


if __name__ == "__main__":
    main()
