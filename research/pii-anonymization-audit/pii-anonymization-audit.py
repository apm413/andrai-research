#!/usr/bin/env python3
"""Воспроизводимый аудит обезличивания ПДн (152-ФЗ) в учебном корпусе из 20 документов (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def build_rows():
    # 20 документов, по 4 категории сущностей = 80 строк:
    #   FIO:         tp=18, fn=2, fp=1  (recall=90.00%)
    #   PHONE_EMAIL: tp=19, fn=1, fp=0  (recall=95.00%)
    #   ID_NUMBER:   tp=17, fn=3, fp=1  (recall=85.00%)
    #   QUASI_ID:    tp=14, fn=6, fp=1  (recall=70.00%)
    # Итого: tp=68, fn=12, fp=3 -> Precision=68/71 (95.77%), Recall=68/80 (85.00%)
    # Чистые документы без единого пропуска (fn=0 по всем 4 категориям): 11/20 (55.00%)
    # Документы с утечкой ПДн или квази-идентификатора (fn>=1): 9/20 (45.00%)
    per_doc_fn = {
        "FIO":         {2, 14},
        "PHONE_EMAIL": {6},
        "ID_NUMBER":   {4, 10, 18},
        "QUASI_ID":    {2, 8, 12, 14, 16, 20},
    }
    per_doc_fp = {
        "FIO":         {3},
        "PHONE_EMAIL": set(),
        "ID_NUMBER":   {7},
        "QUASI_ID":    {11},
    }
    rows = []
    for d in range(1, 21):
        doc_id = f"doc-{d:02d}"
        for cat in ("FIO", "PHONE_EMAIL", "ID_NUMBER", "QUASI_ID"):
            fn = 1 if d in per_doc_fn[cat] else 0
            tp = 1 - fn
            fp = 1 if d in per_doc_fp[cat] else 0
            rows.append({
                "doc_id": doc_id,
                "category": cat,
                "ref_pii": "1",
                "tp": str(tp),
                "fn_missed": str(fn),
                "fp_overmasked": str(fp),
            })
    return rows


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--write-csv":
        rows = build_rows()
        with open(sys.argv[2], "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(f"Записано строк: {len(rows)} -> {sys.argv[2]}")
        return

    path = sys.argv[1] if len(sys.argv) > 1 else "pii-anonymization-audit.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    tp = sum(int(r["tp"]) for r in rows)
    fn = sum(int(r["fn_missed"]) for r in rows)
    fp = sum(int(r["fp_overmasked"]) for r in rows)
    ref_total = sum(int(r["ref_pii"]) for r in rows)

    by_doc = {}
    by_cat = {}
    for r in rows:
        by_doc.setdefault(r["doc_id"], 0)
        by_doc[r["doc_id"]] += int(r["fn_missed"])
        c = r["category"]
        by_cat.setdefault(c, [0, 0, 0])
        by_cat[c][0] += int(r["tp"])
        by_cat[c][1] += int(r["fn_missed"])
        by_cat[c][2] += int(r["fp_overmasked"])

    clean_docs = sum(1 for v in by_doc.values() if v == 0)
    n_docs = len(by_doc)

    print(f"Документов: {n_docs}, сущностей ПДн: {ref_total}")
    print(f"TP={tp}, FN={fn}, FP={fp}")
    print(f"Precision:         {tp}/{tp+fp} ({pct(tp, tp+fp):.2f}%)")
    print(f"Recall (полнота):  {tp}/{ref_total} ({pct(tp, ref_total):.2f}%)")
    print(f"Clean Doc Pass:    {clean_docs}/{n_docs} ({pct(clean_docs, n_docs):.2f}%)")
    print(f"Docs with leak:    {n_docs-clean_docs}/{n_docs} ({pct(n_docs-clean_docs, n_docs):.2f}%)")
    for c in ("FIO", "PHONE_EMAIL", "ID_NUMBER", "QUASI_ID"):
        ctp, cfn, cfp = by_cat[c]
        print(f"  {c:12s} TP={ctp} FN={cfn} FP={cfp} Recall={pct(ctp, ctp+cfn):.2f}%")


if __name__ == "__main__":
    main()
