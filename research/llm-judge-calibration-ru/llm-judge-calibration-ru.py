#!/usr/bin/env python3
"""Воспроизводимая калибровка LLM-судьи (матрица ошибок, каппа Коэна, Роган — Гладен)."""
import csv
import sys


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "llm-judge-calibration-ru.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    tp = sum(1 for r in rows if r["expert_pass"] == "1" and r["judge_pass"] == "1")
    fn = sum(1 for r in rows if r["expert_pass"] == "1" and r["judge_pass"] == "0")
    fp = sum(1 for r in rows if r["expert_pass"] == "0" and r["judge_pass"] == "1")
    tn = sum(1 for r in rows if r["expert_pass"] == "0" and r["judge_pass"] == "0")
    p_true = (tp + fn) / n
    p_raw = (tp + fp) / n
    q1 = tp / (tp + fn)
    q0 = tn / (tn + fp)
    po = (tp + tn) / n
    pe = p_true * p_raw + (1 - p_true) * (1 - p_raw)
    kappa = (po - pe) / (1 - pe)
    theta = (p_raw + q0 - 1) / (q1 + q0 - 1)
    print(f"n={n} TP={tp} FN={fn} FP={fp} TN={tn}")
    print(f"Эталон экспертов:     {tp+fn}/{n} ({p_true*100:.2f}%)")
    print(f"Сырой LLM-судья:      {tp+fp}/{n} ({p_raw*100:.2f}%)")
    print(f"q1 (sens): {q1*100:.2f}% | q0 (spec): {q0*100:.2f}%")
    print(f"Accuracy: {po*100:.2f}% | Cohen kappa: {kappa:.4f}")
    print(f"Роган — Гладен (θ):   {theta*100:.2f}%")


if __name__ == "__main__":
    main()
