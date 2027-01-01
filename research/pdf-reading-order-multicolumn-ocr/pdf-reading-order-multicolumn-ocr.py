#!/usr/bin/env python3
"""Воспроизводимый расчёт влияния ошибок порядка чтения (reading order) в PDF на RAG (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python pdf-reading-order-multicolumn-ocr.py pdf-reading-order-multicolumn-ocr.csv
"""
import csv
import sys


def summarize(label, rows):
    n = len(rows)
    char_acc = sum(float(r["char_accuracy_pct"]) for r in rows) / n
    ntau = sum(float(r["naive_y_sort_kendall_tau"]) for r in rows) / n
    ltau = sum(float(r["layout_aware_kendall_tau"]) for r in rows) / n
    n_exact = sum(int(r["naive_y_sort_exact_order"]) for r in rows)
    l_exact = sum(int(r["layout_aware_exact_order"]) for r in rows)
    n_rag = sum(int(r["rag_answer_correct_naive"]) for r in rows)
    l_rag = sum(int(r["rag_answer_correct_layout"]) for r in rows)
    print(
        f"{label} (n={n}) | "
        f"OCR_char={char_acc:.2f}% | "
        f"Tau: naive={ntau:.4f}, layout={ltau:.4f} (d={(ltau-ntau):+.4f}) | "
        f"Exact: naive={n_exact}/{n} ({n_exact/n*100:.2f}%), layout={l_exact}/{n} ({l_exact/n*100:.2f}%) | "
        f"RAG: naive={n_rag}/{n} ({n_rag/n*100:.2f}%), layout={l_rag}/{n} ({l_rag/n*100:.2f}%) | "
        f"dRAG={((l_rag-n_rag)/n*100):+.2f}pp"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "pdf-reading-order-multicolumn-ocr.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 30
    total_blocks = sum(int(r["num_blocks"]) for r in rows)
    print(f"Всего страниц PDF: {len(rows)} ({total_blocks} блоков вёрстки)")

    for lt in ("single_col", "two_col_text", "two_col_spanning_table"):
        summarize(lt, [r for r in rows if r["layout_type"] == lt])
    summarize("ALL", rows)


if __name__ == "__main__":
    main()
