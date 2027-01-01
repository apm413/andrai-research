#!/usr/bin/env python3
"""Воспроизводимая сверка точности диагностики причин ошибок RAG/LLM: общая оценка 1-5 против раздельного аудита по источникам (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python russian-llm-rag-independent-evaluation-guide.py russian-llm-rag-independent-evaluation-guide.csv
"""
import csv
import sys


def score(label, rows, col):
    n = len(rows)
    ok = sum(1 for r in rows if r[col] == r["gold_root_cause"])
    print(f"{label:28s} | {ok:2d}/{n:2d} ({ok/n*100:6.2f}%)")
    return ok


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "russian-llm-rag-independent-evaluation-guide.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 40
    print(f"Всего проверочных запросов: {len(rows)} (4 сценария по 10)")
    print("\n--- Итоговая точность диагностики корневой причины (Root-Cause Accuracy) ---")
    ok_a = score("overall_score_only", rows, "overall_score_pred")
    ok_b = score("decomposed_grounded_audit", rows, "decomposed_audit_pred")
    print(f"Прирост точности: +{ok_b - ok_a} запросов (+{(ok_b - ok_a)/len(rows)*100:.2f} п.п.)")

    print("\n--- Разрез по 4 сценариям ---")
    for sc in ("factual_supported", "retrieval_miss", "generation_hallucination", "unanswerable_should_abstain"):
        sub = [r for r in rows if r["scenario"] == sc]
        assert len(sub) == 10
        print(f"  [{sc}]")
        score("  overall_score_only", sub, "overall_score_pred")
        score("  decomposed_grounded_audit", sub, "decomposed_audit_pred")


if __name__ == "__main__":
    main()
