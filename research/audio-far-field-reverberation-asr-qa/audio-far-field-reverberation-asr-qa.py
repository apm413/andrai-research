#!/usr/bin/env python3
"""Воспроизводимый расчёт WER и доли сбойных реплик для микрофонов дальнего поля в переговорных (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python audio-far-field-reverberation-asr-qa.py audio-far-field-reverberation-asr-qa.csv
"""
import csv
import sys


def summarize(label, rows):
    n = len(rows)
    w = sum(int(r["words"]) for r in rows)
    he = sum(int(r["headset_wer_err"]) for r in rows)
    fe = sum(int(r["farfield_wer_err"]) for r in rows)
    hf = sum(int(r["headset_failed"]) for r in rows)
    ff = sum(int(r["farfield_failed"]) for r in rows)
    ov = sum(int(r["farfield_overlap_loss"]) for r in rows)
    print(
        f"{label:18s} | n={n:2d} | words={w:3d} | "
        f"headset_WER={he:3d}/{w} ({he/w*100:5.2f}%) fail={hf:2d}/{n} ({hf/n*100:5.2f}%) | "
        f"farfield_WER={fe:3d}/{w} ({fe/w*100:5.2f}%) fail={ff:2d}/{n} ({ff/n*100:5.2f}%) | "
        f"overlap_loss={ov:2d}/{n} ({ov/n*100:5.2f}%)"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "audio-far-field-reverberation-asr-qa.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 30
    print(f"Всего реплик: {len(rows)} (3 типа переговорных × 10 реплик)")
    summarize("ALL", rows)
    print("\n--- По типу микрофона / переговорной ---")
    for mt in ("speakerphone_3m", "table_mic_5m", "ceiling_array"):
        sub = [r for r in rows if r["mic_type"] == mt]
        assert len(sub) == 10
        summarize(mt, sub)


if __name__ == "__main__":
    main()
