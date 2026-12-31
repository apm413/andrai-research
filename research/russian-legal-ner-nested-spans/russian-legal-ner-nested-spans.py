#!/usr/bin/env python3
"""Воспроизводимый расчёт потерь при экспорте вложенной NER-разметки в один слой BIO (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "russian-legal-ner-nested-spans.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    tot = sum(int(r["ref_total"]) for r in rows)
    l1 = sum(int(r["ref_l1"]) for r in rows)
    nest = sum(int(r["ref_nested"]) for r in rows)
    kept = sum(int(r["bio_kept"]) for r in rows)
    ln = sum(int(r["bio_lost_nested"]) for r in rows)
    lb = sum(int(r["bio_lost_boundary"]) for r in rows)
    bio_clean = sum(1 for r in rows if int(r["bio_lost_nested"]) + int(r["bio_lost_boundary"]) == 0)
    span_clean = sum(int(r["span_jsonl_clean"]) for r in rows)

    print(f"Пунктов: {len(rows)}, сущностей: {tot} (L1={l1}, вложенных={nest})")
    print(f"BIO сохранено:        {kept}/{tot} ({pct(kept, tot):.2f}%)")
    print(f"BIO потеряно:         {ln+lb}/{tot} ({pct(ln+lb, tot):.2f}%) -> nested={ln}, boundary={lb}")
    print(f"Пунктов без потерь BIO:   {bio_clean}/{len(rows)} ({pct(bio_clean, len(rows)):.2f}%)")
    print(f"Пунктов без потерь JSONL: {span_clean}/{len(rows)} ({pct(span_clean, len(rows)):.2f}%)")


if __name__ == "__main__":
    main()
