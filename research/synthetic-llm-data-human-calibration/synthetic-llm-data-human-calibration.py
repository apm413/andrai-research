#!/usr/bin/env python3
"""Воспроизводимый расчёт калибровки синтетических датасетов LLM экспертной выборкой (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python synthetic-llm-data-human-calibration.py synthetic-llm-data-human-calibration.csv
"""
import csv
import sys


def summarize(label, rows):
    n = len(rows)
    tot = sum(int(r["pairs_total"]) for r in rows)
    defects = sum(int(r["true_defect_pairs"]) for r in rows)
    raw_leak = sum(int(r["no_calib_bad_leaked"]) for r in rows)
    rnd_leak = sum(int(r["random_10pct_bad_leaked"]) for r in rows)
    cal_leak = sum(int(r["stratified_calib_bad_leaked"]) for r in rows)
    raw_cov = sum(float(r["rare_case_coverage_raw_pct"]) for r in rows) / n
    cal_cov = sum(float(r["rare_case_coverage_calib_pct"]) for r in rows) / n
    print(
        f"{label:20s} | pairs={tot:4d} | true_defects={defects:3d} ({defects/tot*100:5.2f}%) | "
        f"no_calib_leak={raw_leak:3d} ({raw_leak/tot*100:5.2f}%) | "
        f"rand10_leak={rnd_leak:3d} ({rnd_leak/tot*100:5.2f}%) | "
        f"strat_leak={cal_leak:3d} ({cal_leak/tot*100:5.2f}%) | "
        f"rare_cov={raw_cov:5.2f}% -> {cal_cov:5.2f}%"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "synthetic-llm-data-human-calibration.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 30, f"Ожидалось 30 батчей, получено {len(rows)}"
    print(f"Всего батчей: {len(rows)} (3 семейства задач × 10 батчей по 100 пар)")
    summarize("ALL", rows)
    print("\n--- По семействам задач ---")
    for fam in ("legal_qa_ru", "finance_calc_ru", "support_routing_ru"):
        sub = [r for r in rows if r["task_family"] == fam]
        assert len(sub) == 10
        summarize(fam, sub)

    defects = sum(int(r["true_defect_pairs"]) for r in rows)
    raw_leak = sum(int(r["no_calib_bad_leaked"]) for r in rows)
    rnd_leak = sum(int(r["random_10pct_bad_leaked"]) for r in rows)
    cal_leak = sum(int(r["stratified_calib_bad_leaked"]) for r in rows)
    print(f"\nДоля пойманного скрытого брака (из {defects} дефектов):")
    print(f"  без калибровки (только автосудья): {(defects-raw_leak)/defects*100:.2f}% ({defects-raw_leak}/{defects})")
    print(f"  случайная 10% проверка:            {(defects-rnd_leak)/defects*100:.2f}% ({defects-rnd_leak}/{defects})")
    print(f"  стратифицированная калибровка:     {(defects-cal_leak)/defects*100:.2f}% ({defects-cal_leak}/{defects})")
    print(f"  снижение утечки брака vs без кал.: {(raw_leak-cal_leak)/raw_leak*100:.2f}% (с {raw_leak} до {cal_leak})")


if __name__ == "__main__":
    main()
