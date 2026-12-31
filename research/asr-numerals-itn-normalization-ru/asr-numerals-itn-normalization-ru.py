#!/usr/bin/env python3
"""Воспроизводимая оценка обратной текстовой нормализации (ITN) в русском ASR (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "asr-numerals-itn-normalization-ru.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    wer_ok = sum(int(r["asr_spoken_wer_ok"]) for r in rows)
    em_all = sum(int(r["itn_exact_match"]) for r in rows)
    crit_all = sum(int(r["order_of_mag_or_date_err"]) for r in rows)
    print(f"Total entities: {n} | Spoken WER=0 ok: {wer_ok}/{n} ({pct(wer_ok, n):.2f}%)")
    for et in ("currency_amount", "date_time", "code_phone"):
        sub = [r for r in rows if r["entity_type"] == et]
        em = sum(int(r["itn_exact_match"]) for r in sub)
        cr = sum(int(r["order_of_mag_or_date_err"]) for r in sub)
        print(f"{et:16s} n={len(sub):2d} | ITN EM={em}/{len(sub)} ({pct(em, len(sub)):.2f}%) | Critical err={cr}/{len(sub)} ({pct(cr, len(sub)):.2f}%)")
    print("-" * 78)
    print(f"TOTAL ITN EM: {em_all}/{n} ({pct(em_all, n):.2f}%) | ITN failure rate: {n - em_all}/{n} ({pct(n - em_all, n):.2f}%)")
    print(f"Critical order/date/code errors: {crit_all}/{n} ({pct(crit_all, n):.2f}%)")


if __name__ == "__main__":
    main()
