#!/usr/bin/env python3
"""Воспроизводимый расчёт готовности первичных документов (УПД, ТОРГ-12, счета) к проведению в 1С.
Запуск: python ocr-1c-erp-primary-accounting-docs-dataset-ru.py ocr-1c-erp-primary-accounting-docs-dataset-ru.csv
"""
import csv
import sys
from collections import defaultdict


def main(csv_path: str) -> None:
    by_mode = defaultdict(list)
    with open(csv_path, encoding='utf-8') as f:
        for r in csv.DictReader(f):
            by_mode[r['mode']].append({
                'doc_id': r['doc_id'],
                'doc_type': r['doc_type'],
                'total_fields': int(r['total_fields']),
                'fields_correct': int(r['fields_correct']),
                'inn_kpp_err': int(r['inn_kpp_err']),
                'line_arith_err': int(r['line_arith_err']),
                'vat_total_err': int(r['vat_total_err']),
                'ready_for_1c': int(r['ready_for_1c']),
            })

    summary = {}
    for mode in ('raw_ocr_only', 'arith_1c_gate'):
        rows = by_mode[mode]
        n = len(rows)
        tf = sum(x['total_fields'] for x in rows)
        fc = sum(x['fields_correct'] for x in rows)
        inn = sum(x['inn_kpp_err'] for x in rows)
        lin = sum(x['line_arith_err'] for x in rows)
        vat = sum(x['vat_total_err'] for x in rows)
        rdy = sum(x['ready_for_1c'] for x in rows)
        summary[mode] = (fc, tf, rdy, n, inn, lin, vat)
        print(f'MODE={mode} fields={fc}/{tf} ({fc/tf*100:.2f}%) ready={rdy}/{n} ({rdy/n*100:.2f}%) inn={inn} line={lin} vat={vat}')
        for dt in ('upd', 'torg12', 'invoice'):
            drows = [x for x in rows if x['doc_type'] == dt]
            drdy = sum(x['ready_for_1c'] for x in drows)
            print(f'  doc_type={dt}: {drdy}/{len(drows)} ({drdy/len(drows)*100:.2f}%)')

    assert summary['raw_ocr_only'] == (340, 360, 19, 36, 7, 8, 5), f'Unexpected raw: {summary["raw_ocr_only"]}'
    assert summary['arith_1c_gate'] == (359, 360, 35, 36, 0, 1, 0), f'Unexpected gate: {summary["arith_1c_gate"]}'
    gain = (35 / 36 - 19 / 36) * 100
    print(f'READY_GAIN_PP={gain:.2f}')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit('Укажите путь к CSV')
    main(sys.argv[1])
