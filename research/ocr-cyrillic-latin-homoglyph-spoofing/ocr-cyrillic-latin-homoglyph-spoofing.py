#!/usr/bin/env python3
"""Воспроизводимый расчёт влияния скрытых замен кириллицы/латиницы (омоглифов) в реквизитах OCR (синтетический протокол).

Дополнительно включает рабочий нормализатор скелета (confusable map) на стандартной библиотеке Python 3.8+.
Запуск:
    python ocr-cyrillic-latin-homoglyph-spoofing.py ocr-cyrillic-latin-homoglyph-spoofing.csv
"""
import csv
import sys

CYR_TO_LAT = {
    "\u0410": "A", "\u0412": "B", "\u0415": "E", "\u041a": "K", "\u041c": "M",
    "\u041d": "H", "\u041e": "O", "\u0420": "P", "\u0421": "C", "\u0422": "T",
    "\u0425": "X", "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0445": "x", "\u0443": "y",
}


def has_mixed_scripts(token):
    has_cyr = any("\u0400" <= ch <= "\u04ff" for ch in token)
    has_lat = any("A" <= ch <= "Z" or "a" <= ch <= "z" for ch in token)
    return has_cyr and has_lat


def skeleton(token):
    return "".join(CYR_TO_LAT.get(ch, ch) for ch in token)


def summarize(label, rows):
    n = len(rows)
    swaps = sum(int(r["has_homoglyph_swap"]) for r in rows)
    vis = sum(int(r["visual_check_pass"]) for r in rows)
    raw = sum(int(r["raw_codepoint_em"]) for r in rows)
    sk = sum(int(r["skeleton_norm_em"]) for r in rows)
    print(
        f"{label:18s} | n={n:2d} | swaps={swaps:2d} ({swaps/n*100:5.2f}%) | "
        f"visual_ok={vis:2d}/{n} ({vis/n*100:6.2f}%) | "
        f"raw_EM={raw:2d}/{n} ({raw/n*100:5.2f}%) | "
        f"skeleton_EM={sk:2d}/{n} ({sk/n*100:6.2f}%)"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "ocr-cyrillic-latin-homoglyph-spoofing.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 36
    # Демонстрация детектора на паре символов (кириллическая А против латинской A)
    demo_bad = "\u0410\u0421-409"  # АС-409 (кириллица)
    demo_ref = "AC-409"            # AC-409 (латиница)
    assert demo_bad != demo_ref and skeleton(demo_bad) == skeleton(demo_ref)
    assert has_mixed_scripts("\u0410C-409") is True

    print(f"Всего реквизитов: {len(rows)} (3 типа полей × 12 записей)")
    summarize("ALL", rows)
    print("\n--- По типу реквизита ---")
    for ft in ("contract_number", "sku_article", "vehicle_vin_plate"):
        sub = [r for r in rows if r["field_type"] == ft]
        assert len(sub) == 12
        summarize(ft, sub)


if __name__ == "__main__":
    main()
