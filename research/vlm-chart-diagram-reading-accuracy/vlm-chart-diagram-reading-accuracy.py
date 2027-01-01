#!/usr/bin/env python3
"""Воспроизводимый расчёт Relaxed Accuracy (±5%, по методологии ChartQA) и средней относительной ошибки MAPE при чтении графиков VLM (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python vlm-chart-diagram-reading-accuracy.py vlm-chart-diagram-reading-accuracy.csv
"""
import csv
import sys


def evaluate(label, rows, col, tol=0.05):
    n = len(rows)
    hits = 0
    ape_sum = 0.0
    for r in rows:
        gold = float(r["gold_value"])
        pred = float(r[col])
        rel_err = abs(pred - gold) / gold
        ape_sum += rel_err
        if rel_err <= tol + 1e-9:
            hits += 1
    mape = ape_sum / n * 100.0
    print(f"{label:24s} | RA@5%={hits:2d}/{n:2d} ({hits/n*100:6.2f}%) | MAPE={mape:6.2f}%")
    return hits, mape


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "vlm-chart-diagram-reading-accuracy.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 30
    print(f"Всего графиков/вопросов: {len(rows)} (3 страты по 10, допуск ChartQA ±5%)")
    print("\n--- Итоговое сравнение ---")
    h_a, m_a = evaluate("raw_vlm_no_table", rows, "raw_vlm_pred")
    h_b, m_b = evaluate("vlm_plus_axis_ocr_table", rows, "table_guided_pred")
    print(f"Прирост RA@5%: +{h_b - h_a} (+{(h_b - h_a)/len(rows)*100:.2f} п.п.) | Снижение MAPE: -{m_a - m_b:.2f} п.п.")

    print("\n--- Разрез по 3 стратам ---")
    for st in ("labeled_bar_value", "unlabeled_axis_interp", "legend_color_swap"):
        sub = [r for r in rows if r["stratum"] == st]
        assert len(sub) == 10
        print(f"  [{st}]")
        evaluate("  raw_vlm_no_table", sub, "raw_vlm_pred")
        evaluate("  vlm_plus_axis_ocr_table", sub, "table_guided_pred")


if __name__ == "__main__":
    main()
