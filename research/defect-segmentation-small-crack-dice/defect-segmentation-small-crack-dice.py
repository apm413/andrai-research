#!/usr/bin/env python3
"""Воспроизводимое сравнение Dice и IoU (Jaccard) на масках дефектов (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "defect-segmentation-small-crack-dice.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        tp = float(r["tp_px"])
        fp = float(r["fp_px"])
        fn = float(r["fn_px"])
        iou = tp / (tp + fp + fn)
        dice = (2.0 * tp) / (2.0 * tp + fp + fn)
        # Проверка тождества Dice = 2*IoU / (1 + IoU)
        assert abs(dice - (2.0 * iou / (1.0 + iou))) < 1e-12
        r["iou"] = iou
        r["dice"] = dice
        r["gap"] = dice - iou

    for dt in ("wide_blob", "medium_chip", "thin_crack"):
        sub = [r for r in rows if r["defect_type"] == dt]
        mi = sum(r["iou"] for r in sub) / len(sub)
        md = sum(r["dice"] for r in sub) / len(sub)
        mg = md - mi
        p50_i = sum(1 for r in sub if r["iou"] >= 0.50)
        p50_d = sum(1 for r in sub if r["dice"] >= 0.50)
        print(
            f"{dt:12s} n={len(sub):2d} | mean_IoU={mi:.4f} mean_Dice={md:.4f} gap=+{mg*100:.2f}pp "
            f"| IoU>=0.50: {p50_i}/{len(sub)} ({pct(p50_i, len(sub)):.0f}%) "
            f"| Dice>=0.50: {p50_d}/{len(sub)} ({pct(p50_d, len(sub)):.0f}%)"
        )
    all_i = sum(r["iou"] for r in rows) / len(rows)
    all_d = sum(r["dice"] for r in rows) / len(rows)
    p50_i_all = sum(1 for r in rows if r["iou"] >= 0.50)
    p50_d_all = sum(1 for r in rows if r["dice"] >= 0.50)
    print("-" * 88)
    print(f"ALL          n={len(rows):2d} | mean_IoU={all_i:.4f} mean_Dice={all_d:.4f} gap=+{(all_d-all_i)*100:.2f}pp | IoU>=0.50: {p50_i_all}/{len(rows)} ({pct(p50_i_all, len(rows)):.2f}%) | Dice>=0.50: {p50_d_all}/{len(rows)} ({pct(p50_d_all, len(rows)):.2f}%)")
    r_mid = [r for r in rows if r["mask_id"] == "m27"][0]
    print(f"Boundary case m27 (60/60/56): IoU={r_mid['iou']:.4f}, Dice={r_mid['dice']:.4f}, gap=+{(r_mid['gap'])*100:.2f}pp")


if __name__ == "__main__":
    main()
