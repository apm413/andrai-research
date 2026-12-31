#!/usr/bin/env python3
"""Расчёт метрик фактичности RAG на синтетическом протоколе rag-faithfulness-ru.csv.

Только стандартная библиотека Python 3.8+, без доступа к сети.
Запуск: python rag-faithfulness-ru.py rag-faithfulness-ru.csv
"""

from collections import Counter, defaultdict
import csv
import sys

REQUIRED_COLUMNS = [
    "answer_id",
    "claim_id",
    "claim_type",
    "verdict",
    "has_hallucination",
]
CLAIM_TYPES = ["number", "deadline", "exception", "fact"]
VERDICTS = {"supported", "contradicted", "unverified"}


def main() -> int:
    csv_path = sys.argv[1] if len(sys.argv) > 1 else "rag-faithfulness-ru.csv"

    with open(csv_path, mode="r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != REQUIRED_COLUMNS:
            raise ValueError(
                f"Ожидались столбцы {REQUIRED_COLUMNS}, получены {reader.fieldnames}"
            )
        rows = list(reader)

    if not rows:
        raise ValueError("CSV пуст")

    verdict_counts: Counter = Counter()
    answer_has_error = defaultdict(bool)
    type_total: Counter = Counter()
    type_verdicts = {ctype: Counter() for ctype in CLAIM_TYPES}
    type_errors: Counter = Counter()

    for idx, row in enumerate(rows, start=2):
        answer_id = row["answer_id"].strip()
        claim_type = row["claim_type"].strip()
        verdict = row["verdict"].strip()
        hall_raw = row["has_hallucination"].strip()

        if claim_type not in CLAIM_TYPES:
            raise ValueError(f"Строка {idx}: неизвестный claim_type={claim_type!r}")
        if verdict not in VERDICTS:
            raise ValueError(f"Строка {idx}: неизвестный verdict={verdict!r}")
        expected_hall = "0" if verdict == "supported" else "1"
        if hall_raw != expected_hall:
            raise ValueError(
                f"Строка {idx}: has_hallucination={hall_raw!r} не согласовано с verdict={verdict!r}"
            )

        verdict_counts[verdict] += 1
        type_total[claim_type] += 1
        type_verdicts[claim_type][verdict] += 1
        is_error = int(hall_raw) == 1
        if is_error:
            type_errors[claim_type] += 1
            answer_has_error[answer_id] = True
        else:
            answer_has_error.setdefault(answer_id, False)

    total_answers = len(answer_has_error)
    total_claims = len(rows)
    supported = verdict_counts["supported"]
    contradicted = verdict_counts["contradicted"]
    unverified = verdict_counts["unverified"]

    answers_with_error = sum(1 for flag in answer_has_error.values() if flag)
    answers_strict_pass = total_answers - answers_with_error

    atom_faithfulness = (supported / total_claims) * 100.0
    strict_pass_rate = (answers_strict_pass / total_answers) * 100.0
    answer_error_rate = (answers_with_error / total_answers) * 100.0

    print(f"Total answers: {total_answers}")
    print(f"Total claims: {total_claims}")
    print(f"supported: {supported}")
    print(f"contradicted: {contradicted}")
    print(f"unverified: {unverified}")
    print(f"Atom-level Faithfulness: {supported}/{total_claims} = {atom_faithfulness:.2f}%")
    print(
        f"Answer-level Strict Pass: {answers_strict_pass}/{total_answers} = {strict_pass_rate:.2f}%"
    )
    print(
        f"Answer-level Error Rate: {answers_with_error}/{total_answers} = {answer_error_rate:.2f}%"
    )
    print("By claim_type:")
    for ctype in CLAIM_TYPES:
        total_t = type_total[ctype]
        supp_t = type_verdicts[ctype]["supported"]
        contr_t = type_verdicts[ctype]["contradicted"]
        unver_t = type_verdicts[ctype]["unverified"]
        err_t = type_errors[ctype]
        err_pct = (err_t / total_t) * 100.0 if total_t else 0.0
        faith_pct = (supp_t / total_t) * 100.0 if total_t else 0.0
        print(
            f"  {ctype}: total={total_t}, supported={supp_t}, contradicted={contr_t}, "
            f"unverified={unver_t}, errors={err_t}, error_rate={err_pct:.2f}%, "
            f"faithfulness={faith_pct:.2f}%"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
