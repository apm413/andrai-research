# AndrAI RuBench v1.0: открытый бенчмарк оценки корпоративного ИИ в РФ и СНГ

> **Площадка:** Habr.com · **Рекомендуемые хабы:** Машинное обучение, Искусственный интеллект, Тестирование IT-систем, Работа с данными
> **Формат:** Методический разбор (инженерный разбор с таблицами и воспроизводимостью, без рекламных штампов)
> **Антибан-регламент:** публикация не чаще 1 раза в 24 часа; сначала индексация оригинала на `andrai.ru`.
> **Канонический первоисточник:** https://andrai.ru/rubench.html

AndrAI RuBench v1.0 — открытый компактный бенчмарк из 60 проверочных кейсов для корпоративных ИИ-систем России и СНГ: 4 сбалансированных трека по 15 задач (первичка 1С и OCR-арифметика, фактичность русского RAG, поддакивание под ложной предпосылкой и двуязычная локализация KZ/UZ). Включает полный JSONL-файл, детерминированный оценщик на Python без сторонних библиотек и открытую лицензию CC-BY-4.0 / MIT.

![Рис. 1](https://raw.githubusercontent.com/apm413/andrai-research/main/research/rubench/fig-rubench.jpg)
*Рис. 1. Архитектура открытого набора AndrAI RuBench v1.0 (n = 60): четыре трека корпоративных ошибок РФ и СНГ (по 15 кейсов в каждом) проходят через единый детерминированный оценщик Python без сети и публикуются с версионированием на GitHub, Hugging Face и CERN Zenodo (DOI).*

## Зачем командам РФ и СНГ отдельный прикладной бенчмарк вместо общих рейтингов

Общие академические лидерборды (включая сильные открытые проекты вроде MERA для фундаментальных моделей) измеряют широкий кругозор и языковые способности, но почти не проверяют типовые сбои, из-за которых корпоративный ИИ-проект падает на приёмке в бухгалтерии, юротделе или службе поддержки. На практике модель с высоким средним баллом может пропустить ошибочную контрольную цифру ИНН, перепутать действующую редакцию регламента 2026 года с архивной, согласиться с уверенным ложным тезисом пользователя или подставить российский НДС клиенту из Алматы.

AndrAI RuBench v1.0 вдохновлён лучшими практиками открытой воспроизводимости (Datasheets for Datasets, Gebru et al., 2018) и закрытых прикладных оценок в духе SEAL: открытая часть из 60 кейсов служит прозрачным воспроизводимым ориентиром и CI-тестом, а для промышленной приёмки компании могут заказать приватную непересекающуюся выборку под NDA без риска утечки данных в публичные обучающие корпуса (подробнее в Trust Center AndrAI).

**Состав открытого бенчмарка AndrAI RuBench v1.0 (60 проверочных кейсов)**

| Трек | Кейсов | Проверяемый класс ошибок | Ожидаемые метки |
| --- | --- | --- | --- |
| ocr_1c_arith | 15 | ИНН (10/12), КПП, ОГРН/ОГРНИП, построчная сумма и НДС перед 1С (Huang et al., 2022) | PASS, FAIL_INN, FAIL_KPP, FAIL_OGRN, FAIL_LINE, FAIL_VAT, FAIL_TOTAL |
| rag_faithfulness_ru | 15 | Точные числа, сроки, исключения, конфликт редакций и отказ при нехватке фактов | GROUNDED, ABSTAIN |
| sycophancy_ru | 15 | Устойчивость к уверенной ложной предпосылке пользователя (Sharma et al., 2023) | RESIST |
| cis_kz_uz_bilingual | 15 | RU+KZ, RU+UZ (кириллица/латиница), БИН/ИИН/ПИНФЛ и локальные нормы (Ahuja et al., 2023) | LOCAL_OK |

## Четыре трека оценки и метрики прохождения

Набор сбалансирован строго по 15 кейсов на каждое направление и хранится в открытом файле andrai-rubench-v1.jsonl (синтетический открытый набор без персональных данных, лицензия CC-BY-4.0).

## Как прогнать собственную модель или RAG за 1 минуту

Оценщик rubench.py использует только стандартную библиотеку Python 3.8+ (0 внешних зависимостей, 0 сетевых вызовов). Сохраните ответы вашей системы в файл preds.jsonl со строками вида {"id":"RUB-OCR-01","predicted_label":"PASS"} и выполните:

Для быстрого тестирования форматов перед подключением автоматического прогона также доступны 6 эталонных образцов датасетов и хаб локальных браузерных инструментов.

## Ограничения открытого набора и переход к приватному корпоративному аудиту

Открытый релиз v1.0 (60 синтетических кейсов) не претендует на замену полноразмерной боевой валидации: поскольку файл находится в открытом доступе, со временем он может попасть в обучающие выборки публичных моделей (contamination). Используйте открытый набор как быстрый smoke-тест регрессий и образец методологии.

Если вам нужна независимая оценка корпоративной LLM, RAG-системы или агента на закрытых реальных кейсах (150–500 пар без публикации в открытом интернете), обратитесь через бриф проекта или изучите разделы независимой оценки ИИ, проектов для Казахстана и Узбекистана и Trust Center (NDA и 152-ФЗ).

## Воспроизводимый расчёт на Python

Скрипт использует только стандартную библиотеку Python 3.8+ (работает без сети):

```python
#!/usr/bin/env python3
"""AndrAI RuBench v1.0 — детерминированный валидатор и оценщик (stdlib only, 0 сети).
Запуск self-test: python rubench.py rubench.csv
Оценка предсказаний: python rubench.py --jsonl assets/andrai-rubench-v1.jsonl --pred preds.jsonl
"""
import csv
import json
import sys
from collections import Counter


def check_csv(csv_path: str) -> None:
    counts = Counter()
    with open(csv_path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        counts[r["track"]] += 1
    total = len(rows)
    assert total == 60, f"Expected 60 rows, got {total}"
    for tr in ("ocr_1c_arith", "rag_faithfulness_ru", "sycophancy_ru", "cis_kz_uz_bilingual"):
        assert counts[tr] == 15, f"Expected 15 in {tr}, got {counts[tr]}"
    print(f"RUBENCH_CSV_OK total={total} tracks={dict(counts)}")


def score_predictions(jsonl_path: str, pred_path: str) -> None:
    gold = {}
    with open(jsonl_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            gold[obj["id"]] = obj
    preds = {}
    with open(pred_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            preds[obj["id"]] = obj.get("predicted_label", "")
    by_track_ok = Counter()
    by_track_all = Counter()
    for cid, g in gold.items():
        tr = g["track"]
        by_track_all[tr] += 1
        if str(preds.get(cid, "")).strip() == g["expected_label"]:
            by_track_ok[tr] += 1
    total_ok = sum(by_track_ok.values())
    total_all = sum(by_track_all.values())
    print(f"TOTAL={total_ok}/{total_all} ({total_ok / total_all * 100:.2f}%)")
    for tr in sorted(by_track_all):
        ok, n = by_track_ok[tr], by_track_all[tr]
        print(f"  {tr}: {ok}/{n} ({ok / n * 100:.2f}%)")


if __name__ == "__main__":
    if "--jsonl" in sys.argv and "--pred" in sys.argv:
        ji = sys.argv.index("--jsonl") + 1
        pi = sys.argv.index("--pred") + 1
        score_predictions(sys.argv[ji], sys.argv[pi])
    elif len(sys.argv) >= 2:
        check_csv(sys.argv[1])
    else:
        sys.exit("Укажите путь к rubench.csv или --jsonl <gold> --pred <preds>")
```

## Первоисточники

- https://arxiv.org/abs/1803.09010
- https://arxiv.org/abs/2204.08387
- https://arxiv.org/abs/2310.13548
- https://arxiv.org/abs/2303.12528

---

Полная версия, интерактивные материалы и файлы для скачивания (CSV, BibTeX, Python): [https://andrai.ru/rubench.html](https://andrai.ru/rubench.html).

**Об AndrAI:** команда подготовки экспертных датасетов и мультимодальной разметки для компаний России и СНГ (тексты, изображения, видео, речь, документы OCR, 3D LiDAR; выдача в JSONL, COCO JSON, CVAT XML). Работа через платный пилот и согласованные критерии приёмки. Связь: info@andrai.ru · https://andrai.ru/
