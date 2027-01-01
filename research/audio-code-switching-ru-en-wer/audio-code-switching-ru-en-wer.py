#!/usr/bin/env python3
"""Воспроизводимый расчёт глобального WER и switch-aware PIER на RU-EN ИТ-звонках (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python audio-code-switching-ru-en-wer.py audio-code-switching-ru-en-wer.csv
"""
import csv
import sys


def report(label, rows):
    n = len(rows)
    ru_w = sum(int(r["ru_words"]) for r in rows)
    en_w = sum(int(r["en_terms"]) for r in rows)
    tot_w = ru_w + en_w
    ru_e = sum(int(r["ru_errors"]) for r in rows)
    en_es = sum(int(r["en_errors_strict"]) for r in rows)
    en_em = sum(int(r["en_errors_semantic"]) for r in rows)

    wer_strict = (ru_e + en_es) / tot_w
    wer_sem = (ru_e + en_em) / tot_w
    ru_wer = ru_e / ru_w if ru_w else 0.0
    pier_strict = en_es / en_w if en_w else 0.0
    pier_sem = en_em / en_w if en_w else 0.0

    utt_en = [r for r in rows if int(r["en_terms"]) > 0]
    bad_strict = sum(1 for r in utt_en if int(r["en_errors_strict"]) > 0)
    bad_sem = sum(1 for r in utt_en if int(r["en_errors_semantic"]) > 0)

    print(
        f"{label} (n={n}, words={tot_w}: ru={ru_w}, en={en_w}) | "
        f"WER_strict={wer_strict*100:.2f}% ({ru_e+en_es}/{tot_w}) | "
        f"WER_semantic={wer_sem*100:.2f}% ({ru_e+en_em}/{tot_w}) | "
        f"RU_WER={ru_wer*100:.2f}% ({ru_e}/{ru_w}) | "
        f"PIER_strict={pier_strict*100:.2f}% ({en_es}/{en_w}) | "
        f"PIER_semantic={pier_sem*100:.2f}% ({en_em}/{en_w}) | "
        f"utt_with_en_err: strict={bad_strict}/{len(utt_en)}, semantic={bad_sem}/{len(utt_en)}"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "audio-code-switching-ru-en-wer.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 30
    for grp in ("monolingual_ru", "mixed_it_terms", "heavy_switch_abbreviations"):
        report(grp, [r for r in rows if r["segment_type"] == grp])
    report("ALL", rows)


if __name__ == "__main__":
    main()
