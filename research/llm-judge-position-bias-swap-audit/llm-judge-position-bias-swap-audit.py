#!/usr/bin/env python3
"""Воспроизводимый аудит позиционного смещения (Position A / B) LLM-судьи при перестановке пар A/B против B/A (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python llm-judge-position-bias-swap-audit.py llm-judge-position-bias-swap-audit.csv
"""
import csv
import sys


def slot_of(model_pick, reversed_order=False):
    if model_pick == "tie":
        return "tie"
    if not reversed_order:
        return "A" if model_pick == "X" else "B"
    return "A" if model_pick == "Y" else "B"


def swap_decision(fwd, rev):
    return fwd if fwd == rev else "tie"


def evaluate_protocol(label, rows, preds):
    n = len(rows)
    exact = sum(1 for r, p in zip(rows, preds) if p == r["gold_label"])
    win_x = sum(1 for p in preds if p == "X")
    win_y = sum(1 for p in preds if p == "Y")
    ties = sum(1 for p in preds if p == "tie")
    print(
        f"{label:26s} | Exact={exact:2d}/{n:2d} ({exact/n*100:6.2f}%) "
        f"| X={win_x:2d} ({win_x/n*100:5.2f}%) "
        f"| Y={win_y:2d} ({win_y/n*100:5.2f}%) "
        f"| tie={ties:2d} ({ties/n*100:5.2f}%)"
    )


def summarize_flips(label, rows):
    n = len(rows)
    cons = sum(1 for r in rows if r["forward_pick"] == r["reversed_pick"])
    primacy = sum(
        1
        for r in rows
        if slot_of(r["forward_pick"], False) == "A"
        and slot_of(r["reversed_pick"], True) == "A"
    )
    recency = sum(
        1
        for r in rows
        if slot_of(r["forward_pick"], False) == "B"
        and slot_of(r["reversed_pick"], True) == "B"
    )
    other_flip = n - cons - primacy - recency
    print(
        f"{label:22s} | Consistent={cons:2d}/{n:2d} ({cons/n*100:6.2f}%) "
        f"| Flip_A->A={primacy:2d}/{n:2d} ({primacy/n*100:5.2f}%) "
        f"| Flip_B->B={recency:2d}/{n:2d} ({recency/n*100:5.2f}%) "
        f"| Other={other_flip:2d}"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "llm-judge-position-bias-swap-audit.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    n = len(rows)
    assert n == 36
    fwd_preds = [r["forward_pick"] for r in rows]
    rev_preds = [r["reversed_pick"] for r in rows]
    swap_preds = [swap_decision(r["forward_pick"], r["reversed_pick"]) for r in rows]

    print(f"Всего пар: {n} (3 страты по 12)")
    print("\n--- Сравнение протоколов оценки (истинный баланс X=12, Y=12, tie=12) ---")
    evaluate_protocol("single_pass_forward", rows, fwd_preds)
    evaluate_protocol("single_pass_reversed", rows, rev_preds)
    evaluate_protocol("swap_consistent_debiased", rows, swap_preds)

    print("\n--- Согласованность и позиционные флипы ---")
    summarize_flips("ALL (36 pairs)", rows)
    for st in ("clear_winner", "near_tie_stylistic", "true_tie_equivalent"):
        sub = [r for r in rows if r["stratum"] == st]
        assert len(sub) == 12
        summarize_flips(f"  {st}", sub)

    # Ложная дельта побед X - Y
    dx_fwd = sum(1 for p in fwd_preds if p == "X") - sum(1 for p in fwd_preds if p == "Y")
    dx_rev = sum(1 for p in rev_preds if p == "X") - sum(1 for p in rev_preds if p == "Y")
    dx_swap = sum(1 for p in swap_preds if p == "X") - sum(1 for p in swap_preds if p == "Y")
    print(f"\n--- Искусственный перевес X - Y (истинный = 0) ---")
    print(f"  single_pass_forward:      {dx_fwd:+d} ({dx_fwd/n*100:+.2f} п.п.)")
    print(f"  single_pass_reversed:     {dx_rev:+d} ({dx_rev/n*100:+.2f} п.п.)")
    print(f"  swap_consistent_debiased: {dx_swap:+d} ({dx_swap/n*100:+.2f} п.п.)")

    # Иллюзия X - Y в true_tie + near_tie (истинный баланс X=6, Y=6, tie=12)
    hard = [r for r in rows if r["stratum"] != "clear_winner"]
    h_fwd = [r["forward_pick"] for r in hard]
    h_rev = [r["reversed_pick"] for r in hard]
    h_swap = [swap_decision(r["forward_pick"], r["reversed_pick"]) for r in hard]
    print("\n--- Сложная подвыборка (near_tie + true_tie, 24 пары) ---")
    evaluate_protocol("  single_pass_forward", hard, h_fwd)
    evaluate_protocol("  single_pass_reversed", hard, h_rev)
    evaluate_protocol("  swap_consistent_debiased", hard, h_swap)


if __name__ == "__main__":
    main()
