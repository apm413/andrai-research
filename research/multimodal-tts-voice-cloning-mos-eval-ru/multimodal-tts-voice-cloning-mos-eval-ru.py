#!/usr/bin/env python3
"""Воспроизводимый расчёт протокола оценки русского TTS (MOS + фонетическая приёмка, 0 сети)."""
import csv
import sys
from collections import defaultdict

def agg(sub, pfx):
    n = len(sub)
    mos_sum = round(sum(float(r[f"{pfx}_mos"]) for r in sub), 3)
    mos_ge4 = sum(1 for r in sub if float(r[f"{pfx}_mos"]) >= 4.0)
    ph_ok = sum(int(r[f"{pfx}_phonetic_ok"]) for r in sub)
    passed = sum(int(r[f"{pfx}_pass"]) for r in sub)
    silent_bad = sum(1 for r in sub if float(r[f"{pfx}_mos"]) >= 4.0 and int(r[f"{pfx}_phonetic_ok"]) == 0)
    return n, round(mos_sum / n, 4), mos_ge4, ph_ok, passed, silent_bad

def main(csv_path: str) -> None:
    with open(csv_path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 60, f"Expected 60 rows, got {len(rows)}"
    by_s = defaultdict(list)
    for r in rows:
        for pfx in ("raw", "tn", "g2p"):
            mos = float(r[f"{pfx}_mos"])
            ok = int(r[f"{pfx}_phonetic_ok"])
            pa = int(r[f"{pfx}_pass"])
            assert pa == (1 if (mos >= 4.0 and ok == 1) else 0), (r["utt_id"], pfx)
        by_s[r["stratum"]].append(r)

    assert set(by_s.keys()) == {"homographs_stress", "numerals_cases_rub", "abbr_prosody_dialog"}
    for k, v in by_s.items():
        assert len(v) == 20, f"{k}: {len(v)}"

    t_r = agg(rows, "raw")
    t_t = agg(rows, "tn")
    t_g = agg(rows, "g2p")
    assert t_r == (60, 3.62, 38, 30, 29, 9), t_r
    assert t_t == (60, 4.06, 45, 47, 45, 0), t_t
    assert t_g == (60, 4.41, 56, 56, 56, 0), t_g

    assert agg(by_s["homographs_stress"], "raw") == (20, 3.65, 13, 9, 8, 5)
    assert agg(by_s["homographs_stress"], "tn") == (20, 3.9, 11, 11, 11, 0)
    assert agg(by_s["homographs_stress"], "g2p") == (20, 4.4, 19, 19, 19, 0)
    assert agg(by_s["numerals_cases_rub"], "raw") == (20, 3.55, 11, 8, 8, 3)
    assert agg(by_s["numerals_cases_rub"], "tn") == (20, 4.15, 17, 18, 17, 0)
    assert agg(by_s["numerals_cases_rub"], "g2p") == (20, 4.42, 19, 19, 19, 0)
    assert agg(by_s["abbr_prosody_dialog"], "raw") == (20, 3.66, 14, 13, 13, 1)
    assert agg(by_s["abbr_prosody_dialog"], "tn") == (20, 4.13, 17, 18, 17, 0)
    assert agg(by_s["abbr_prosody_dialog"], "g2p") == (20, 4.41, 18, 18, 18, 0)

    print("TTS_MOS_AUDIT_OK n=60")
    for name, (n, mean_m, ge4, ok, pa, sb) in [("raw", t_r), ("tn", t_t), ("g2p", t_g)]:
        print(f"  {name}: MOS={mean_m:.2f}, ge4={ge4}/{n}, phonetic_ok={ok}/{n} ({ok/n*100:.2f}%), pass={pa}/{n} ({pa/n*100:.2f}%), silent_defect={sb}")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "assets/multimodal-tts-voice-cloning-mos-eval-ru.csv")
