#!/usr/bin/env python3
"""Воспроизводимое сравнение моделей разметки (краудсорсинг, In-house, Managed-подрядчик под NDA/152-ФЗ) (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python inhouse-vs-crowdsourcing-vs-managed-labeling-ru.py inhouse-vs-crowdsourcing-vs-managed-labeling-ru.csv
"""
import csv
import sys


def summarize(label, rows):
    n = len(rows)
    assert n > 0
    avg_days = sum(int(r["days_to_start"]) for r in rows) / n
    total_tco = sum(int(r["tco_rub"]) for r in rows)
    avg_kappa = sum(float(r["kappa"]) for r in rows) / n
    nda_ok = sum(int(r["nda_152fz_pass"]) for r in rows)
    print(
        f"{label:20s} | n={n:2d} | Start={avg_days:5.2f} дн. "
        f"| TCO={total_tco:8d} RUB | kappa={avg_kappa:.4f} "
        f"| 152-FZ/NDA={nda_ok:2d}/{n:2d} ({nda_ok/n*100:6.2f}%)"
    )
    return total_tco


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "inhouse-vs-crowdsourcing-vs-managed-labeling-ru.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 36
    print("--- Итоговое сравнение 3 моделей (по 12 пакетов на модель) ---")
    tcos = {}
    for m in ("crowdsourcing", "inhouse_team", "managed_partner"):
        sub = [r for r in rows if r["model"] == m]
        assert len(sub) == 12
        tcos[m] = summarize(m, sub)

    save_vs_inhouse = tcos["inhouse_team"] - tcos["managed_partner"]
    save_vs_crowd = tcos["crowdsourcing"] - tcos["managed_partner"]
    print(f"\nЭкономия Managed vs In-house: {save_vs_inhouse} RUB ({save_vs_inhouse/tcos['inhouse_team']*100:.2f}%)")
    print(f"Экономия Managed vs Crowd:    {save_vs_crowd} RUB ({save_vs_crowd/tcos['crowdsourcing']*100:.2f}%)")

    print("\n--- Разрез по 3 сегментам сложности/конфиденциальности ---")
    for seg in ("public_simple", "domain_expert", "confidential_152fz"):
        print(f"  [{seg}]")
        for m in ("crowdsourcing", "inhouse_team", "managed_partner"):
            sub = [r for r in rows if r["segment"] == seg and r["model"] == m]
            assert len(sub) == 4
            summarize(f"  {m}", sub)


if __name__ == "__main__":
    main()
