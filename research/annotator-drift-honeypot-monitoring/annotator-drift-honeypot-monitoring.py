#!/usr/bin/env python3
"""Воспроизводимый расчёт мониторинга дрейфа разметчиков (honeypots, синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python annotator-drift-honeypot-monitoring.py annotator-drift-honeypot-monitoring.csv
"""
import csv
import sys


THRESHOLD = 0.85


def summarize(label, rows):
    n = len(rows)
    s_acc = [int(r["static_hp_5pct_correct"]) / int(r["static_hp_5pct_total"]) for r in rows]
    r_acc = [int(r["rotated_hp_10pct_correct"]) / int(r["rotated_hp_10pct_total"]) for r in rows]
    b_acc = [float(r["blind_audit_accuracy"]) for r in rows]

    mean_s = sum(s_acc) / n
    mean_r = sum(r_acc) / n
    mean_b = sum(b_acc) / n

    mae_s = sum(abs(s - b) for s, b in zip(s_acc, b_acc)) / n
    mae_r = sum(abs(r - b) for r, b in zip(r_acc, b_acc)) / n

    degraded = [i for i, b in enumerate(b_acc) if b < THRESHOLD]
    clean = [i for i, b in enumerate(b_acc) if b >= THRESHOLD]

    s_caught = sum(1 for i in degraded if s_acc[i] < THRESHOLD)
    r_caught = sum(1 for i in degraded if r_acc[i] < THRESHOLD)

    s_fp = sum(1 for i in clean if s_acc[i] < THRESHOLD)
    r_fp = sum(1 for i in clean if r_acc[i] < THRESHOLD)

    print(
        f"{label} (n={n}) | "
        f"static_5%={mean_s*100:.2f}% | rotated_10%={mean_r*100:.2f}% | blind={mean_b*100:.2f}% | "
        f"gap_static={((mean_s-mean_b)*100):+.2f}pp | gap_rot={((mean_r-mean_b)*100):+.2f}pp | "
        f"MAE_static={mae_s*100:.2f}pp | MAE_rot={mae_r*100:.2f}pp | "
        f"caught_deg: static={s_caught}/{len(degraded)}, rot={r_caught}/{len(degraded)} | "
        f"false_alarms: static={s_fp}/{len(clean)}, rot={r_fp}/{len(clean)}"
    )
    return len(degraded), s_caught, r_caught, len(clean), s_fp, r_fp


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "annotator-drift-honeypot-monitoring.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 36
    total_items = sum(int(r["total_items"]) for r in rows)
    print(f"Всего батчей: {len(rows)} ({total_items} заданий), порог тревоги: < {THRESHOLD*100:.0f}%")

    for ann in ("A1_stable", "A2_fatigue_drift", "A3_honeypot_memorizer"):
        sub = [r for r in rows if r["annotator"] == ann]
        summarize(ann, sub)

    deg, sc, rc, cln, sfp, rfp = summarize("ALL", rows)
    print(
        f"ИТОГО деградировавших батчей: {deg}/36 | "
        f"Полнота детекции дрейфа: static={sc/deg*100:.2f}% ({sc}/{deg}), rot={rc/deg*100:.2f}% ({rc}/{deg}) | "
        f"Ложные тревоги на чистых: static={sfp/cln*100:.2f}% ({sfp}/{cln}), rot={rfp/cln*100:.2f}% ({rfp}/{cln})"
    )

    # Показать первые батчи срабатывания для A2 и A3
    for ann in ("A2_fatigue_drift", "A3_honeypot_memorizer"):
        sub = [r for r in rows if r["annotator"] == ann]
        first_deg = next(int(r["batch_num"]) for r in sub if float(r["blind_audit_accuracy"]) < THRESHOLD)
        first_s = next((int(r["batch_num"]) for r in sub if int(r["static_hp_5pct_correct"]) / int(r["static_hp_5pct_total"]) < THRESHOLD), None)
        first_r = next((int(r["batch_num"]) for r in sub if int(r["rotated_hp_10pct_correct"]) / int(r["rotated_hp_10pct_total"]) < THRESHOLD), None)
        print(f"Первый сигнал {ann}: blind={first_deg}, static_5%={first_s}, rotated_10%={first_r}")


if __name__ == "__main__":
    main()
