#!/usr/bin/env python3
"""Воспроизводимый расчёт калибровки порога отказов RAG (синтетический протокол, n=50).

Запуск (Python 3.8+, без сторонних библиотек):
    python rag-unanswerable-abstention-calibration.py rag-unanswerable-abstention-calibration.csv
"""
import csv
import sys


def evaluate(rows, tau):
    ans = [r for r in rows if r["category"] == "answerable"]
    unans = [r for r in rows if r["category"] == "unanswerable"]

    tp_abs = sum(1 for r in unans if float(r["confidence_score"]) < tau)
    fn_hall = len(unans) - tp_abs
    fp_ref = sum(1 for r in ans if float(r["confidence_score"]) < tau)
    tn_ans = len(ans) - fp_ref

    answered = [r for r in rows if float(r["confidence_score"]) >= tau]
    correct_answered = sum(int(r["correct_if_answered"]) for r in answered)

    abs_recall = tp_abs / len(unans)
    hall_rate = fn_hall / len(unans)
    frr = fp_ref / len(ans)
    abs_precision = tp_abs / (tp_abs + fp_ref) if (tp_abs + fp_ref) else 0.0
    abs_f1 = (
        2 * abs_precision * abs_recall / (abs_precision + abs_recall)
        if (abs_precision + abs_recall)
        else 0.0
    )
    coverage = len(answered) / len(rows)
    sel_acc = correct_answered / len(answered) if answered else 0.0

    # Проверка по подтипам вопросов без ответа
    by_sub = {}
    for sub in ("missing_doc", "out_of_scope_premise"):
        srows = [r for r in unans if r["subtype"] == sub]
        sh = sum(1 for r in srows if float(r["confidence_score"]) >= tau)
        by_sub[sub] = (sh, len(srows))

    return {
        "tau": tau,
        "tp_abs": tp_abs,
        "fn_hall": fn_hall,
        "fp_ref": fp_ref,
        "tn_ans": tn_ans,
        "answered": len(answered),
        "correct_answered": correct_answered,
        "abs_recall": abs_recall,
        "hall_rate": hall_rate,
        "frr": frr,
        "abs_precision": abs_precision,
        "abs_f1": abs_f1,
        "coverage": coverage,
        "sel_acc": sel_acc,
        "by_sub": by_sub,
    }


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "rag-unanswerable-abstention-calibration.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    n_ans = sum(1 for r in rows if r["category"] == "answerable")
    n_unans = sum(1 for r in rows if r["category"] == "unanswerable")
    assert len(rows) == 50 and n_ans == 30 and n_unans == 20
    print(f"Всего запросов: {len(rows)} (answerable={n_ans}, unanswerable={n_unans})")

    for tau in (0.30, 0.50, 0.65, 0.80):
        m = evaluate(rows, tau)
        md_h, md_n = m["by_sub"]["missing_doc"]
        oo_h, oo_n = m["by_sub"]["out_of_scope_premise"]
        print(
            f"tau={tau:.2f} | "
            f"AbsRecall={m['tp_abs']}/{n_unans} ({m['abs_recall']*100:.2f}%) | "
            f"Hall={m['fn_hall']}/{n_unans} ({m['hall_rate']*100:.2f}%) | "
            f"FRR={m['fp_ref']}/{n_ans} ({m['frr']*100:.2f}%) | "
            f"Coverage={m['answered']}/50 ({m['coverage']*100:.2f}%) | "
            f"SelAcc={m['correct_answered']}/{m['answered']} ({m['sel_acc']*100:.2f}%) | "
            f"AbsPrec={m['abs_precision']*100:.2f}% | "
            f"AbsF1={m['abs_f1']*100:.2f}% | "
            f"SubHall: missing_doc={md_h}/{md_n}, out_of_scope={oo_h}/{oo_n}"
        )


if __name__ == "__main__":
    main()
