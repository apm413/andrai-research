#!/usr/bin/env python3
"""Воспроизводимый расчёт бинарной метрики (P@10, bin-NDCG@10) и 4-балльного NDCG@10 (синтетический протокол).

Шкала релевантности (0..3):
  0 = нерелевантно, 1 = аксессуар/дополнение, 2 = заменитель, 3 = точное совпадение.

Запуск (Python 3.8+, без сторонних библиотек):
    python ecommerce-search-ndcg-relevance-grading.py ecommerce-search-ndcg-relevance-grading.csv
"""
import csv
import math
import sys


def dcg(grades, binary=False):
    total = 0.0
    for idx, g in enumerate(grades, start=1):
        gain = (1.0 if g >= 1 else 0.0) if binary else float((2 ** g) - 1)
        total += gain / math.log2(idx + 1)
    return total


def eval_group(label, rows):
    n = len(rows)
    p10_a = p10_b = 0.0
    bndcg_a = bndcg_b = 0.0
    gndcg_a = gndcg_b = 0.0
    top1_exact_a = top1_exact_b = 0
    for r in rows:
        ra = [int(x) for x in r["ranker_a_grades"].split()]
        rb = [int(x) for x in r["ranker_b_grades"].split()]
        ri = [int(x) for x in r["ideal_grades"].split()]
        assert len(ra) == len(rb) == len(ri) == 10
        p10_a += sum(1 for x in ra if x >= 1) / 10.0
        p10_b += sum(1 for x in rb if x >= 1) / 10.0
        bidcg = dcg(ri, binary=True)
        gidcg = dcg(ri, binary=False)
        bnd_a = dcg(ra, binary=True) / bidcg
        bnd_b = dcg(rb, binary=True) / bidcg
        gnd_a = dcg(ra, binary=False) / gidcg
        gnd_b = dcg(rb, binary=False) / gidcg
        assert 0.0 <= bnd_a <= 1.000001 and 0.0 <= bnd_b <= 1.000001
        assert 0.0 <= gnd_a <= 1.000001 and 0.0 <= gnd_b <= 1.000001
        bndcg_a += bnd_a
        bndcg_b += bnd_b
        gndcg_a += gnd_a
        gndcg_b += gnd_b
        top1_exact_a += 1 if ra[0] == 3 else 0
        top1_exact_b += 1 if rb[0] == 3 else 0
    print(
        f"{label:15s} | n={n:2d} | P@10: A={p10_a/n:.3f} B={p10_b/n:.3f} | "
        f"bin_NDCG@10: A={bndcg_a/n:.4f} B={bndcg_b/n:.4f} | "
        f"graded_NDCG@10: A={gndcg_a/n:.4f} B={gndcg_b/n:.4f} | "
        f"Top1_exact: A={top1_exact_a}/{n} B={top1_exact_b}/{n}"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "ecommerce-search-ndcg-relevance-grading.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 24
    print(f"Всего запросов товарного поиска: {len(rows)} (4 группы интентов × 6 запросов)")
    eval_group("ALL", rows)
    print("\n--- По типам поисковых интентов ---")
    for intent in ("exact_sku", "brand_model", "category_attr", "ambiguous"):
        sub = [r for r in rows if r["intent"] == intent]
        assert len(sub) == 6
        eval_group(intent, sub)


if __name__ == "__main__":
    main()
