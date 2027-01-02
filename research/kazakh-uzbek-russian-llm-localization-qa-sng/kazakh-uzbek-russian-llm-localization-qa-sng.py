#!/usr/bin/env python3
"""Воспроизводимый расчёт локализации корпоративных LLM для Казахстана и Узбекистана.
Запуск: python kazakh-uzbek-russian-llm-localization-qa-sng.py kazakh-uzbek-russian-llm-localization-qa-sng.csv
"""
import csv
import sys
from collections import defaultdict


def main(csv_path: str) -> None:
    by_mode = defaultdict(list)
    with open(csv_path, encoding='utf-8') as f:
        for r in csv.DictReader(f):
            by_mode[r['mode']].append({
                'segment': r['segment'],
                'pass': int(r['answer_pass']),
                'term': int(r['term_correct']),
                'cs': int(r['codeswitch_ok']),
                'law': int(r['locale_law_ok']),
            })

    summary = {}
    for mode in ('generic_ru_llm', 'sng_localized_qa'):
        rows = by_mode[mode]
        n = len(rows)
        ap = sum(x['pass'] for x in rows)
        tm = sum(x['term'] for x in rows)
        cs = sum(x['cs'] for x in rows)
        lw = sum(x['law'] for x in rows)
        summary[mode] = (ap, tm, cs, lw, n)
        print(f'MODE={mode} pass={ap}/{n} ({ap/n*100:.2f}%) term={tm}/{n} ({tm/n*100:.2f}%) cs={cs}/{n} ({cs/n*100:.2f}%) law={lw}/{n} ({lw/n*100:.2f}%)')
        for seg in ('kz_ru_mixed', 'uz_ru_mixed', 'sng_tax_terms'):
            srows = [x for x in rows if x['segment'] == seg]
            sap = sum(x['pass'] for x in srows)
            print(f'  segment={seg}: pass={sap}/{len(srows)} ({sap/len(srows)*100:.2f}%)')

    assert summary['generic_ru_llm'] == (23, 35, 36, 39, 48), f'Unexpected base: {summary["generic_ru_llm"]}'
    assert summary['sng_localized_qa'] == (46, 47, 47, 48, 48), f'Unexpected loc: {summary["sng_localized_qa"]}'
    print(f'PASS_GAIN_PP={(46/48 - 23/48)*100:.2f}')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit('Укажите путь к CSV')
    main(sys.argv[1])
