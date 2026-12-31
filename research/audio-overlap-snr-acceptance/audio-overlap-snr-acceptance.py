#!/usr/bin/env python3
"""Воспроизводимый расчёт WER, cpWER и прохода приёмки по корзинам SNR (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "audio-overlap-snr-acceptance.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    tot_w = sum(int(r["ref_words"]) for r in rows)
    tot_we = sum(int(r["wer_edits"]) for r in rows)
    tot_ce = sum(int(r["cpwer_edits"]) for r in rows)
    tot_p = sum(int(r["passed"]) for r in rows)
    print(f"Всего сегментов: {len(rows)}, слов: {tot_w}")
    print(f"Общий WER:   {tot_we}/{tot_w} ({pct(tot_we, tot_w):.2f}%)")
    print(f"Общий cpWER: {tot_ce}/{tot_w} ({pct(tot_ce, tot_w):.2f}%)")
    print(f"Принято:     {tot_p}/{len(rows)} ({pct(tot_p, len(rows)):.2f}%)")
    for b in ("high", "mid", "low_overlap"):
        sub = [r for r in rows if r["snr_bucket"] == b]
        w = sum(int(r["ref_words"]) for r in sub)
        we = sum(int(r["wer_edits"]) for r in sub)
        ce = sum(int(r["cpwer_edits"]) for r in sub)
        p = sum(int(r["passed"]) for r in sub)
        print(f"  {b:12s} WER={we}/{w} ({pct(we,w):.2f}%) cpWER={ce}/{w} ({pct(ce,w):.2f}%) pass={p}/{len(sub)} ({pct(p,len(sub)):.2f}%)")


if __name__ == "__main__":
    main()
