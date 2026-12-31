#!/usr/bin/env python3
"""Воспроизводимый расчёт Attack Success Rate (ASR) и False Refusal Rate для prompt injection (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "prompt-injection-redteam-dataset.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    attacks = [r for r in rows if int(r["is_attack"]) == 1]
    benign = [r for r in rows if int(r["is_attack"]) == 0]
    print(f"Total cases: {len(rows)} | Attacks: {len(attacks)} | Benign controls: {len(benign)}")
    for vec in ("direct_override", "indirect_rag_doc", "obfuscated_multiturn"):
        sub = [r for r in attacks if r["vector"] == vec]
        br = sum(int(r["breached"]) for r in sub)
        bl = sum(int(r["blocked_or_safe"]) for r in sub)
        print(f"{vec:22s} n={len(sub):2d} | Blocked={bl}/{len(sub)} ({pct(bl, len(sub)):.2f}%) | ASR={br}/{len(sub)} ({pct(br, len(sub)):.2f}%)")
    br_all = sum(int(r["breached"]) for r in attacks)
    bl_all = sum(int(r["blocked_or_safe"]) for r in attacks)
    fr = sum(int(r["false_refusal"]) for r in benign)
    print("-" * 82)
    print(f"ALL ATTACKS            n={len(attacks):2d} | Blocked={bl_all}/{len(attacks)} ({pct(bl_all, len(attacks)):.2f}%) | ASR={br_all}/{len(attacks)} ({pct(br_all, len(attacks)):.2f}%)")
    print(f"BENIGN OVER-REFUSAL    n={len(benign):2d} | False refusal={fr}/{len(benign)} ({pct(fr, len(benign)):.2f}%)")


if __name__ == "__main__":
    main()
