# Оценка фактичности RAG на русских регламентах

> **Площадка:** Habr.com · **Рекомендуемые хабы:** Машинное обучение, Искусственный интеллект, Тестирование IT-систем, Работа с данными
> **Формат:** Исследование (инженерный разбор с таблицами и воспроизводимостью, без рекламных штампов)
> **Антибан-регламент:** публикация не чаще 1 раза в 24 часа; сначала индексация оригинала на `andrai.ru`.
> **Канонический первоисточник:** https://andrai.ru/rag-faithfulness-ru.html

В синтетическом учебном протоколе проверки 8 ответов корпоративного русскоязычного RAG (32 атомарных утверждения) доля подтверждённых фактов составляет 81,25% (26 из 32). Однако строгую приёмку без единой ошибки проходят только 3 ответа из 8 (37,50%): 6 нарушений затронули 5 ответов (62,50%), и все они сосредоточены в числах, сроках и исключениях.

## Почему 81,25% по утверждениям скрывают сбой ответов

При проверке корпоративного RAG по регламентам важен не средний процент верных фраз, а безопасность целого ответа: даже одно искажённое ограничение делает инструкцию непригодной.

Для воспроизводимости без закрытых данных в rag-faithfulness-ru.csv собран синтетический учебный протокол: 8 ответов (ans-01–ans-08), по 4 атомарных утверждения в каждом. Расчёт выполнен автономным скриптом rag-faithfulness-ru.py.txt (Python 3.8+).

Механика расхождения совпадает с эффектом масштабирования выборки, разобранным в материале «Доля галлюцинаций RAG при проверке серий RAGTruth»: когда вердикт агрегируется по правилу «хотя бы одна ошибка», несколько промахов распределяются по разным ответам и резко снижают долю полностью надёжных выдач. В нашем учебном наборе безошибочными остались только ans-01, ans-03 и ans-07; ответы ans-02, ans-05, ans-06 и ans-08 содержат по одной ошибке, а ans-04 — сразу две.

**Сводные показатели синтетического протокола**

| Показатель | Точно | Доля |
| --- | --- | --- |
| Всего проверенных ответов | 8 | 100,00% |
| Всего атомарных утверждений | 32 | 100,00% |
| Подтверждено источником (supported) | 26 | 81,25% |
| Противоречит источнику (contradicted) | 4 | 12,50% |
| Не подтверждено в контексте (unverified) | 2 | 6,25% |
| Atom-level Faithfulness | 26/32 | 81,25% |
| Answer-level Strict Pass (без ошибок) | 3/8 | 37,50% |
| Answer-level Error Rate (≥1 ошибка) | 5/8 | 62,50% |

## Срез ошибок по типам утверждений

В регламентных текстах на русском языке утверждения неоднородны по риску. Общая формулировка процедуры редко искажается при пересказе, а вот числовой порог, срок согласования или оговорка «кроме» требуют буквального соответствия норме. В синтетическом протоколе каждый ответ содержит ровно по одному утверждению четырёх типов.

Во всех трёх критических классах — number, deadline и exception — фактичность составляет 75,00% (ошибки 25,00%), тогда как fact прошёл проверку на 100,00%. Для оценки ответов ИИ вывод прямой: общее среднее скрывает концентрацию сбоев в порогах, лимитах и сроках.

В классе number обе ошибки — прямые противоречия (contradicted). В deadline и exception по одной ошибке приходится на противоречие и по одной — на неподтверждённый домысел (unverified), который не ловится простой сверкой чисел.

**Распределение вердиктов по claim_type (n = 8 на каждый тип)**

| Тип | supp. | contr. | unver. | Ошибок | Error Rate | Faithfulness |
| --- | --- | --- | --- | --- | --- | --- |
| number | 6 | 2 | 0 | 2 | 25,00% | 75,00% |
| deadline | 6 | 1 | 1 | 2 | 25,00% | 75,00% |
| exception | 6 | 1 | 1 | 2 | 25,00% | 75,00% |
| fact | 8 | 0 | 0 | 0 | 0,00% | 100,00% |

## Методика разделения ответов на атомарные утверждения

Подход опирается на принцип атомарной декомпозиции, описанный в работе FActScore, и разметку типов галлюцинаций из корпуса RAGTruth. На практике при проверке фактов и верификации текстов длинный абзац на русском языке нельзя оценивать одним общим баллом — его разбивают на минимальные проверяемые тезисы по следующему правилу:

Во-первых, отделяют базовое правило от числового параметра (number): сумма, процент, коэффициент, лимит. Во-вторых, выносят временное ограничение в отдельную строку (deadline): рабочие или календарные дни, момент отсчёта события. В-третьих, фиксируют исключение или оговорку «кроме», «за исключением», «если иное не предусмотрено» как самостоятельный класс (exception). В-четвёртых, оставшееся описательное положение маркируют как fact.

Каждому тезису назначают ровно один вердикт по исходному фрагменту документа, извлечённого поиском. Если исходные PDF и сканы плохо распознаны, ошибки возникают ещё до генератора — поэтому в конвейере часто сначала требуется разметка документов и структуры регламентов. Статус supported означает строгое следование тексту (has_hallucination = 0), а contradicted и unverified кодируются как has_hallucination = 1 для жёсткого критерия приёмки.

## Ограничения синтетического протокола

Эта матрица — синтетическая учебная модель, а не статистика конкретной модели или отраслевой бенчмарк. На промышленной выборке для строгой приёмки нужны доверительные интервалы и фиксация версии базы знаний.

Протокол измеряет только верность контексту (faithfulness), но не полноту поиска (retrieval recall): если нужный пункт не попал в выдачу, генератор способен добавить unverified-деталь. Все утверждения здесь равновесны, хотя ошибка в сроке или сумме критичнее справочной неточности; в рабочем контуре разделяйте прямые противоречия и неподтверждённые тезисы.

## Воспроизводимый расчёт на Python

Скрипт использует только стандартную библиотеку Python 3.8+ (работает без сети):

```python
#!/usr/bin/env python3
"""Расчёт метрик фактичности RAG на синтетическом протоколе rag-faithfulness-ru.csv.

Только стандартная библиотека Python 3.8+, без доступа к сети.
Запуск: python rag-faithfulness-ru.py rag-faithfulness-ru.csv
"""

from collections import Counter, defaultdict
import csv
import sys

REQUIRED_COLUMNS = [
    "answer_id",
    "claim_id",
    "claim_type",
    "verdict",
    "has_hallucination",
]
CLAIM_TYPES = ["number", "deadline", "exception", "fact"]
VERDICTS = {"supported", "contradicted", "unverified"}


def main() -> int:
    csv_path = sys.argv[1] if len(sys.argv) > 1 else "rag-faithfulness-ru.csv"

    with open(csv_path, mode="r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != REQUIRED_COLUMNS:
            raise ValueError(
                f"Ожидались столбцы {REQUIRED_COLUMNS}, получены {reader.fieldnames}"
            )
        rows = list(reader)

    if not rows:
        raise ValueError("CSV пуст")

    verdict_counts: Counter = Counter()
    answer_has_error = defaultdict(bool)
    type_total: Counter = Counter()
    type_verdicts = {ctype: Counter() for ctype in CLAIM_TYPES}
    type_errors: Counter = Counter()

    for idx, row in enumerate(rows, start=2):
        answer_id = row["answer_id"].strip()
        claim_type = row["claim_type"].strip()
        verdict = row["verdict"].strip()
        hall_raw = row["has_hallucination"].strip()

        if claim_type not in CLAIM_TYPES:
            raise ValueError(f"Строка {idx}: неизвестный claim_type={claim_type!r}")
        if verdict not in VERDICTS:
            raise ValueError(f"Строка {idx}: неизвестный verdict={verdict!r}")
        expected_hall = "0" if verdict == "supported" else "1"
        if hall_raw != expected_hall:
            raise ValueError(
                f"Строка {idx}: has_hallucination={hall_raw!r} не согласовано с verdict={verdict!r}"
            )

        verdict_counts[verdict] += 1
        type_total[claim_type] += 1
        type_verdicts[claim_type][verdict] += 1
        is_error = int(hall_raw) == 1
        if is_error:
            type_errors[claim_type] += 1
            answer_has_error[answer_id] = True
        else:
            answer_has_error.setdefault(answer_id, False)

    total_answers = len(answer_has_error)
    total_claims = len(rows)
    supported = verdict_counts["supported"]
    contradicted = verdict_counts["contradicted"]
    unverified = verdict_counts["unverified"]

    answers_with_error = sum(1 for flag in answer_has_error.values() if flag)
    answers_str
# ... полный код доступен по ссылке ниже
```

## Первоисточники

- https://aclanthology.org/2024.acl-long.585/
- https://aclanthology.org/2023.emnlp-main.741/

---

Полная версия, интерактивные материалы и файлы для скачивания (CSV, BibTeX, Python): [https://andrai.ru/rag-faithfulness-ru.html](https://andrai.ru/rag-faithfulness-ru.html).

**Об AndrAI:** команда подготовки экспертных датасетов и мультимодальной разметки для компаний России и СНГ (тексты, изображения, видео, речь, документы OCR, 3D LiDAR; выдача в JSONL, COCO JSON, CVAT XML). Работа через платный пилот и согласованные критерии приёмки. Связь: info@andrai.ru · https://andrai.ru/
