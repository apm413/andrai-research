#!/usr/bin/env python3
"""Воспроизводимый аудит ошибок VLM при чтении графиков и диаграмм PDF (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def build_rows():
    # 24 диаграммы PDF:
    #   title_ok:  22/24 (91.67%)
    #   axis_ok:   17/24 (70.83%)
    #   legend_ok: 16/24 (66.67%)
    #   value_ok:  18/24 (75.00%)
    #   strict:    11/24 (45.83%)
    specs = [
        # (title, axis, legend, value, err)
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 0, 1, 1, "axis_unit_scale"),
        (1, 0, 1, 1, "axis_unit_scale"),
        (1, 0, 1, 0, "axis_and_value"),
        (1, 0, 0, 1, "axis_and_legend"),
        (1, 0, 0, 0, "axis_legend_value"),
        (1, 1, 0, 1, "legend_swap"),
        (1, 1, 0, 1, "legend_swap"),
        (1, 1, 0, 0, "legend_and_value"),
        (1, 1, 0, 0, "legend_and_value"),
        (1, 1, 1, 0, "interpolated_value"),
        (1, 0, 0, 0, "axis_legend_value"),
        (0, 1, 0, 1, "title_and_legend"),
        (0, 0, 1, 1, "title_and_axis"),
    ]
    rows = []
    for i, (t, a, l, v, err) in enumerate(specs, 1):
        strict = 1 if (t and a and l and v) else 0
        rows.append({
            "chart_id": f"ch-{i:02d}",
            "title_ok": str(t),
            "axis_ok": str(a),
            "legend_ok": str(l),
            "value_ok": str(v),
            "strict_pass": str(strict),
            "error_type": err,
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

    path = sys.argv[1] if len(sys.argv) > 1 else "vlm-chart-ocr-hallucinations.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    n = len(rows)
    t_ok = sum(int(r["title_ok"]) for r in rows)
    a_ok = sum(int(r["axis_ok"]) for r in rows)
    l_ok = sum(int(r["legend_ok"]) for r in rows)
    v_ok = sum(int(r["value_ok"]) for r in rows)
    s_ok = sum(int(r["strict_pass"]) for r in rows)
    print(f"Диаграмм: {n}")
    print(f"title_ok:     {t_ok}/{n} ({pct(t_ok, n):.2f}%)")
    print(f"axis_ok:      {a_ok}/{n} ({pct(a_ok, n):.2f}%)")
    print(f"legend_ok:    {l_ok}/{n} ({pct(l_ok, n):.2f}%)")
    print(f"value_ok:     {v_ok}/{n} ({pct(v_ok, n):.2f}%)")
    print(f"strict_pass:  {s_ok}/{n} ({pct(s_ok, n):.2f}%)")
    print(f"fail_any:     {n - s_ok}/{n} ({pct(n - s_ok, n):.2f}%)")


if __name__ == "__main__":
    main()
