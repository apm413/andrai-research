# Execution Accuracy против Exact Match при оценке Text-to-SQL агентов

> **Площадка:** Habr.com · **Рекомендуемые хабы:** Машинное обучение, Искусственный интеллект, Тестирование IT-систем, Работа с данными
> **Формат:** Методический разбор (инженерный разбор с таблицами и воспроизводимостью, без рекламных штампов)
> **Антибан-регламент:** публикация не чаще 1 раза в 24 часа; сначала индексация оригинала на `andrai.ru`.
> **Канонический первоисточник:** https://andrai.ru/rag-sql-text2sql-execution-accuracy.html

При приёмке Text-to-SQL агентов команды часто попадают в двойную ловушку. Строгое синтаксическое совпадение Exact Match (EM) наказывает рабочие запросы с другими алиасами и CTE — в синтетическом учебном протоколе (40 запросов × 4 категории сложности) EM составил лишь 13/40 (32,50%) (12 ложных отказов). Но и наивная Execution Accuracy (EX) на одной тестовой базе завышает качество до 31/40 (77,50%), пропуская 6 тихих бизнес-ошибок: честная проверка по краевым случаям (EX_strict) даёт 25/40 (62,50%), а на блоке NULL и часовых поясов падает до 3/10 (30,00%).

## Разрыв между синтаксисом, выполнением и реальным бизнес-смыслом

Сравнивать SQL-запрос модели с эталоном по тексту — всё равно что оценивать бухгалтерский отчёт по шрифту. В промышленных витринах одну и ту же выборку можно получить через WITH-выражение (CTE), подзапрос в WHERE или LEFT JOIN. Обратная крайность — один прогон на маленькой синтетической БД без краевых записей, где сломанная логика случайно выдаёт ту же таблицу.

В файле rag-sql-text2sql-execution-accuracy.csv разобраны 40 синтетических запросов (s01–s40) по 4 категориям: простые фильтры (simple_filter), соединения и алиасы (join_alias), оконные функции и CTE (window_cte) и краевые бизнес-условия с NULL, отменами и датами (business_null_edge). Скрипт rag-sql-text2sql-execution-accuracy.py.txt (Python 3.8+) проверяет все три метрики без сети.

**Сравнение Exact Match (EM), Execution Accuracy (EX) и EX_strict по категориям**

| Категория | Запросов | EM (текст) | EX (1 база) | EX_strict (бизнес) | FN_EM | FP_EX |
| --- | --- | --- | --- | --- | --- | --- |
| simple_filter | 10 | 6/10 (60,00%) | 9/10 (90,00%) | 9/10 (90,00%) | 3 | 0 |
| join_alias | 10 | 3/10 (30,00%) | 8/10 (80,00%) | 7/10 (70,00%) | 4 | 1 |
| window_cte | 10 | 2/10 (20,00%) | 7/10 (70,00%) | 6/10 (60,00%) | 4 | 1 |
| business_null_edge | 10 | 2/10 (20,00%) | 7/10 (70,00%) | 3/10 (30,00%) | 1 | 4 |
| ВСЕГО | 40 | 13/40 (32,50%) | 31/40 (77,50%) | 25/40 (62,50%) | 12 | 6 |

## Как растёт расхождение метрик по мере усложнения SQL

## Шесть тихих ловушек, из-за которых EX показывает «зелёный» на сломанном SQL

В протоколе зафиксированы все 6 ложноположительных совпадений (FP_EX = 6, то есть почти каждый пятый «успешный» по EX запрос: 6/31 = 19,35%):

## Опора на бенчмарки Spider и BIRD

Переход от чистого синтаксиса к выполнению стал стандартом после работы Spider (Yu et al., EMNLP 2018, arXiv:1809.08887), задавшей кросс-доменный протокол оценки Text-to-SQL. Следующий шаг сделан в BIRD (Li et al., NeurIPS 2023, arXiv:2305.03111), где показано, что на больших зашумлённых базах с реальными бизнес-формулами и «грязными» значениями качество LLM резко проседает по сравнению с учебными схемами, а кроме корректности ответа критична эффективность выполнения запроса.

Для корпоративной приёмки агентов это означает необходимость независимой оценки ответов ИИ на стресс-фикстурах с заведомыми ловушками — особенно в финансовых и аналитических контурах. Связанные разборы: оценка действий агента по состоянию БД, бенчмарк вызова инструментов и валидация JSON Schema в ответах LLM.

## Воспроизводимый расчёт на Python

Скрипт использует только стандартную библиотеку Python 3.8+ (работает без сети):

```python
#!/usr/bin/env python3
"""Воспроизводимый расчёт Exact Match (EM), Execution Accuracy (EX) и EX_strict для Text-to-SQL (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python rag-sql-text2sql-execution-accuracy.py rag-sql-text2sql-execution-accuracy.csv
"""
import csv
import sys


def summarize(label, rows):
    n = len(rows)
    em = sum(int(r["exact_match"]) for r in rows)
    ex = sum(int(r["exec_accuracy"]) for r in rows)
    st = sum(int(r["strict_business_ok"]) for r in rows)
    false_neg_em = sum(1 for r in rows if r["exact_match"] == "0" and r["strict_business_ok"] == "1")
    false_pos_ex = sum(1 for r in rows if r["exec_accuracy"] == "1" and r["strict_business_ok"] == "0")
    print(
        f"{label:20s} | n={n:2d} | EM={em:2d}/{n} ({em/n*100:5.2f}%) | "
        f"EX={ex:2d}/{n} ({ex/n*100:5.2f}%) | EX_strict={st:2d}/{n} ({st/n*100:5.2f}%) | "
        f"FN_EM={false_neg_em:2d} | FP_EX={false_pos_ex:2d}"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "rag-sql-text2sql-execution-accuracy.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 40
    print(f"Всего запросов Text-to-SQL: {len(rows)} (4 категории × 10 запросов)")
    summarize("ALL", rows)
    print("\n--- По категориям сложности ---")
    for cat in ("simple_filter", "join_alias", "window_cte", "business_null_edge"):
        sub = [r for r in rows if r["category"] == cat]
        assert len(sub) == 10
        summarize(cat, sub)


if __name__ == "__main__":
    main()
```

## Первоисточники

- https://arxiv.org/abs/1809.08887
- https://arxiv.org/abs/2305.03111

---

Полная версия, интерактивные материалы и файлы для скачивания (CSV, BibTeX, Python): [https://andrai.ru/rag-sql-text2sql-execution-accuracy.html](https://andrai.ru/rag-sql-text2sql-execution-accuracy.html).

**Об AndrAI:** команда подготовки экспертных датасетов и мультимодальной разметки для компаний России и СНГ (тексты, изображения, видео, речь, документы OCR, 3D LiDAR; выдача в JSONL, COCO JSON, CVAT XML). Работа через платный пилот и согласованные критерии приёмки. Связь: info@andrai.ru · https://andrai.ru/
