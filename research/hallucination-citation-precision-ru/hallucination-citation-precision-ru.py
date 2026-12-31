#!/usr/bin/env python3
"""Воспроизводимая оценка точности и полноты цитирования в ответах LLM (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "hallucination-citation-precision-ru.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    cited = [r for r in rows if int(r["has_citation"]) == 1]
    existing = [r for r in cited if int(r["citation_exists"]) == 1]
    supported = [r for r in rows if int(r["citation_supports_claim"]) == 1]
    wrong_clause = [r for r in rows if int(r["wrong_clause_or_year"]) == 1]
    fake_id = [r for r in rows if r["error_type"] == "fake_id"]
    uncited = [r for r in rows if int(r["has_citation"]) == 0]
    print(f"Total claims: {n}")
    print(f"Citation Coverage (has link): {len(cited)}/{n} ({pct(len(cited), n):.2f}%)")
    print(f"Link-Exists Validity:         {len(existing)}/{len(cited)} ({pct(len(existing), len(cited)):.2f}%)")
    print(f"Citation Precision (ALCE):    {len(supported)}/{len(cited)} ({pct(len(supported), len(cited)):.2f}%)")
    print(f"Citation Recall (ALCE):       {len(supported)}/{n} ({pct(len(supported), n):.2f}%)")
    print(f"Wrong clause/version (valid): {len(wrong_clause)}/{n} ({pct(len(wrong_clause), n):.2f}%) | of cited={len(wrong_clause)}/{len(cited)} ({pct(len(wrong_clause), len(cited)):.2f}%)")
    print(f"Fake / broken doc IDs:        {len(fake_id)}/{n} ({pct(len(fake_id), n):.2f}%)")
    print(f"Uncited claims:               {len(uncited)}/{n} ({pct(len(uncited), n):.2f}%)")


if __name__ == "__main__":
    main()
