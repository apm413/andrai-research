#!/usr/bin/env python3
"""Расчёт номинальной альфы Криппендорфа и попарных капп Коэна с пропусками.

Только стандартная библиотека Python 3.8+, без сети.
Запуск:
    python krippendorff-alpha.py krippendorff-alpha.csv
"""

from __future__ import annotations

import csv
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path
from typing import Dict, List, Optional, Tuple


def load_matrix(path: Path) -> Tuple[List[str], List[Tuple[str, List[str]]]]:
    """Читает CSV формата unit,r1,r2,r3 с пустыми ячейками для пропусков."""
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if not header or len(header) < 3:
            raise ValueError("Ожидается заголовок вида unit,r1,r2,r3.")
        raters = [col.strip() for col in header[1:]]
        rows: List[Tuple[str, List[str]]] = []
        for row in reader:
            if not row or not any(cell.strip() for cell in row):
                continue
            unit = row[0].strip()
            vals = [cell.strip() for cell in row[1 : 1 + len(raters)]]
            if len(vals) < len(raters):
                vals.extend([""] * (len(raters) - len(vals)))
            rows.append((unit, vals))
    return raters, rows


def krippendorff_alpha_nominal(
    rows: List[Tuple[str, List[str]]]
) -> Dict[str, object]:
    """Точный расчёт номинальной альфы Криппендорфа (Krippendorff 2011; Artstein & Poesio 2008)."""
    unit_counts: List[Tuple[str, int, Counter]] = []
    excluded_units: List[Tuple[str, int]] = []
    total_counts: Counter = Counter()

    for unit, vals in rows:
        labels = [v for v in vals if v != ""]
        m_u = len(labels)
        if m_u >= 2:
            c_u = Counter(labels)
            unit_counts.append((unit, m_u, c_u))
            total_counts.update(c_u)
        else:
            excluded_units.append((unit, m_u))

    N = sum(m_u for _, m_u, _ in unit_counts)
    if N < 2:
        raise ValueError("Недостаточно парных оценок (N < 2).")

    categories = sorted(total_counts.keys())

    # Наблюдаемое расхождение D_o
    do_sum = 0.0
    unit_details: List[Tuple[str, int, float]] = []
    for unit, m_u, c_u in unit_counts:
        # сумма_{c != k} n_uc * n_uk
        pair_disagree = sum(
            c_u[c] * c_u[k] for c in categories for k in categories if c != k
        )
        contrib = pair_disagree / (m_u - 1)
        do_sum += contrib
        unit_details.append((unit, m_u, contrib))

    D_o = do_sum / N

    # Ожидаемое расхождение D_e
    de_sum = sum(
        total_counts[c] * total_counts[k]
        for c in categories
        for k in categories
        if c != k
    )
    D_e = de_sum / (N * (N - 1))

    alpha: Optional[float] = None if D_e == 0 else 1.0 - D_o / D_e

    return {
        "N": N,
        "units_used": len(unit_counts),
        "excluded_units": excluded_units,
        "categories": categories,
        "total_counts": dict(sorted(total_counts.items())),
        "D_o": D_o,
        "D_e": D_e,
        "alpha": alpha,
        "unit_details": unit_details,
    }


def cohen_kappa_pair(
    rows: List[Tuple[str, List[str]]], i: int, j: int
) -> Dict[str, object]:
    """Каппа Коэна только по единицам, размеченным обоими экспертами (без пропусков)."""
    pairs = [(vals[i], vals[j]) for _, vals in rows if vals[i] != "" and vals[j] != ""]
    n = len(pairs)
    if n == 0:
        return {"n": 0, "p_o": None, "p_e": None, "kappa": None, "agree": 0}

    agree = sum(1 for a, b in pairs if a == b)
    p_o = agree / n
    c_i = Counter(a for a, _ in pairs)
    c_j = Counter(b for _, b in pairs)
    cats = set(c_i.keys()) | set(c_j.keys())
    p_e = sum((c_i[c] / n) * (c_j[c] / n) for c in cats)
    kappa = None if p_e == 1.0 else (p_o - p_e) / (1.0 - p_e)
    return {"n": n, "p_o": p_o, "p_e": p_e, "kappa": kappa, "agree": agree}


def fmt(val: Optional[float]) -> str:
    return "не определена" if val is None else f"{val:.4f}"


def main() -> None:
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("krippendorff-alpha.csv")
    raters, rows = load_matrix(csv_path)

    total_units = len(rows)
    total_cells = total_units * len(raters)
    missing_cells = sum(1 for _, vals in rows for v in vals if v == "")
    complete_units = sum(1 for _, vals in rows if all(v != "" for v in vals))

    res = krippendorff_alpha_nominal(rows)

    print(f"Файл: {csv_path.name}")
    print(f"Единиц всего: {total_units}, экспертов: {len(raters)}")
    print(f"Ячеек всего: {total_cells}, пропусков: {missing_cells}")
    print(f"Единиц со всеми {len(raters)} оценками: {complete_units}")
    print(f"Единиц с m_u >= 2 (в расчёте alpha): {res['units_used']}")
    print(f"Исключённые единицы (m_u < 2): {res['excluded_units']}")
    print(f"N (сумма m_u при m_u >= 2): {res['N']}")
    print(f"Частоты классов n_c: {res['total_counts']}")
    print(f"D_o: {res['D_o']:.4f}")
    print(f"D_e: {res['D_e']:.4f}")
    print(f"alpha (номинальная): {fmt(res['alpha'])}")
    print()
    print("Попарные каппы Коэна (только по полным парам без пропусков):")
    kappas: List[float] = []
    for i, j in combinations(range(len(raters)), 2):
        kp = cohen_kappa_pair(rows, i, j)
        print(
            f"  ({raters[i]}, {raters[j]}): n={kp['n']}, совпадений={kp['agree']}, "
            f"p_o={fmt(kp['p_o'])}, p_e={fmt(kp['p_e'])}, kappa={fmt(kp['kappa'])}"
        )
        if kp["kappa"] is not None:
            kappas.append(float(kp["kappa"]))

    mean_kappa = sum(kappas) / len(kappas) if kappas else None
    print(f"Средняя попарная kappa (по {len(kappas)} парам): {fmt(mean_kappa)}")


if __name__ == "__main__":
    main()
