#!/usr/bin/env python3
"""Воспроизводимый расчёт приёмки речевых датасетов (152-ФЗ, SNR, дубли).
Запуск: python audio-speech-dataset-collection-consent-152fz.py audio-speech-dataset-collection-consent-152fz.csv
"""
import csv
import sys
from collections import defaultdict


def main(csv_path: str) -> None:
    by_mode = defaultdict(list)
    with open(csv_path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            by_mode[row["mode"]].append({
                "domain": row["domain"],
                "consent_ok": int(row["consent_ok"]),
                "snr_db": float(row["snr_db"]),
                "is_dup": int(row["is_dup"]),
                "meta_complete": int(row["meta_complete"]),
                "accepted": int(row["accepted"]),
            })

    for mode in ("no_gate", "full_gate"):
        rows = by_mode[mode]
        n = len(rows)
        acc = sum(r["accepted"] for r in rows)
        no_consent = sum(1 for r in rows if r["consent_ok"] == 0)
        low_snr = sum(1 for r in rows if r["snr_db"] < 15.0)
        dups = sum(1 for r in rows if r["is_dup"] == 1)
        bad_meta = sum(1 for r in rows if r["meta_complete"] == 0)
        avg_snr = sum(r["snr_db"] for r in rows) / n
        print(f"MODE={mode} n={n} accepted={acc} ({acc / n * 100:.2f}%)")
        print(f"  no_consent={no_consent} low_snr={low_snr} dups={dups} bad_meta={bad_meta} avg_snr={avg_snr:.2f} dB")
        for dom in ("call_center", "meeting", "voice_bot"):
            drows = [r for r in rows if r["domain"] == dom]
            dacc = sum(r["accepted"] for r in drows)
            print(f"  domain={dom}: {dacc}/{len(drows)} ({dacc / len(drows) * 100:.2f}%)")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Укажите путь к CSV")
    main(sys.argv[1])
