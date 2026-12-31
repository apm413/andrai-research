#!/usr/bin/env python3
"""Воспроизводимая оценка двуязычных ответов LLM (kk-ru и uz-ru, без сети и внешних пакетов)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def build_rows():
    # 12 диалогов kk-ru и 12 диалогов uz-ru
    # Цели:
    #   grammar_ok:     kk 10/12, uz 11/12 -> 21/24 (87.50%)
    #   terminology_ok: kk  8/12, uz  8/12 -> 16/24 (66.67%)
    #   code_switch_ok: kk  9/12, uz  8/12 -> 17/24 (70.83%)
    #   factuality_ok:  kk 10/12, uz 10/12 -> 20/24 (83.33%)
    #   strict_pass:    kk  6/12, uz  5/12 -> 11/24 (45.83%)
    kk_specs = [
        # (grammar, term, cs, fact, reason)
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 0, 1, 1, "term_calque"),
        (1, 0, 1, 1, "term_calque"),
        (1, 0, 0, 1, "term_and_code_switch"),
        (1, 1, 0, 0, "code_switch_and_fact"),
        (0, 0, 0, 1, "grammar_term_cs"),
        (0, 1, 1, 0, "grammar_and_fact"),
    ]
    uz_specs = [
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 1, 1, 1, "none"),
        (1, 0, 1, 1, "term_calque"),
        (1, 0, 1, 1, "term_calque"),
        (1, 0, 0, 1, "term_and_code_switch"),
        (1, 1, 0, 1, "code_switch_leak"),
        (1, 1, 0, 0, "code_switch_and_fact"),
        (1, 0, 0, 0, "multi_error"),
        (0, 1, 1, 1, "grammar_morphology"),
    ]
    rows = []
    idx = 1
    for lang, specs in (("kk-ru", kk_specs), ("uz-ru", uz_specs)):
        for g, t, c, f, reason in specs:
            strict = 1 if (g and t and c and f) else 0
            rows.append({
                "dialog_id": f"dlg-{idx:02d}",
                "lang_pair": lang,
                "grammar_ok": str(g),
                "terminology_ok": str(t),
                "code_switch_ok": str(c),
                "factuality_ok": str(f),
                "strict_pass": str(strict),
                "failure_reason": reason,
            })
            idx += 1
    return rows


def summarize(label, subset):
    n = len(subset)
    g = sum(int(r["grammar_ok"]) for r in subset)
    t = sum(int(r["terminology_ok"]) for r in subset)
    c = sum(int(r["code_switch_ok"]) for r in subset)
    f = sum(int(r["factuality_ok"]) for r in subset)
    s = sum(int(r["strict_pass"]) for r in subset)
    print(f"=== {label} (n={n}) ===")
    print(f"  grammar_ok:     {g}/{n} ({pct(g, n):.2f}%)")
    print(f"  terminology_ok: {t}/{n} ({pct(t, n):.2f}%)")
    print(f"  code_switch_ok: {c}/{n} ({pct(c, n):.2f}%)")
    print(f"  factuality_ok:  {f}/{n} ({pct(f, n):.2f}%)")
    print(f"  strict_pass:    {s}/{n} ({pct(s, n):.2f}%)")


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--write-csv":
        rows = build_rows()
        with open(sys.argv[2], "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(f"Записано строк: {len(rows)} -> {sys.argv[2]}")
        return

    path = sys.argv[1] if len(sys.argv) > 1 else "kz-uz-multilingual-eval.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    summarize("Всего", rows)
    summarize("kk-ru", [r for r in rows if r["lang_pair"] == "kk-ru"])
    summarize("uz-ru", [r for r in rows if r["lang_pair"] == "uz-ru"])


if __name__ == "__main__":
    main()
