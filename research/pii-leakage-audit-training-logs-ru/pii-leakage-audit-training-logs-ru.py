#!/usr/bin/env python3
"""Воспроизводимый аудит пропусков персональных данных (PII Leakage) и ложного затирания (Over-Masking FPR) (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python pii-leakage-audit-training-logs-ru.py pii-leakage-audit-training-logs-ru.csv
"""
import csv
import sys


def summarize(label, rows, col):
    pii = [r for r in rows if r["is_pii"] == "1"]
    benign = [r for r in rows if r["is_pii"] == "0"]
    tp = sum(int(r[col]) for r in pii)
    fn = len(pii) - tp
    recall = tp / len(pii) * 100.0
    leak = fn / len(pii) * 100.0
    if benign:
        fp = sum(int(r[col]) for r in benign)
        fpr = fp / len(benign) * 100.0
        print(
            f"{label:24s} | Recall={tp:2d}/{len(pii):2d} ({recall:6.2f}%) "
            f"| Leakage={fn:2d}/{len(pii):2d} ({leak:6.2f}%) "
            f"| FPR={fp:2d}/{len(benign):2d} ({fpr:6.2f}%)"
        )
    else:
        print(
            f"{label:24s} | Recall={tp:2d}/{len(pii):2d} ({recall:6.2f}%) "
            f"| Leakage={fn:2d}/{len(pii):2d} ({leak:6.2f}%)"
        )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "pii-leakage-audit-training-logs-ru.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 48
    print(f"Всего спанов: {len(rows)} (36 истинных ПДн + 12 технических ID)")
    print("\n--- Сводное сравнение трёх контуров обезличивания ---")
    for label, col in (
        ("regex_only", "regex_masked"),
        ("ner_only", "ner_masked"),
        ("hybrid_ner_regex_audit", "hybrid_audit_masked"),
    ):
        summarize(label, rows, col)

    print("\n--- Разрез по 3 стратам ПДн (по 12 спанов) ---")
    for st in ("fio_inflected", "structured_id_noisy", "address_quasi_id"):
        sub = [r for r in rows if r["stratum"] == st]
        assert len(sub) == 12
        print(f"  [{st}]")
        for label, col in (
            ("  regex_only", "regex_masked"),
            ("  ner_only", "ner_masked"),
            ("  hybrid_ner_regex_audit", "hybrid_audit_masked"),
        ):
            summarize(label, sub, col)

    print("\n--- Контроль ложного затирания (benign_tech_id, 12 не-ПДн) ---")
    ben = [r for r in rows if r["stratum"] == "benign_tech_id"]
    for label, col in (
        ("  regex_only", "regex_masked"),
        ("  ner_only", "ner_masked"),
        ("  hybrid_ner_regex_audit", "hybrid_audit_masked"),
    ):
        fp = sum(int(r[col]) for r in ben)
        print(f"{label:24s} | FPR={fp:2d}/{len(ben):2d} ({fp/len(ben)*100:6.2f}%)")


if __name__ == "__main__":
    main()
