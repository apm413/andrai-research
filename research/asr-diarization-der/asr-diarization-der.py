#!/usr/bin/env python3
"""Воспроизводимый расчёт WER, DER (FA + Miss + Confusion) и ролевой атрибуции слов (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "asr-diarization-der.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    t_ref = sum(float(r["ref_duration_s"]) for r in rows)
    fa_s = sum(float(r["fa_s"]) for r in rows)
    miss_s = sum(float(r["miss_s"]) for r in rows)
    conf_s = sum(float(r["confusion_s"]) for r in rows)
    ref_words = sum(int(r["ref_words"]) for r in rows)
    word_edits = sum(int(r["word_edits"]) for r in rows)
    swapped_words = sum(int(r["ref_words"]) for r in rows if int(r["speaker_swapped"]) == 1)
    swapped_segs = sum(int(r["speaker_swapped"]) for r in rows)

    der_total = fa_s + miss_s + conf_s
    # При инверсии спикера каждое слово реплики удаляется у истинного говорящего и вставляется другому
    role_edits = word_edits + 2 * swapped_words

    print(f"Реплик: {len(rows)}, эталонная речь: {t_ref:.1f} с, слов: {ref_words}")
    print(f"WER (без учёта ролей):  {word_edits}/{ref_words} ({pct(word_edits, ref_words):.2f}%)")
    print(f"FA (ложная речь):       {fa_s:.1f} с ({pct(fa_s, t_ref):.2f}%)")
    print(f"Miss (пропуск речи):    {miss_s:.1f} с ({pct(miss_s, t_ref):.2f}%)")
    print(f"Confusion (путаница):   {conf_s:.1f} с ({pct(conf_s, t_ref):.2f}%)")
    print(f"DER итоговый:           {der_total:.1f}/{t_ref:.1f} с ({pct(der_total, t_ref):.2f}%)")
    print(f"Инвертированных реплик: {swapped_segs} ({swapped_words} слов)")
    print(f"Role-Attributed WER:    {role_edits}/{ref_words} ({pct(role_edits, ref_words):.2f}%)")


if __name__ == "__main__":
    main()
