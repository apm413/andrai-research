#!/usr/bin/env python3
"""Воспроизводимый расчёт экономии бюджета разметки при Active Learning (без сети)."""
import csv
import sys


def first_reaching(rows, col, target=0.85):
    for r in rows:
        if float(r[col]) >= target:
            return int(r["labeled_total"]), int(r["batch"])
    return None, None


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "active-learning-sampling-budget.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    target = 0.85
    results = {}
    for col, lbl in [("f1_random", "Random"), ("f1_uncertainty", "Uncertainty"), ("f1_hybrid", "Hybrid AL")]:
        n_req, b_req = first_reaching(rows, col, target)
        final_f1 = float(rows[-1][col])
        results[col] = n_req
        print(f"{lbl:12s} target F1>={target:.2f} at {n_req:4d} labels (batch {b_req:2d}) | F1@2000={final_f1:.4f}")
    base = results["f1_random"]
    for col, lbl in [("f1_uncertainty", "Uncertainty"), ("f1_hybrid", "Hybrid AL")]:
        saved = base - results[col]
        pct_saved = 100.0 * saved / base
        print(f"Savings vs Random ({lbl}): {saved} labels ({pct_saved:.2f}%)")


if __name__ == "__main__":
    main()
