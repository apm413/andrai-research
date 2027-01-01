# Провал AP на редких классах дефектов при дисбалансе датасета 100:1

> **Площадка:** Habr.com · **Рекомендуемые хабы:** Машинное обучение, Computer Vision, Анализ и проектирование систем, Тестирование IT-систем
> **Формат:** Методический разбор (инженерный разбор с таблицами и воспроизводимостью, без рекламных штампов)
> **Антибан-регламент:** публикация не чаще 1 раза в 24 часа; сначала индексация оригинала на `andrai.ru`.
> **Канонический первоисточник:** https://andrai.ru/cv-long-tail-rare-class-ap-collapse.html

Проверяемая гипотеза: в промышленной видеоаналитике частые косметические дефекты (пятна, царапины) доминируют в обучении в соотношении 100:1 над редкими аварийными классами (микротрещины, расслоение, прожог). При стандартной кросс-энтропии взвешенный wAP создаёт опасную иллюзию готовности модели. В синтетическом учебном протоколе (9 классов, 3 330 объектов train, 420 val) базовое обучение uniform_ce даёт wAP = 78,43%, но обваливает Tail-AP до 15,00% (пропуск 25/30 = 83,33% критических дефектов). Повторная выборка RFS поднимает Tail-AP до 36,33% (FN 18/30), однако теряет 3,00 п.п. на частых классах. Стратифицированный добор с ребалансом градиентов (Seesaw / EFL) выводит Tail-AP на 69,67% (+54,67 п.п., ×4,64), снижая пропуски до 6/30 (20,00%) при Head-AP = 88,00%.

![Рис. 1](https://raw.githubusercontent.com/apm413/andrai-research/main/research/cv-long-tail-rare-class-ap-collapse/fig-cv-long-tail-rare-class-ap-collapse.jpg)
*Рис. 1. Распределение классов 100:1 и коллапс Tail-AP на редких аварийных дефектах. Панель A: на каждые 3 000 объектов частых классов (Head) приходится 300 средних (Med) и всего 30 редких (Tail). Панель B: при стандартном Uniform CE метрика wAP = 78.4% (78,43%) маскирует обвал Tail-AP = 15.0% (пропуски FN 25/30 = 83,33%); стратификация с ребалансом градиентов (Stratified) поднимает Tail-AP до 69.7% (69,67%, FN 6/30 = 20,00%) (синтетический учебный протокол).*

## Почему редкий дефект «тонет» в градиентах частых классов

В многоклассовом детекторе каждый экземпляр частого класса (head) работает не только как положительный пример для себя, но и как отрицательный пример (negative sample) для всех остальных категорий. Когда в обучающей выборке на 1 000 царапин приходится всего 10 микротрещин, хвост получает в сто раз меньше положительных градиентов и постоянно штрафуется как фон. В результате классификатор сдвигает пороги уверенности так, что редкий аварийный дефект либо пропускается, либо перекрашивается в ближайший частый класс.

Формальная постановка метрик: различайте макро-среднее mAP = (1/C) · Σ AP_c, взвешенное по числу объектов wAP = (Σ n_c · AP_c) / Σ n_c и хвостовое Tail-AP = mean_{c ∈ tail}(AP_c). Иллюзия благополучия измеряется разрывом Δ_illusion = wAP − Tail-AP, а операционный риск линии — долей пропущенных критических дефектов FN_tail / N_tail.

**Сравнение стратегий обучения и выборки по бакетам head, medium и tail**

| Бакет / Метрика | Uniform CE (AP / FN) | Oversample RFS (AP / FN) | Stratified + Balance (AP / FN) |
| --- | --- | --- | --- |
| head (3 000 train, 300 val) | 89,00% / 24 (8,00%) | 86,00% / 33 (11,00%) | 88,00% / 27 (9,00%) |
| medium (300 train, 90 val) | 64,33% / 30 (33,33%) | 69,67% / 24 (26,67%) | 76,33% / 17 (18,89%) |
| tail (30 train, 30 val) | 15,00% / 25 (83,33%) | 36,33% / 18 (60,00%) | 69,67% / 6 (20,00%) |
| Макро mAP (все 9 классов) | 56,11% | 64,00% | 78,00% |
| Взвешенный wAP (420 val) | 78,43% | 78,95% | 84,19% |
| Разрыв wAP − mAP | +22,32 п.п. | +14,95 п.п. | +6,19 п.п. |

## Контролируемая абляция: Uniform CE против RFS и Stratified + Seesaw/EFL

В таблице cv-long-tail-rare-class-ap-collapse.csv описаны 9 промышленных классов в трёх бакетах: head (scratch, stain, dent — по 1 000 train и 100 val), medium (burr, chip, corrosion — по 100 / 30) и tail (hairline_crack, delamination, short_burn — по 10 / 10). Итоговая пропорция head:tail = 1000:10 = 100:1 (всего 3 330 train и 420 val).

Ключевой вывод для руководителя ML-команды: в режиме uniform_ce разница между отчётным wAP и реальным качеством на авариях составляет 63,43 п.п. (78,43% против 15,00%). Простой дубляж кадров RFS даёт прирост +21,33 п.п. (×2,42), но платит просадкой Head-AP на −3,00 п.п. (рост пропусков частых дефектов с 24/300 до 33/300). Сочетание стратифицированного добора новых редких сцен с ребалансом градиентов сокращает общие пропуски с 79/420 (18,81%) до 50/420 (11,90%) и поднимает Tail-AP в 4,64 раза (+54,67 п.п.) при потере всего −1,00 п.п. на частых классах.

**Типовые дефекты обучения и приёмки на длиннохвостых датасетах**

| Режим отказа | Причина | Как предотвратить |
| --- | --- | --- |
| weighted_map_illusion | Частые классы доминируют в wAP и маскируют обвал аварийных категорий | Фиксировать раздельные SLA для head, medium и tail-бакетов |
| negative_gradient_crush | Огромный поток примеров head подавляет логиты редких классов как фон | Применять Seesaw Loss или Equalized Focal Loss |
| rfs_copy_overfit | Многократный повтор одних и тех же 10 редких кадров запоминает фон, а не дефект | Добирать разнообразные сцены через целевой сбор и active learning |
| tiny_val_noise | На 10 объектах валидации один пропуск двигает AP на 10 п.п. | Увеличивать долю редких классов именно в закрытом тестовом наборе |

## Таксономия режимов отказа при дисбалансе классов

## Опора на LVIS, Focal Loss, Seesaw и EFL и практика AndrAI

Фундаментальное подавление редких и фоновых примеров в плотной детекции рассмотрено в работе Focal Loss (Lin et al., ICCV 2017, arXiv:1708.02002). Постановка крупномасштабного длиннохвостого бенчмарка и метрики по группам частот описаны в LVIS (Gupta et al., CVPR 2019, arXiv:1908.03195). Динамическая компенсация отрицательных градиентов предложена в Seesaw Loss (Wang et al., CVPR 2021, arXiv:2008.10032), а адаптивная модуляция по каждой категории для плотных детекторов — в Equalized Focal Loss (Li et al., CVPR 2022, arXiv:2201.02593).

Чтобы собрать редкие аварийные сценарии, выполнить стратифицированную разметку и настроить поклассовую приёмку, перейдите в отраслевой раздел промышленной видеоаналитики, посмотрите услуги разметки изображений и видео или запустите пилот с отчётом. Смежные разборы: миграция таксономии классов CV v1 → v2, влияние сдвига рамки на IoU, входной фильтр смаза и бликов и валидатор выгрузок YOLO и COCO.

## Воспроизводимый расчёт на Python

Скрипт использует только стандартную библиотеку Python 3.8+ (работает без сети):

```python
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
    bal_head = mean([float(r["stratified_balanced_ap"]) f
# ... полный код доступен по ссылке ниже
```

## Первоисточники

- https://arxiv.org/abs/1708.02002
- https://arxiv.org/abs/1908.03195
- https://arxiv.org/abs/2008.10032
- https://arxiv.org/abs/2201.02593

---

Полная версия, интерактивные материалы и файлы для скачивания (CSV, BibTeX, Python): [https://andrai.ru/cv-long-tail-rare-class-ap-collapse.html](https://andrai.ru/cv-long-tail-rare-class-ap-collapse.html).

**Об AndrAI:** команда подготовки экспертных датасетов и мультимодальной разметки для компаний России и СНГ (тексты, изображения, видео, речь, документы OCR, 3D LiDAR; выдача в JSONL, COCO JSON, CVAT XML). Работа через платный пилот и согласованные критерии приёмки. Связь: info@andrai.ru · https://andrai.ru/
