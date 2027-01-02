#!/usr/bin/env python3
"""Воспроизводимый расчёт протокола приёмки полок в ритейле (stdlib only, 0 сети)."""
import csv
import sys
from collections import defaultdict

def main(csv_path: str) -> None:
    with open(csv_path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 48, f"Expected 48 rows, got {len(rows)}"
    by_s = defaultdict(list)
    for r in rows:
        by_s[r["stratum"]].append(r)
    assert set(by_s.keys()) == {"dense_front", "occluded_depth", "promo_price_tag"}
    for k, v in by_s.items():
        assert len(v) == 16, f"{k}: {len(v)}"

    def agg(sub, pfx):
        n = len(sub)
        ex = sum(int(r[f"{pfx}_exact"]) for r in sub)
        er = sum(int(r[f"{pfx}_abs_err"]) for r in sub)
        pr = sum(int(r[f"{pfx}_price_match"]) for r in sub)
        pa = sum(int(r[f"{pfx}_pass"]) for r in sub)
        return n, ex, er, pr, pa

    tot_v = agg(rows, "vlm_raw")
    tot_d = agg(rows, "det_only")
    tot_h = agg(rows, "hybrid")
    assert tot_v == (48, 26, 36, 28, 21), tot_v
    assert tot_d == (48, 37, 15, 34, 30), tot_d
    assert tot_h == (48, 46, 2, 46, 46), tot_h
    assert sum(int(r["gt_sku_count"]) for r in rows) == 480

    print("RETAIL_VLM_AUDIT_OK n=48 facings=480")
    for name, (n, ex, er, pr, pa) in [("vlm_raw", tot_v), ("det_only", tot_d), ("hybrid", tot_h)]:
        print(f"  {name}: exact={ex}/{n} ({ex/n*100:.2f}%), abs_err={er} (MAE={er/n:.4f}), price={pr}/{n} ({pr/n*100:.2f}%), pass={pa}/{n} ({pa/n*100:.2f}%)")
    for st in ("dense_front", "occluded_depth", "promo_price_tag"):
        sv, sd, sh = agg(by_s[st], "vlm_raw"), agg(by_s[st], "det_only"), agg(by_s[st], "hybrid")
        print(f"  stratum={st}: vlm_pass={sv[4]}/16 det_pass={sd[4]}/16 hybrid_pass={sh[4]}/16")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "assets/vlm-retail-planogram-sku-counting-ru.csv")
