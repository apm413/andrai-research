#!/usr/bin/env python3
"""Воспроизводимый расчёт Bag-of-Cells Text F1, TEDS и строгой приёмки таблиц OCR (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "ocr-table-structure-teds.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    n_tables = len(rows)
    ref_cells = sum(int(r["ref_cells"]) for r in rows)
    hyp_cells = sum(int(r["hyp_cells"]) for r in rows)
    matched = sum(int(r["matched_text_cells"]) for r in rows)

    prec = matched / hyp_cells if hyp_cells else 0.0
    rec = matched / ref_cells if ref_cells else 0.0
    text_f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0

    teds_scores = []
    total_dist = 0
    total_max_nodes = 0
    strict_pass = []
    span_errors = []

    for r in rows:
        dist = int(r["tree_edit_dist"])
        max_n = max(int(r["ref_tree_nodes"]), int(r["hyp_tree_nodes"]))
        teds_i = 1.0 - (dist / max_n) if max_n else 1.0
        teds_scores.append(teds_i)
        total_dist += dist
        total_max_nodes += max_n
        if teds_i >= 0.90 and int(r["row_sum_consistent"]) == 1:
            strict_pass.append(r["table_id"])
        if int(r["span_shift_error"]) == 1:
            span_errors.append(r["table_id"])

    mean_teds = sum(teds_scores) / n_tables if n_tables else 0.0
    node_teds = 1.0 - (total_dist / total_max_nodes) if total_max_nodes else 1.0

    print(f"Таблиц: {n_tables}, ячеек (ref/hyp): {ref_cells}/{hyp_cells}, совпало по тексту: {matched}")
    print(f"Bag-of-Cells Text F1:   {matched}/{ref_cells} ({text_f1 * 100.0:.2f}%)")
    print(f"Сумма tree_edit_dist:   {total_dist} из {total_max_nodes} max_nodes")
    print(f"Mean TEDS:              {mean_teds * 100.0:.2f}%")
    print(f"Node-weighted TEDS:     {total_max_nodes - total_dist}/{total_max_nodes} ({node_teds * 100.0:.2f}%)")
    print(f"Strict Table Pass:      {len(strict_pass)}/{n_tables} ({pct(len(strict_pass), n_tables):.2f}%) -> {strict_pass}")
    print(f"Span/Row Shift Errors:  {len(span_errors)}/{n_tables} ({pct(len(span_errors), n_tables):.2f}%) -> {span_errors}")


if __name__ == "__main__":
    main()
