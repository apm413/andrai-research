# Проверка точности ссылок и цитат в ответах корпоративных LLM

> **Площадка:** Habr.com · **Рекомендуемые хабы:** Машинное обучение, Искусственный интеллект, Тестирование IT-систем, Работа с данными
> **Формат:** Методический разбор (инженерный разбор с таблицами и воспроизводимостью, без рекламных штампов)
> **Антибан-регламент:** публикация не чаще 1 раза в 24 часа; сначала индексация оригинала на `andrai.ru`.
> **Канонический первоисточник:** https://andrai.ru/hallucination-citation-precision-ru.html

В синтетическом учебном протоколе из 30 утверждений корпоративного RAG-ассистента формальные сноски выглядят убедительно: 27/30 (90,00%) тезисов снабжены ссылкой, а 24/27 (88,89%) ссылок ведут на реально существующий документ. Однако при содержательной сверке по схеме ALCE оказывается, что Citation Precision = 18/27 (66,67%), а Citation Recall = 18/30 (60,00%) — в 6/27 (22,22%) цитат модель сослалась на «живой» файл, но перепутала пункт или редакцию.

## Почему «кликабельная ссылка» создаёт ложное чувство доверия

Главный продающий аргумент корпоративного RAG — «каждый ответ подкреплён ссылкой на внутренний документ». На практике простая валидация ID документа создаёт опасную иллюзию надёжности: пользователь видит значок сноски [1], кликает, видит реальный PDF-договор и доверяет цифре или сроку, не перечитывая сорокастраничное приложение.

В файле hallucination-citation-precision-ru.csv разобраны 30 атомарных утверждений (c01–c30). Автономный скрипт hallucination-citation-precision-ru.py.txt (Python 3.8+) отделяет формальное наличие ссылки и её существование в базе от реального смыслового подтверждения (Citation Precision и Citation Recall по методологии ALCE).

**Разрыв между формальной валидностью ссылок и фактической точностью цитат (n=30)**

| Метрика аудита | Доля | Процент | Что проверяет |
| --- | --- | --- | --- |
| Покрытие ссылками (Coverage) | 27 / 30 | 90,00% | Есть ли вообще сноска у утверждения |
| Живые ID (Link-Exists) | 24 / 27 | 88,89% | Существует ли документ с таким ID |
| Точность цитат (Citation Precision) | 18 / 27 | 66,67% | Подтверждает ли указанный фрагмент тезис |
| Полнота цитат (Citation Recall) | 18 / 30 | 60,00% | Доля всех утверждений с верным доказательством |
| Неверный пункт / редакция (wrong_clause) | 6 / 30 | 20,00% | 6/27 (22,22%) от всех выданных сносок |
| Вымышленный ID (fake_id) | 3 / 30 | 10,00% | Документа с таким номером нет в базе |
| Тезис без ссылки (uncited) | 3 / 30 | 10,00% | Утверждение дано без какого-либо источника |

## Три класса сбоев, которые нельзя сваливать в одну корзину

На приёмке корпоративного ассистента ошибки цитирования чинятся совершенно разными инженерными мерами:

Этот эффект напрямую дополняет наши разборы фактичности RAG на русских регламентах и многошагового RAG с контекстом диалога, где искажение даты или исключения рушит весь сценарий при высоком среднем Recall@5.

## Зачем разделять Citation Precision и Citation Recall

В методологии ALCE (Enabling Large Language Models to Generate Text with Citations) ответ сначала дробят на атомарные проверяемые утверждения. Затем для каждой пары «утверждение — цитируемый фрагмент» проверяют логическое следование (entailment): действительно ли из этого куска текста следует вывод без догадок. Citation Precision штрафует за «мусорные» и неверные ссылки, а Citation Recall ловит утверждения, которые остались без доказательства или получили нерелевантный чанк.

Для оценки самого поиска, который поставляет эти фрагменты, используйте разбор гибридного поиска BM25 + dense и RRF.

## Как заказывать аудит цитат для RAG и научных баз

В проектах по оценке ответов ИИ и LLM и подготовке научных и регламентных датасетов фиксируйте в протоколе: текст ответа, разбитый на утверждения, точный текст процитированного фрагмента, номер пункта и дату редакции, а также вердикт эксперта (supported, wrong_clause, fake_id, uncited). Подготовить ТЗ и пилотную выборку можно через каталог услуг AndrAI, правила контроля качества или бриф проекта.

## Воспроизводимый расчёт на Python

Скрипт использует только стандартную библиотеку Python 3.8+ (работает без сети):

```python
#!/usr/bin/env python3
"""Воспроизводимая оценка точности и полноты цитирования в ответах LLM (без сети)."""
import csv
import sys


def pct(num, den):
    return (100.0 * num / den) if den else 0.0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "hallucination-citation-precision-ru.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    cited = [r for r in rows if int(r["has_citation"]) == 1]
    existing = [r for r in cited if int(r["citation_exists"]) == 1]
    supported = [r for r in rows if int(r["citation_supports_claim"]) == 1]
    wrong_clause = [r for r in rows if int(r["wrong_clause_or_year"]) == 1]
    fake_id = [r for r in rows if r["error_type"] == "fake_id"]
    uncited = [r for r in rows if int(r["has_citation"]) == 0]
    print(f"Total claims: {n}")
    print(f"Citation Coverage (has link): {len(cited)}/{n} ({pct(len(cited), n):.2f}%)")
    print(f"Link-Exists Validity:         {len(existing)}/{len(cited)} ({pct(len(existing), len(cited)):.2f}%)")
    print(f"Citation Precision (ALCE):    {len(supported)}/{len(cited)} ({pct(len(supported), len(cited)):.2f}%)")
    print(f"Citation Recall (ALCE):       {len(supported)}/{n} ({pct(len(supported), n):.2f}%)")
    print(f"Wrong clause/version (valid): {len(wrong_clause)}/{n} ({pct(len(wrong_clause), n):.2f}%) | of cited={len(wrong_clause)}/{len(cited)} ({pct(len(wrong_clause), len(cited)):.2f}%)")
    print(f"Fake / broken doc IDs:        {len(fake_id)}/{n} ({pct(len(fake_id), n):.2f}%)")
    print(f"Uncited claims:               {len(uncited)}/{n} ({pct(len(uncited), n):.2f}%)")


if __name__ == "__main__":
    main()
```

## Первоисточники

- https://arxiv.org/abs/2305.14627
- https://aclanthology.org/2024.acl-long.585/

---

Полная версия, интерактивные материалы и файлы для скачивания (CSV, BibTeX, Python): [https://andrai.ru/hallucination-citation-precision-ru.html](https://andrai.ru/hallucination-citation-precision-ru.html).

**Об AndrAI:** команда подготовки экспертных датасетов и мультимодальной разметки для компаний России и СНГ (тексты, изображения, видео, речь, документы OCR, 3D LiDAR; выдача в JSONL, COCO JSON, CVAT XML). Работа через платный пилот и согласованные критерии приёмки. Связь: info@andrai.ru · https://andrai.ru/
