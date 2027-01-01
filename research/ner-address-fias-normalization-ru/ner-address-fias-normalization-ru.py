#!/usr/bin/env python3
"""Воспроизводимый расчёт спанового NER и нормализации русских адресов (ФИАС/ГАР, синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python ner-address-fias-normalization-ru.py ner-address-fias-normalization-ru.csv
"""
import csv
import sys
from collections import Counter


def report(label, rows):
    n = len(rows)
    sp = sum(int(r["span_ner_ok"]) for r in rows)
    cs = sum(int(r["city_street_ok"]) for r in rows)
    ho = sum(int(r["house_ok"]) for r in rows)
    sb = sum(int(r["sub_building_ok"]) for r in rows)
    fk = sum(int(r["fias_key_em"]) for r in rows)
    print(
        f"{label:22s} (n={n:2d}) | "
        f"Span_NER={sp:2d}/{n} ({sp/n*100:6.2f}%) | "
        f"CityStreet={cs:2d}/{n} ({cs/n*100:6.2f}%) | "
        f"House={ho:2d}/{n} ({ho/n*100:6.2f}%) | "
        f"Korp/Str/Lit={sb:2d}/{n} ({sb/n*100:6.2f}%) | "
        f"FIAS_EM={fk:2d}/{n} ({fk/n*100:6.2f}%)"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "ner-address-fias-normalization-ru.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 40
    for grp in ("simple_street_house", "complex_korp_str_lit"):
        report(grp, [r for r in rows if r["complexity"] == grp])
    report("ALL", rows)

    print("\nКатегории ошибок (ALL):")
    for k, v in Counter(r["error_type"] for r in rows if r["error_type"] != "none").most_common():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
