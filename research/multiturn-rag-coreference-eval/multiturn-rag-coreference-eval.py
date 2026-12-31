#!/usr/bin/env python3
"""Воспроизводимая оценка многошагового RAG: Raw, Concat и Query Rewrite (без сети)."""
from collections import defaultdict
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "multiturn-rag-coreference-eval.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    later = [r for r in rows if int(r["turn_num"]) >= 2]
    print(f"Total turns: {n} | Turns 2-3: {len(later)}")
    for col, lbl in [("raw_rank", "Raw"), ("concat_rank", "Concat"), ("rewrite_rank", "Query Rewrite")]:
        r5 = sum(1 for r in rows if int(r[col]) <= 5)
        h1 = sum(1 for r in rows if int(r[col]) == 1)
        l5 = sum(1 for r in later if int(r[col]) <= 5)
        print(
            f"{lbl:14s} Recall@5={r5}/{n} ({pct(r5, n):.2f}%) "
            f"Hit@1={h1}/{n} ({pct(h1, n):.2f}%) "
            f"Turns2-3={l5}/{len(later)} ({pct(l5, len(later)):.2f}%)"
        )
    print("\nBy turn:")
    for t in (1, 2, 3):
        sub = [r for r in rows if int(r["turn_num"]) == t]
        nt = len(sub)
        parts = []
        for col, lbl in [("raw_rank", "Raw"), ("concat_rank", "Concat"), ("rewrite_rank", "Rewrite")]:
            r5 = sum(1 for r in sub if int(r[col]) <= 5)
            h1 = sum(1 for r in sub if int(r[col]) == 1)
            parts.append(f"{lbl} R@5={r5}/{nt} ({pct(r5, nt):.2f}%) H@1={h1}/{nt}")
        fa = sum(int(r["answer_faithful_rewrite"]) for r in sub)
        parts.append(f"Faithful={fa}/{nt} ({pct(fa, nt):.2f}%)")
        print(f"Turn {t}: " + " | ".join(parts))

    total_fa = sum(int(r["answer_faithful_rewrite"]) for r in rows)
    by_dlg = defaultdict(list)
    for r in rows:
        by_dlg[r["dialog_id"]].append(int(r["answer_faithful_rewrite"]))
    all_pass = sum(1 for vals in by_dlg.values() if all(v == 1 for v in vals))
    nd = len(by_dlg)
    print(f"\nFaithful answers (Rewrite): {total_fa}/{n} ({pct(total_fa, n):.2f}%)")
    print(f"All-Turns Dialog Pass: {all_pass}/{nd} ({pct(all_pass, nd):.2f}%)")


if __name__ == "__main__":
    main()
