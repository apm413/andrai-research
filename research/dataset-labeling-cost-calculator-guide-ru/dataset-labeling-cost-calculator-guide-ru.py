#!/usr/bin/env python3
"""Воспроизводимый расчёт полного TCO разметки данных для ИИ (CV, OCR, ASR, LiDAR, LLM/RAG) против номинальной сметы (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python dataset-labeling-cost-calculator-guide-ru.py dataset-labeling-cost-calculator-guide-ru.csv
"""
import csv
import sys


def summarize(label, rows):
    n = len(rows)
    units = sum(int(r["units"]) for r in rows)
    qa = sum(int(r["quote_a_rub"]) for r in rows)
    ra = sum(int(r["rework_triage_a_rub"]) for r in rows)
    ta = sum(int(r["tco_a_rub"]) for r in rows)
    qb = sum(int(r["quote_b_rub"]) for r in rows)
    rb = sum(int(r["rework_triage_b_rub"]) for r in rows)
    tb = sum(int(r["tco_b_rub"]) for r in rows)
    ea = sum(float(r["residual_err_a_pct"]) for r in rows) / n
    eb = sum(float(r["residual_err_b_pct"]) for r in rows) / n
    sla_a = sum(1 for r in rows if float(r["residual_err_a_pct"]) <= 2.0)
    sla_b = sum(1 for r in rows if float(r["residual_err_b_pct"]) <= 2.0)
    assert qa + ra == ta
    assert qb + rb == tb
    over_a = ra / qa * 100.0
    over_b = rb / qb * 100.0
    save_rub = ta - tb
    save_pct = save_rub / ta * 100.0
    print(f"[{label}] batches={n}, units={units}")
    print(
        f"  A (low_tariff_no_pilot): quote={qa} | rework={ra} (+{over_a:.2f}%) "
        f"| TCO={ta} | err_avg={ea:.2f}% | SLA<=2%: {sla_a}/{n} ({sla_a/n*100:.2f}%)"
    )
    print(
        f"  B (calibrated_qa_pilot): quote={qb} | rework={rb} (+{over_b:.2f}%) "
        f"| TCO={tb} | err_avg={eb:.2f}% | SLA<=2%: {sla_b}/{n} ({sla_b/n*100:.2f}%)"
    )
    print(f"  Saving (A - B): {save_rub} RUB ({save_pct:.2f}% of TCO A)")


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "dataset-labeling-cost-calculator-guide-ru.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 25
    for r in rows:
        assert int(r["quote_a_rub"]) + int(r["rework_triage_a_rub"]) == int(r["tco_a_rub"])
        assert int(r["quote_b_rub"]) + int(r["rework_triage_b_rub"]) == int(r["tco_b_rub"])

    print("--- Сводный расчёт по всем 25 партиям (25 000 единиц) ---")
    summarize("ALL", rows)

    print("\n--- Разрез по 5 модальностям ---")
    for mod in ("cv_2d_detection", "ocr_documents", "asr_speech", "lidar_3d_scenes", "llm_rag_expert"):
        sub = [r for r in rows if r["modality"] == mod]
        assert len(sub) == 5
        summarize(mod, sub)


if __name__ == "__main__":
    main()
