#!/usr/bin/env python3
"""Воспроизводимый расчёт эффекта входного фильтра смаза, бликов и засветки/темноты до разметки CV (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python cv-blur-glare-image-quality-gate.py cv-blur-glare-image-quality-gate.csv
"""
import csv
import sys


def summarize(label, rows):
    raw = sum(int(r["raw_images"]) for r in rows)
    blur = sum(int(r["blur_reject"]) for r in rows)
    glare = sum(int(r["glare_reject"]) for r in rows)
    dark = sum(int(r["dark_reject"]) for r in rows)
    passed = sum(int(r["pass_after_gate"]) for r in rows)
    rej = blur + glare + dark
    assert rej + passed == raw
    r_raw = sum(int(r["raw_rework_items"]) for r in rows)
    r_gate = sum(int(r["gated_rework_items"]) for r in rows)
    print(
        f"{label:20s} | raw={raw:4d} | reject={rej:3d} ({rej/raw*100:5.2f}%) "
        f"[blur={blur}, glare={glare}, dark={dark}] | pass={passed:4d} ({passed/raw*100:5.2f}%) | "
        f"rework_raw={r_raw:3d} ({r_raw/raw*100:5.2f}%) | rework_gate={r_gate:3d} ({r_gate/passed*100:5.2f}%)"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "cv-blur-glare-image-quality-gate.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 30
    print(f"Всего партий: {len(rows)} (3 сцены × 10 партий по 100 фото)")
    summarize("ALL", rows)
    print("\n--- По типам сцен ---")
    for sc in ("metal_line_conveyor", "warehouse_forklift", "retail_shelf_mobile"):
        sub = [r for r in rows if r["scene"] == sc]
        assert len(sub) == 10
        summarize(sc, sub)

    raw = sum(int(r["raw_images"]) for r in rows)
    passed = sum(int(r["pass_after_gate"]) for r in rows)
    r_raw = sum(int(r["raw_rework_items"]) for r in rows)
    r_gate = sum(int(r["gated_rework_items"]) for r in rows)
    print(f"\nСнижение объёма платной разметки на входе: {(raw-passed)/raw*100:.2f}% ({raw-passed} из {raw} кадров)")
    print(f"Снижение абсолютного числа переделок: {(r_raw-r_gate)/r_raw*100:.2f}% (с {r_raw} до {r_gate})")


if __name__ == "__main__":
    main()
