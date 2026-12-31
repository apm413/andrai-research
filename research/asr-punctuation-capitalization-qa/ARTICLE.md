# Оценка пунктуации и регистра (PC) в расшифровках для LLM

> **Площадка:** Habr.com · **Рекомендуемые хабы:** Машинное обучение, Искусственный интеллект, Тестирование IT-систем, Работа с данными
> **Формат:** Методический разбор (инженерный разбор с таблицами и воспроизводимостью, без рекламных штампов)
> **Антибан-регламент:** публикация не чаще 1 раза в 24 часа; сначала индексация оригинала на `andrai.ru`.
> **Канонический первоисточник:** https://andrai.ru/asr-punctuation-capitalization-qa.html

В синтетическом учебном протоколе из 40 межсловных позиций русской деловой речи (по 10 эталонных точек, запятых, вопросительных знаков и позиций без знака) сводный Micro-F1 пунктуации равен 71,43% (Macro-F1 = 70,95%). Однако на редких вопросительных знаках полнота падает до 50,00% (5/10), а совместное совпадение знака и регистра (punct+cap) составляет лишь 26/40 (65,00%); в 7/30 (23,33%) пунктуационных позиций и в 4/10 (40,00%) вопросов искажается смысл для LLM.

## Почему нулевой WER не спасает суммаризацию звонка в LLM

При классической оценке распознавания речи (ASR) текст приводят к нижнему регистру и удаляют все знаки препинания. Такой нормализованный WER полезен для акустической модели, но полностью слеп к слою пунктуации и регистра (Punctuation & Capitalization, PC). Между тем в современных пайплайнах расшифровка попадает напрямую в LLM-суммаризатор, извлечение договорённостей и базу знаний RAG.

В файле asr-punctuation-capitalization-qa.csv разобраны 40 позиций (p01–p40): 10 точек (PERIOD), 10 запятых (COMMA), 10 вопросительных знаков (QUESTION) и 10 позиций без знака (NONE), плюс бинарный эталон заглавной буквы следующего слова (gold_cap / pred_cap). Автономный скрипт asr-punctuation-capitalization-qa.py.txt (Python 3.8+) рассчитывает Precision, Recall, F1, Macro-F1, Micro-F1 и долю искажений смысла.

**Метрики пунктуации и регистра (PC) на 40 межсловных позициях**

| Класс / срез | TP / FP / FN | Precision | Recall | F1 |
| --- | --- | --- | --- | --- |
| Точка (PERIOD, n=10) | 8 / 3 / 2 | 72,73% | 80,00% | 76,19% |
| Запятая (COMMA, n=10) | 7 / 3 / 3 | 70,00% | 70,00% | 70,00% |
| Вопрос (QUESTION, n=10) | 5 / 0 / 5 | 100,00% | 50,00% | 66,67% |
| Сводно PC (Micro) | 20 / 6 / 10 | 76,92% | 66,67% | 71,43% |
| Регистр (CAPITAL) | 13 / 1 / 7 | 92,86% | 65,00% | 76,47% |

## Как пропущенная точка или «?» переворачивают договорённость в LLM

Самая дорогая ошибка в протоколе — низкая полнота класса QUESTION: Precision = 100,00%, но Recall = 50,00%. Модель дважды заменяет вопросительный знак на точку (p26, p27) и трижды не ставит знак вообще (p28–p30). Для суммаризатора LLM фраза «Счёт закрываем до пятницы.» вместо «Счёт закрываем до пятницы?» превращает открытый вопрос клиента в подтверждённое обязательство.

Аналогично срабатывает сбой на границах с отрицанием (p09, p10). Если в устной речи точка потеряна перед словом «нет» или «не будем», два предложения склеиваются: «Условие принимаем нет скидку не согласовали». В сумме искажения смысла отмечены в 7/40 (17,50%) всех позиций, в 7/30 (23,33%) позиций с эталонными знаками и в 4/10 (40,00%) вопросительных границ. Это усиливает риски, уже разобранные в наших статьях про скрытую долю сбойных реплик в Golos Crowd и сравнение WER и DER.

## Зачем отдельно контролировать регистр (CAPITAL) перед RAG

В протоколе у класса CAPITAL высокая точность (92,86%), но низкая полнота (65,00%, FN = 7). При передаче такой расшифровки в корпоративную базу знаний страдают сразу три этапа:

Дополнительную путаницу вносят перебивания и фоновый шум, которые сбивают интонационную паузу модели PC; как принимать такие участки, разобрано в материале о приёмке аудио с перебиваниями и SNR.

## Как включать пунктуацию и регистр в ТЗ на разметку речи

В проектах по сбору и разметке аудио для ASR сразу закрепите в инструкции, какой слой нужен бизнесу: «акустический» текст (строчный, без пунктуации — для обучения CTC/RNNT) или «литературный/презентационный» (с точками, запятыми, вопросительными знаками и регистром — для LLM и RAG). Хранение обоих вариантов в JSONL предотвращает конфликты при приёмке.

Согласовать правила, объёмы и критерии контроля можно в разделе контроля качества AndrAI, в каталоге услуг или через бриф по речевым данным.

## Воспроизводимый расчёт на Python

Скрипт использует только стандартную библиотеку Python 3.8+ (работает без сети):

```python
#!/usr/bin/env python3
"""Воспроизводимая оценка пунктуации и регистра (PC) для расшифровок ASR (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def prf(tp, fp, fn):
    p = tp / (tp + fp) if (tp + fp) else 0.0
    r = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * p * r / (p + r)) if (p + r) else 0.0
    return p * 100.0, r * 100.0, f1 * 100.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "asr-punctuation-capitalization-qa.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    punct_classes = ("PERIOD", "COMMA", "QUESTION")
    f1s = []
    sum_tp = sum_fp = sum_fn = 0
    print(f"Positions: {n}")
    for cls in punct_classes:
        tp = sum(1 for r in rows if r["gold_punct"] == cls and r["pred_punct"] == cls)
        fp = sum(1 for r in rows if r["gold_punct"] != cls and r["pred_punct"] == cls)
        fn = sum(1 for r in rows if r["gold_punct"] == cls and r["pred_punct"] != cls)
        sum_tp += tp
        sum_fp += fp
        sum_fn += fn
        p, rec, f1 = prf(tp, fp, fn)
        f1s.append(f1)
        print(f"{cls:9s} TP={tp:2d} FP={fp:2d} FN={fn:2d} | P={p:6.2f}% R={rec:6.2f}% F1={f1:6.2f}%")

    mp, mr, mf = prf(sum_tp, sum_fp, sum_fn)
    macro_f1 = sum(f1s) / len(f1s)
    print(f"MICRO(PC) TP={sum_tp:2d} FP={sum_fp:2d} FN={sum_fn:2d} | P={mp:6.2f}% R={mr:6.2f}% F1={mf:6.2f}%")
    print(f"MACRO-F1 (PERIOD/COMMA/QUESTION): {macro_f1:.2f}%")

    cap_tp = sum(1 for r in rows if int(r["gold_cap"]) == 1 and int(r["pred_cap"]) == 1)
    cap_fp = sum(1 for r in rows if int(r["gold_cap"]) == 0 and int(r["pred_cap"]) == 1)
    cap_fn = sum(1 for r in rows if int(r["gold_cap"]) == 1 and int(r["pred_cap"]) == 0)
    cp, cr, cf = prf(cap_tp, cap_fp, cap_fn)
    print(f"CAPITAL   TP={cap_tp:2d} FP={cap_fp:2d} FN={cap_fn:2d} | P={cp:6.2f}% R={cr:6.2f}% F1={cf:6.2f}%")

    exact_all = sum(1 for r in rows if r["gold_punct"] == r["pred_punct"] and r["gold_cap"] == r["pred_cap"])
    flips = sum(int(r["meaning_flip"]) for r in rows)
    punct_rows = [r for r in rows if r["gold_punct"] in punct_classes]
    flips_q = sum(int(r["meaning_flip"]) for r in rows if r["gold_punct"] == "QUESTION")
    print(f"Joint exact (punct+cap): {exact_all}/{n} ({pct(exact_all, n):.2f}%)")
    print(f"Meaning flips: {flips}/{n} ({pct(flips, n):.2f}%) | of punct-gold={flips}/{len(punct_rows)} ({pct(flips, len(punct_rows)):.2f}%) | on QUESTION={flips_q}/10 ({pct(flips_q, 10):.2f}%)")


if __name__ == "__main__":
    main()
```

## Первоисточники

- https://arxiv.org/abs/2310.02943
- https://arxiv.org/abs/1908.02404

---

Полная версия, интерактивные материалы и файлы для скачивания (CSV, BibTeX, Python): [https://andrai.ru/asr-punctuation-capitalization-qa.html](https://andrai.ru/asr-punctuation-capitalization-qa.html).

**Об AndrAI:** команда подготовки экспертных датасетов и мультимодальной разметки для компаний России и СНГ (тексты, изображения, видео, речь, документы OCR, 3D LiDAR; выдача в JSONL, COCO JSON, CVAT XML). Работа через платный пилот и согласованные критерии приёмки. Связь: info@andrai.ru · https://andrai.ru/
