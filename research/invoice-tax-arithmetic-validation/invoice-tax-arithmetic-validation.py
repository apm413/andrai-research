#!/usr/bin/env python3
"""Воспроизводимая проверка арифметических инвариантов счетов, УПД и НДС (Decimal, без сети)."""
import csv
from decimal import Decimal, ROUND_HALF_UP
import sys

CENT = Decimal("0.01")


def r2(val):
    return val.quantize(CENT, rounding=ROUND_HALF_UP)


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "invoice-tax-arithmetic-validation.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    exact_ok = 0
    penny_ok = 0
    net_fail = 0
    vat_fail_hard = 0
    gross_fail = 0
    any_hard_fail = 0
    abs_rub_err = Decimal("0.00")

    for r in rows:
        qty = Decimal(r["qty"])
        price = Decimal(r["price"])
        rate = Decimal(r["vat_rate"])
        net = Decimal(r["ocr_net"])
        vat = Decimal(r["ocr_vat"])
        gross = Decimal(r["ocr_gross"])

        exp_net = r2(qty * price)
        exp_vat = r2(exp_net * rate / Decimal("100"))
        exp_gross = r2(exp_net + exp_vat)

        d_net = abs(net - exp_net)
        d_vat = abs(vat - exp_vat)
        d_gross = abs(gross - exp_gross)

        if d_net == 0 and d_vat == 0 and d_gross == 0:
            exact_ok += 1
        elif d_net == 0 and d_vat == CENT and abs(gross - (net + vat)) == 0:
            penny_ok += 1
        else:
            any_hard_fail += 1
            if d_net > 0:
                net_fail += 1
            if d_vat > CENT:
                vat_fail_hard += 1
            if abs(gross - (net + vat)) > 0:
                gross_fail += 1
            abs_rub_err += max(d_net, d_vat, d_gross)

    print(f"Total lines: {n}")
    print(f"Strict 0.00 RUB pass:      {exact_ok}/{n} ({pct(exact_ok, n):.2f}%)")
    print(f"Penny rounding (<=0.01):   {penny_ok}/{n} ({pct(penny_ok, n):.2f}%)")
    print(f"Valid w/ 0.01 tolerance:   {exact_ok + penny_ok}/{n} ({pct(exact_ok + penny_ok, n):.2f}%)")
    print(f"Critical arithmetic fail:  {any_hard_fail}/{n} ({pct(any_hard_fail, n):.2f}%)")
    print(f"  - net (qty*price != net): {net_fail}")
    print(f"  - vat (rate mismatch):    {vat_fail_hard}")
    print(f"  - gross (net+vat != tot): {gross_fail}")
    print(f"Sum of max abs RUB error:  {abs_rub_err:.2f} RUB")


if __name__ == "__main__":
    main()
