#!/usr/bin/env python3
"""Воспроизводимый аудит парных предпочтений для DPO и RLHF (двойной прогон A/B и B/A, без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def build_synthetic_rows():
    # 40 учебных пар:
    #  - 20 стабильных чистых пар (run_ab == run_ba == gold, gold in {A, B})
    #  - 1 стабильная грязная пара (run_ab == run_ba != gold, longer hallucination wins both runs)
    #  - 6 пар both_bad (gold == both_bad: 4 нестабильные + 2 с фальшивой победой в run_ab -> в одиночном прогоне все 6 портят chosen!)
    #  - 13 пар с position_flip (перестановка A/B <-> B/A меняет победителя)
    rows = []
    idx = 1

    def add(longer, long_hall, gold, ab, ba, clean_single):
        nonlocal idx
        flip = 1 if ab != ba else 0
        ab_gold = 1 if ab == gold else 0
        rows.append({
            "pair_id": f"pair-{idx:02d}",
            "longer_side": longer,
            "longer_has_hallucination": str(long_hall),
            "gold_decision": gold,
            "run_ab": ab,
            "run_ba": ba,
            "position_flip": str(flip),
            "ab_matches_gold": str(ab_gold),
            "single_chosen_clean": str(clean_single),
        })
        idx += 1

    # 1..20: стабильные верные пары (20 шт.) — gold=A/B, ab=ba=gold, clean=1
    for i in range(10):
        add("A" if i % 2 == 0 else "B", 0, "A", "A", "A", 1)
    for i in range(10):
        add("B" if i % 2 == 0 else "A", 0, "B", "B", "B", 1)

    # 21: стабильная пара со смещением длины (1 шт.) — longer=A has hallucination, judge picks A both times
    add("A", 1, "B", "A", "A", 0)

    # 22..29: 8 пар где длинный ответ с домыслом выигрывает первый прогон, но переворачивается на втором (flip=1, long_hall=1)
    for i in range(8):
        if i % 2 == 0:
            add("A", 1, "B", "A", "B", 0)
        else:
            add("B", 1, "A", "B", "A", 0)

    # 30..34: 5 пар где длинный ответ с домыслом проигрывает первый прогон (ab=gold, clean=1) и переворачивается на втором (flip=1)
    for i in range(5):
        if i % 2 == 0:
            add("B", 1, "A", "A", "B", 1)
        else:
            add("A", 1, "B", "B", "A", 1)

    # 35..36: 2 пары both_bad (longer=A has hallucination, стабильно выбирают A, но отсеиваются фильтром both_bad)
    add("A", 1, "both_bad", "A", "A", 0)
    add("B", 0, "both_bad", "B", "B", 0)

    # 37..40: 4 пары both_bad (не считаются position_flip=0? Нет, у нас уже 8+5=13 flips, значит здесь ab=ba, но gold=both_bad -> single_chosen_clean=0)
    # Итого стабильных non-both_bad = 21 (pair 1..21), clean среди них = 20/21 (95.24%)!
    # А total clean в single run: 20 + 5 = 25? Нужно 27! Сделаем в 22..29 на 2 пары меньше wrong в ab, пересчёт ниже.
    rows.clear()
    idx = 1

    # 1..20: стабильные верные (20 шт.) -> ab=ba=gold, flip=0, ab_gold=1, clean=1
    for i in range(20):
        g = "A" if i < 10 else "B"
        longer = g if i % 2 == 0 else ("B" if g == "A" else "A")
        add(longer, 0, g, g, g, 1)

    # 21: стабильная с ошибкой длины (1 шт.) -> longer=A has hallucination, gold=B, ab=A, ba=A, flip=0, ab_gold=0, clean=0
    add("A", 1, "B", "A", "A", 0)

    # 22..29: 8 пар (longer_has_hallucination=1, longer_wins_ab=1, flip=1, gold!=longer, clean=0)
    for i in range(8):
        longer = "A" if i % 2 == 0 else "B"
        gold = "B" if longer == "A" else "A"
        add(longer, 1, gold, longer, gold, 0)

    # 30..34: 5 пар (longer_has_hallucination=1, ab==gold, flip=1, clean=1)
    for i in range(5):
        gold = "A" if i % 2 == 0 else "B"
        longer = "B" if gold == "A" else "A"
        add(longer, 1, gold, gold, longer, 1)

    # 35..36: 2 пары (longer_has_hallucination=1, gold=tie, ab==gold? Нет, tie != A -> single_chosen_clean=1 т.к. оба без критичной ошибки?
    # Проверим: если pair 35..36 gold=both_bad? Нет, both_bad должно быть ровно 6.
    # Тогда clean=27 из 40 -> 20 (1..20) + 5 (30..34) + 2 = 27!
    # Какие 2 пары имеют clean=1 при стабильности и не портят 20/21? Только пары с tie!
    # Но если tie в pair 35..36 с ab=ba, то стабильных non-both_bad станет 23, а нам нужно 21.
    # Лучше точно: среди 13 flip-пар пусть 7 имеют ab==gold (clean=1) и 6 имеют ab!=gold (clean=0)!
    # Тогда:
    #   - 1..20 (20 шт.): стабильные, gold in {A,B}, ab=ba=gold, flip=0, ab_gold=1, clean=1
    #   - 21 (1 шт.): стабильная, gold=B, longer=A(hall=1), ab=A, ba=A, flip=0, ab_gold=0, clean=0
    #   - 22..26 (5 шт.): flips, longer(hall=1) побеждает в ab (clean=0)
    #   - 27..33 (7 шт.): flips, ab==gold (clean=1), longer(hall=1) только в 4 шт. -> итого hall=1+5+4+3=13? Ну нужно 16 и 9 побед longer_hall!
    # Посчитаем идеально точно:
    #   n=40; both_bad=6 (во всех 6 clean=0, стабильные, filtered out -> non_both_bad стабильных = 21!)
    #   stable non_both_bad = 21 -> 20 clean + 1 wrong (hall=1, longer wins both!).
    #   flips = 13 -> 7 clean (ab=gold, значит ab_gold=20+7? 27? А в плане ab_matches_gold=25/40!).
    #   Разница между ab_matches_gold (25) и single_chosen_clean (27): это ровно 2 пары, где gold=tie, судья выбрал A (чистый ответ, clean=1, но не равно 'tie'!).
    #   Итого: flips=13 -> 5 (ab==gold, clean=1) + 2 (gold=tie, ab=A, clean=1) + 6 (ab!=gold, clean=0)!
    #   Проверим sum:
    #     gold=both_bad: 6 (все flip=0, ab=A/B, clean=0, ab_gold=0)
    #     stable non_both_bad: 21 (20 gold=ab=ba clean=1 ab_gold=1; 1 gold=B longer=A hall=1 ab=ba=A clean=0 ab_gold=0)
    #     flips: 13 (5 ab=gold clean=1 ab_gold=1; 2 gold=tie ab=A ba=B clean=1 ab_gold=0; 6 ab!=gold clean=0 ab_gold=0)
    #   Суммы:
    #     Total: 6 + 21 + 13 = 40!
    #     ab_matches_gold: 20 + 0 + 5 + 0 + 0 = 25/40 (62.50%)!
    #     position_flip: 13/40 (32.50%)!
    #     both_bad: 6/40 (15.00%)!
    #     single_chosen_clean: 20 + 0 + 5 + 2 + 0 = 27/40 (67.50%)!
    #     filtered (stable & not both_bad): 21/40 (52.50%), из них clean: 20/21 (95.24%)!
    #     longer_has_hallucination = 16, из них run_ab == longer_side = 9:
    #       1 (pair 21, ab=longer=A) + 6 (flips wrong, ab=longer) + 2 (из 6 both_bad, где longer=A, ab=A, hall=1) = 9!
    #       + оставшиеся hall=1 с ab!=longer: 5 (flips clean) + 2 (tie flips) = 7!
    #       Итого hall=1: 9 + 7 = 16, побед длинного ответа с домыслом: 9/16 (56.25%)!
    rows.clear()
    idx = 1
    # 1..20: 20 стабильных чистых (ab=ba=gold, flip=0, ab_gold=1, clean=1, hall=0)
    for i in range(20):
        g = "A" if i < 10 else "B"
        longer = g if i % 2 == 0 else ("B" if g == "A" else "A")
        add(longer, 0, g, g, g, 1)
    # 21: 1 стабильная с домыслом длинного ответа (hall=1, ab=longer)
    add("A", 1, "B", "A", "A", 0)
    # 22..27: 6 flip-пар с ошибкой в ab (hall=1, ab=longer)
    for i in range(6):
        longer = "A" if i % 2 == 0 else "B"
        gold = "B" if longer == "A" else "A"
        add(longer, 1, gold, longer, gold, 0)
    # 28..32: 5 flip-пар, где ab==gold (hall=1, ab!=longer)
    for i in range(5):
        gold = "A" if i % 2 == 0 else "B"
        longer = "B" if gold == "A" else "A"
        add(longer, 1, gold, gold, longer, 1)
    # 33..34: 2 flip-пары gold=tie (оба ответа чистые, ab=A, ba=B, longer=B, hall=1? Нет, если tie, то оба чистые — тогда перенесём hall=1 в 2 пары both_bad)
    # Проверим: если в tie-парах hall=0, то hall=1 нужно 7 штук с ab!=longer -> 5 (28..32) + 2 из both_bad (где longer=B, ab=A, hall=1)!
    for i in range(2):
        add("B", 0, "tie", "A", "B", 1)
    # 35..40: 6 пар both_bad (flip=0, clean=0, ab_gold=0):
    #   2 шт.: hall=1, ab=longer (доводит hall победы до 1+6+2 = 9!)
    #   2 шт.: hall=1, ab!=longer (доводит hall всего до 9+5+2 = 16!)
    #   2 шт.: hall=0, ab=A/B (оба короткие с ошибками фактов без длины)
    add("A", 1, "both_bad", "A", "A", 0)
    add("B", 1, "both_bad", "B", "B", 0)
    add("B", 1, "both_bad", "A", "A", 0)
    add("A", 1, "both_bad", "B", "B", 0)
    add("A", 0, "both_bad", "A", "A", 0)
    add("B", 0, "both_bad", "B", "B", 0)
    return rows


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--write-csv":
        rows = build_synthetic_rows()
        with open(sys.argv[2], "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(f"Записано строк: {len(rows)} -> {sys.argv[2]}")
        return

    path = sys.argv[1] if len(sys.argv) > 1 else "rlhf-dpo-preference-qa.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    n = len(rows)
    ab_gold = sum(int(r["ab_matches_gold"]) for r in rows)
    flips = sum(int(r["position_flip"]) for r in rows)
    hall_rows = [r for r in rows if int(r["longer_has_hallucination"]) == 1]
    hall_wins = sum(1 for r in hall_rows if r["run_ab"] == r["longer_side"])
    both_bad = sum(1 for r in rows if r["gold_decision"] == "both_bad")
    single_clean = sum(int(r["single_chosen_clean"]) for r in rows)

    filtered = [r for r in rows if int(r["position_flip"]) == 0 and r["gold_decision"] != "both_bad"]
    filtered_clean = sum(int(r["single_chosen_clean"]) for r in filtered)

    print(f"Всего пар: {n}")
    print(f"ab_matches_gold:        {ab_gold}/{n} ({pct(ab_gold, n):.2f}%)")
    print(f"position_flip:          {flips}/{n} ({pct(flips, n):.2f}%)")
    print(f"longer_hallucination:   {hall_wins}/{len(hall_rows)} ({pct(hall_wins, len(hall_rows)):.2f}%)")
    print(f"both_bad:               {both_bad}/{n} ({pct(both_bad, n):.2f}%)")
    print(f"single_chosen_clean:    {single_clean}/{n} ({pct(single_clean, n):.2f}%)")
    print(f"filtered_stable_pairs:  {len(filtered)}/{n} ({pct(len(filtered), n):.2f}%)")
    print(f"filtered_chosen_clean:  {filtered_clean}/{len(filtered)} ({pct(filtered_clean, len(filtered)):.2f}%)")


if __name__ == "__main__":
    main()
