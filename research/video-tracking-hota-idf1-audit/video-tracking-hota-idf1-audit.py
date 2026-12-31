#!/usr/bin/env python3
"""Воспроизводимое сравнение MOTA, DetA, AssA, HOTA-прокси и IDF1 (без сети)."""
import csv
import math
import sys


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "video-tracking-hota-idf1-audit.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        gt = float(r["gt_frames"])
        tp = float(r["tp"])
        fp = float(r["fp"])
        fn = float(r["fn"])
        idsw = float(r["idsw"])
        idtp = float(r["idtp"])
        pred_tot = tp + fp
        # Классическая MOTA = 1 - (FN + FP + IDSW) / GT
        mota = 1.0 - (fn + fp + idsw) / gt
        # DetA = TP / (TP + FP + FN)
        deta = tp / (tp + fp + fn)
        # Упрощённый AssA-прокси на уровне IDTP: IDTP / (TP + FP + FN) vs IDF1 = 2*IDTP/(GT + Pred)
        idf1 = (2.0 * idtp) / (gt + pred_tot)
        # Оценка HOTA = sqrt(DetA * AssA), где AssA_proxy = idtp / tp (доля совпадений с верным сквозным ID)
        assa_proxy = idtp / tp
        hota_proxy = math.sqrt(deta * assa_proxy)
        print(
            f"{r['tracker']:13s} | MOTA={mota*100:5.2f}% | DetA={deta*100:5.2f}% "
            f"| AssA*={assa_proxy*100:5.2f}% | HOTA*={hota_proxy*100:5.2f}% | IDF1={idf1*100:5.2f}% | IDSW={int(idsw)}"
        )


if __name__ == "__main__":
    main()
