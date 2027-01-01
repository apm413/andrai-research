import csv
import sys
from collections import defaultdict


def mean(vals):
    return sum(vals) / len(vals) if vals else 0.0


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else "cv-long-tail-rare-class-ap-collapse.csv"
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    buckets = defaultdict(list)
    for r in rows:
        buckets[r["bucket"]].append(r)

    modes = [
        ("uniform_ce", "uniform_ce_ap", "uniform_ce_fn"),
        ("oversample_rfs", "oversample_rfs_ap", "oversample_rfs_fn"),
        ("stratified_balanced", "stratified_balanced_ap", "stratified_balanced_fn"),
    ]

    head_train = int(buckets["head"][0]["train_instances"])
    tail_train = int(buckets["tail"][0]["train_instances"])
    print(f"Imbalance ratio head:tail = {head_train}:{tail_train} ({head_train // tail_train}:1)")
    print(f"Total train instances = {sum(int(r['train_instances']) for r in rows)}")
    print(f"Total val instances   = {sum(int(r['val_instances']) for r in rows)}")

    print("\n=== BY BUCKET (macro AP & missed critical instances) ===")
    for b in ("head", "medium", "tail"):
        sub = buckets[b]
        ti = sum(int(r["train_instances"]) for r in sub)
        vi = sum(int(r["val_instances"]) for r in sub)
        print(f"{b:6s} (classes={len(sub)}, train={ti}, val={vi}):")
        for m, ap_k, fn_k in modes:
            ap_avg = mean([float(r[ap_k]) for r in sub])
            fn_sum = sum(int(r[fn_k]) for r in sub)
            fn_rate = fn_sum / vi * 100.0
            print(f"  {m:20s} | AP={ap_avg:5.2f}% | FN={fn_sum:2d}/{vi} ({fn_rate:5.2f}%)")

    print("\n=== OVERALL (macro mAP vs instance-weighted wAP) ===")
    total_val = sum(int(r["val_instances"]) for r in rows)
    for m, ap_k, fn_k in modes:
        macro_ap = mean([float(r[ap_k]) for r in rows])
        weighted_ap = sum(float(r[ap_k]) * int(r["val_instances"]) for r in rows) / total_val
        fn_sum = sum(int(r[fn_k]) for r in rows)
        print(
            f"  {m:20s} | macro mAP={macro_ap:5.2f}% | wAP={weighted_ap:5.2f}% "
            f"| gap(wAP-mAP)={weighted_ap - macro_ap:+5.2f} pp | FN={fn_sum}/{total_val} ({fn_sum/total_val*100:.2f}%)"
        )

    base_tail = mean([float(r["uniform_ce_ap"]) for r in buckets["tail"]])
    rfs_tail = mean([float(r["oversample_rfs_ap"]) for r in buckets["tail"]])
    bal_tail = mean([float(r["stratified_balanced_ap"]) for r in buckets["tail"]])
    base_head = mean([float(r["uniform_ce_ap"]) for r in buckets["head"]])
    bal_head = mean([float(r["stratified_balanced_ap"]) for r in buckets["head"]])
    print("\n=== TAIL & HEAD DELTAS VS UNIFORM_CE ===")
    print(f"oversample_rfs      Tail-AP: {rfs_tail - base_tail:+.2f} pp (x{rfs_tail/base_tail:.2f})")
    print(f"stratified_balanced Tail-AP: {bal_tail - base_tail:+.2f} pp (x{bal_tail/base_tail:.2f})")
    print(f"stratified_balanced Head-AP: {bal_head - base_head:+.2f} pp")
    print(f"wAP illusion (uniform_ce): wAP-Tail={sum(float(r['uniform_ce_ap'])*int(r['val_instances']) for r in rows)/total_val - base_tail:.2f} pp")


if __name__ == "__main__":
    main()
