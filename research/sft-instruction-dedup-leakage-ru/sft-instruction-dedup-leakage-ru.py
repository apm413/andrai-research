#!/usr/bin/env python3
"""Воспроизводимый аудит утечки train/test и дедупликации SFT-датасета (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "sft-instruction-dedup-leakage-ru.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    clean = [r for r in rows if r["leak_type"] == "clean"]
    leaked = [r for r in rows if r["leak_type"] != "clean"]
    raw_ok = sum(int(r["model_pass_raw"]) for r in rows)
    clean_ok = sum(int(r["model_pass_raw"]) for r in clean)
    print(f"Total test items: {n} | Clean: {len(clean)} | Leaked: {len(leaked)} ({pct(len(leaked), n):.2f}%)")
    print(f"Reported accuracy WITH leakage: {raw_ok}/{n} ({pct(raw_ok, n):.2f}%)")
    print(f"Honest accuracy on CLEAN slice: {clean_ok}/{len(clean)} ({pct(clean_ok, len(clean)):.2f}%)")
    print(f"Inflation from leakage: +{pct(raw_ok, n) - pct(clean_ok, len(clean)):.2f} pp")
    print("-" * 78)
    for col, lbl in [
        ("exact_hash_caught", "SHA-256 exact"),
        ("minhash_caught", "MinHash near-dup"),
        ("semantic_caught", "Semantic check"),
    ]:
        c = sum(int(r[col]) for r in leaked)
        print(f"{lbl:18s} caught {c:2d}/{len(leaked)} ({pct(c, len(leaked)):5.2f}%) of leaked items")


if __name__ == "__main__":
    main()
