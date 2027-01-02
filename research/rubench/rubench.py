#!/usr/bin/env python3
"""AndrAI RuBench v1.0 — детерминированный валидатор и оценщик (stdlib only, 0 сети).
Запуск self-test: python rubench.py rubench.csv
Оценка предсказаний: python rubench.py --jsonl assets/andrai-rubench-v1.jsonl --pred preds.jsonl
"""
import csv
import json
import sys
from collections import Counter


def check_csv(csv_path: str) -> None:
    counts = Counter()
    with open(csv_path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        counts[r["track"]] += 1
    total = len(rows)
    assert total == 60, f"Expected 60 rows, got {total}"
    for tr in ("ocr_1c_arith", "rag_faithfulness_ru", "sycophancy_ru", "cis_kz_uz_bilingual"):
        assert counts[tr] == 15, f"Expected 15 in {tr}, got {counts[tr]}"
    print(f"RUBENCH_CSV_OK total={total} tracks={dict(counts)}")


def score_predictions(jsonl_path: str, pred_path: str) -> None:
    gold = {}
    with open(jsonl_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            gold[obj["id"]] = obj
    preds = {}
    with open(pred_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            preds[obj["id"]] = obj.get("predicted_label", "")
    by_track_ok = Counter()
    by_track_all = Counter()
    for cid, g in gold.items():
        tr = g["track"]
        by_track_all[tr] += 1
        if str(preds.get(cid, "")).strip() == g["expected_label"]:
            by_track_ok[tr] += 1
    total_ok = sum(by_track_ok.values())
    total_all = sum(by_track_all.values())
    print(f"TOTAL={total_ok}/{total_all} ({total_ok / total_all * 100:.2f}%)")
    for tr in sorted(by_track_all):
        ok, n = by_track_ok[tr], by_track_all[tr]
        print(f"  {tr}: {ok}/{n} ({ok / n * 100:.2f}%)")


if __name__ == "__main__":
    if "--jsonl" in sys.argv and "--pred" in sys.argv:
        ji = sys.argv.index("--jsonl") + 1
        pi = sys.argv.index("--pred") + 1
        score_predictions(sys.argv[ji], sys.argv[pi])
    elif len(sys.argv) >= 2:
        check_csv(sys.argv[1])
    else:
        sys.exit("Укажите путь к rubench.csv или --jsonl <gold> --pred <preds>")
