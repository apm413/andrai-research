#!/usr/bin/env python3
"""Воспроизводимый расчёт 3D-разметки LiDAR для складских роботов и погрузчиков.
Запуск: python lidar-warehouse-robotics-forklift-3d-dataset-ru.py lidar-warehouse-robotics-forklift-3d-dataset-ru.csv
"""
import csv
import sys
from collections import defaultdict


def main(csv_path: str) -> None:
    by_mode = defaultdict(list)
    with open(csv_path, encoding='utf-8') as f:
        for r in csv.DictReader(f):
            by_mode[r['mode']].append({
                'obj_class': r['obj_class'],
                'tp': int(r['tp']),
                'fp': int(r['fp_ghost']),
                'fn': int(r['fn']),
                'sp': int(r['safety_pass']),
                'yaw': float(r['yaw_err_deg']),
            })

    summary = {}
    for mode in ('road_guideline_3d', 'warehouse_aisle_3d'):
        rows = by_mode[mode]
        n = len(rows)
        tp = sum(x['tp'] for x in rows)
        fp = sum(x['fp'] for x in rows)
        fn = sum(x['fn'] for x in rows)
        sp = sum(x['sp'] for x in rows)
        avg_yaw = sum(x['yaw'] for x in rows) / n
        prec = tp / (tp + fp)
        rec = tp / (tp + fn)
        f1 = 2 * prec * rec / (prec + rec)
        summary[mode] = (tp, fp, fn, sp, round(avg_yaw, 2))
        print(f'MODE={mode} tp={tp}/{n} rec={rec*100:.2f}% fp={fp} prec={prec*100:.2f}% f1={f1*100:.2f}% safety={sp}/{n} ({sp/n*100:.2f}%) yaw={avg_yaw:.2f}')
        for cls in ('pallet_fork_pocket', 'warehouse_worker', 'rack_upright_beam'):
            crows = [x for x in rows if x['obj_class'] == cls]
            csp = sum(x['sp'] for x in crows)
            print(f'  class={cls}: safety={csp}/{len(crows)} ({csp/len(crows)*100:.2f}%)')

    assert summary['road_guideline_3d'] == (33, 12, 15, 29, 5.40), f'Unexpected road: {summary["road_guideline_3d"]}'
    assert summary['warehouse_aisle_3d'] == (47, 1, 1, 47, 1.65), f'Unexpected wh: {summary["warehouse_aisle_3d"]}'
    print(f'SAFETY_GAIN_PP={(47/48 - 29/48)*100:.2f}')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit('Укажите путь к CSV')
    main(sys.argv[1])
