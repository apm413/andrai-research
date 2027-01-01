# Оценка визуального граундинга VLM: когда верный ответ указывает не туда

> **Площадка:** Habr.com · **Рекомендуемые хабы:** Машинное обучение, Computer Vision, Анализ и проектирование систем, Тестирование IT-систем
> **Формат:** Методический разбор (инженерный разбор с таблицами и воспроизводимостью, без рекламных штампов)
> **Антибан-регламент:** публикация не чаще 1 раза в 24 часа; сначала индексация оригинала на `andrai.ru`.
> **Канонический первоисточник:** https://andrai.ru/vlm-bounding-box-grounding-eval.html

В синтетическом учебном протоколе из 30 ответов визуально-языковой модели (VLM) текстовая точность выглядит высокой: 24/30 (80,00%). Однако проверка доказательных координат (visual grounding) резко снижает планку: Box Acc@0.50 = 16/30 (53,33%), Box Acc@0.75 = 8/30 (26,67%), а сквозная метрика Grounded@0.50 равна 16/30 (53,33%). В 8/24 (33,33%) верных текстовых ответов модель обводит неверную область, а в 10/30 (33,33%) всех кейсов рамка указывает на соседний объект.

## Почему 80% верных ответов VLM нельзя принять без проверки координат

Когда мультимодальную модель просят найти дефект на детали, итоговую строку в плотном скане или предупреждающий значок на схеме, одного текстового ответа «Да, скол есть» недостаточно. Чтобы инженер мог быстро перепроверить вывод, VLM должна вернуть точную рамку (bounding box) доказательной области — то есть выполнить visual grounding.

В файле vlm-bounding-box-grounding-eval.csv собраны 30 учебных проверок (v01–v30) трёх типов: крупные одиночные объекты (large_isolated), плотные ячейки таблиц (dense_table_cell) и мелкие дефекты/иконки (small_defect_icon). Автономный скрипт vlm-bounding-box-grounding-eval.py.txt (Python 3.8+) считает текстовую точность, точность рамок на порогах 0,50 и 0,75, сквозную Grounded@0.50 и долю промахов в соседний элемент.

**Сравнение Text-only, Box Acc и Grounded Accuracy на 30 ответах VLM**

| Тип целевого объекта | Текст верен | IoU >= 0,50 | IoU >= 0,75 | Grounded@0.50 | В соседний объект |
| --- | --- | --- | --- | --- | --- |
| Крупный одиночный (large_isolated, n=10) | 9/10 (90%) | 8/10 (80%) | 5/10 (50%) | 8/10 (80%) | 2 |
| Плотная таблица (dense_table_cell, n=10) | 8/10 (80%) | 5/10 (50%) | 2/10 (20%) | 5/10 (50%) | 4 |
| Мелкий дефект (small_defect_icon, n=10) | 7/10 (70%) | 3/10 (30%) | 1/10 (10%) | 3/10 (30%) | 4 |
| Итого (n=30) | 24/30 (80,00%) | 16/30 (53,33%) | 8/30 (26,67%) | 16/30 (53,33%) | 10/30 (33,33%) |

## Ловушка «соседней рамки»: почему модель попадает рядом

Главный класс ошибок на плотных страницах (dense_table_cell) и мелких индикаторах (small_defect_icon) — это не пустая рамка, а перескок на визуально похожий соседний элемент (neighbor_box_hit = 1 в 10/30 = 33,33% случаев). Например, VLM верно читает сумму «14 800 ₽» из общего контекста счета, но рисует прямоугольник на строке строкой выше или на похожей ячейке в соседней колонке.

Это прямой визуальный аналог подмены пункта в текстовом RAG (см. проверку ссылок и цитат по ALCE) и сбоев чтения диаграмм в разборе галлюцинаций VLM на графиках.

## Зачем смотреть одновременно IoU 0,50 и IoU 0,75

Как мы уже показывали на COCO val2017 в статье влияния сдвига рамки на IoU, переход от 0,50 к 0,75 вдвое строже к точности границ. В протоколе для VLM это обрушивает Box Acc с 53,33% (16/30) до 26,67% (8/30), а на мелких дефектах — до 1/10 (10%). Если ваша система автоматически вырезает кроп по координатам VLM для дальнейшей проверки, порога 0,50 часто недостаточно: половина нужного дефекта оказывается за краем вырезки.

## Как заказывать разметку и оценку VLM с граундингом

В проектах по оценке ответов ИИ и 2D-разметке изображений просите фиксировать не только текстовый эталон, но и bbox целевой области в единых нормализованных или пиксельных координатах (обязательно проверяя границы и формат через наш валидатор YOLO ↔ COCO). Для сканов и таблиц дополняйте проверку схемой из раздела разметки документов для OCR.

Согласовать тестовую выборку под вашу VLM можно через услуги AndrAI, контроль качества или бриф проекта.

## Воспроизводимый расчёт на Python

Скрипт использует только стандартную библиотеку Python 3.8+ (работает без сети):

```python
#!/usr/bin/env python3
"""Воспроизводимая оценка визуального граундинга VLM (Text-only против Box IoU и Grounded Acc, без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "vlm-bounding-box-grounding-eval.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    for ttype in ("large_isolated", "dense_table_cell", "small_defect_icon"):
        sub = [r for r in rows if r["target_type"] == ttype]
        ns = len(sub)
        txt = sum(int(r["text_answer_correct"]) for r in sub)
        b50 = sum(1 for r in sub if float(r["box_iou"]) >= 0.50)
        b75 = sum(1 for r in sub if float(r["box_iou"]) >= 0.75)
        gr = sum(1 for r in sub if int(r["text_answer_correct"]) == 1 and float(r["box_iou"]) >= 0.50)
        nb = sum(int(r["neighbor_box_hit"]) for r in sub)
        print(
            f"{ttype:18s} n={ns:2d} | text={txt}/{ns} ({pct(txt, ns):.0f}%) "
            f"| IoU>=0.50={b50}/{ns} ({pct(b50, ns):.0f}%) "
            f"| IoU>=0.75={b75}/{ns} ({pct(b75, ns):.0f}%) "
            f"| Grounded={gr}/{ns} ({pct(gr, ns):.0f}%) | neighbor={nb}"
        )
    txt_all = sum(int(r["text_answer_correct"]) for r in rows)
    b50_all = sum(1 for r in rows if float(r["box_iou"]) >= 0.50)
    b75_all = sum(1 for r in rows if float(r["box_iou"]) >= 0.75)
    gr_all = sum(1 for r in rows if int(r["text_answer_correct"]) == 1 and float(r["box_iou"]) >= 0.50)
    nb_all = sum(int(r["neighbor_box_hit"]) for r in rows)
    false_ground = sum(1 for r in rows if int(r["text_answer_correct"]) == 1 and float(r["box_iou"]) < 0.50)
    print("-" * 92)
    print(f"TOTAL Text-only Acc:   {txt_all}/{n} ({pct(txt_all, n):.2f}%)")
    print(f"TOTAL Box Acc@0.50:    {b50_all}/{n} ({pct(b50_all, n):.2f}%)")
    print(f"TOTAL Box Acc@0.75:    {b75_all}/{n} ({pct(b75_all, n):.2f}%)")
    print(f"TOTAL Grounded@0.50:   {gr_all}/{n} ({pct(gr_all, n):.2f}%)")
    print(f"Right text, WRONG box: {false_ground}/{n} ({pct(false_ground, n):.2f}%) | of right text={false_ground}/{txt_all} ({pct(false_ground, txt_all):.2f}%)")
    print(f"Neighbor box misses:   {nb_all}/{n} ({pct(nb_all, n):.2f}%)")


if __name__ == "__main__":
    main()
```

## Первоисточники

- https://aclanthology.org/D14-1086/
- https://arxiv.org/abs/1608.00272

---

Полная версия, интерактивные материалы и файлы для скачивания (CSV, BibTeX, Python): [https://andrai.ru/vlm-bounding-box-grounding-eval.html](https://andrai.ru/vlm-bounding-box-grounding-eval.html).

**Об AndrAI:** команда подготовки экспертных датасетов и мультимодальной разметки для компаний России и СНГ (тексты, изображения, видео, речь, документы OCR, 3D LiDAR; выдача в JSONL, COCO JSON, CVAT XML). Работа через платный пилот и согласованные критерии приёмки. Связь: info@andrai.ru · https://andrai.ru/
