#!/usr/bin/env python3
"""Воспроизводимый расчёт плоского SKU Accuracy и иерархического hF1 (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "ecommerce-sku-hierarchy-f1.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    l1 = sum(int(r["l1_cat_ok"]) for r in rows)
    l2 = sum(int(r["l2_brand_ok"]) for r in rows)
    l3 = sum(int(r["l3_sku_ok"]) for r in rows)
    nodes = l1 + l2 + l3
    print(f"Позиций: {n}, узлов дерева: {n*3}")
    print(f"L1 Категория: {l1}/{n} ({pct(l1,n):.2f}%)")
    print(f"L2 Бренд:     {l2}/{n} ({pct(l2,n):.2f}%)")
    print(f"L3 SKU:       {l3}/{n} ({pct(l3,n):.2f}%)")
    print(f"hP=hR=hF1:    {nodes}/{n*3} ({pct(nodes,n*3):.2f}%)")


if __name__ == "__main__":
    main()
