# Декомпозиция составных вопросов в RAG: когда подзапросы улучшают Recall@5

> **Площадка:** Habr.com · **Рекомендуемые хабы:** Машинное обучение, Искусственный интеллект, Тестирование IT-систем, Работа с данными
> **Формат:** Методический разбор (инженерный разбор с таблицами и воспроизводимостью, без рекламных штампов)
> **Антибан-регламент:** публикация не чаще 1 раза в 24 часа; сначала индексация оригинала на `andrai.ru`.
> **Канонический первоисточник:** https://andrai.ru/rag-query-decomposition-complex-ru.html

Проверяемая гипотеза: один плотный эмбеддинг физически не способен удерживать в топ-5 сразу два-три разнородных регламента, необходимых для составного ответа, тогда как безусловная декомпозиция (always_decompose) вредит простым вопросам и кратно раздувает задержку. В синтетическом учебном протоколе (36 запросов, 72 эталонных документа) одиночный поиск single_dense даёт Recall@5 = 50,00% (36/72) и 0/12 (0,00%) полных комплектов на 3-шаговом сравнении. Маршрутизируемая декомпозиция routed_decompose поднимает Recall@5 до 94,44% (68/72, +44,44 п.п.) и Complete до 32/36 (88,89%), экономя 15,97% задержки (456,81 против 543,61 мс) относительно безусловного разбиения.

![Рис. 1](https://raw.githubusercontent.com/apm413/andrai-research/main/research/rag-query-decomposition-complex-ru/fig-rag-query-decomposition-complex-ru.jpg)
*Рис. 1. Архитектура маршрутизируемой декомпозиции и сравнение Recall@5 по сложности запроса. Панель A: лёгкий Complexity Router разделяет простые (1-hop → Dense) и составные (2–3 hop → Sub-Q1/Q2/Q3 → RRF Merge) запросы. Панель B: на 1-hop безусловное дробление ухудшает полноту (83.3% против 91.7%), зато на 2-hop и 3-hop одиночный поиск обваливается до 50.0% и 36.1%, тогда как Routed удерживает 95.8% и 94.4% при средней задержке 457 мс (456,81 мс) (синтетический учебный протокол).*

## Почему один вектор «размывает» составной вопрос

Представьте вопрос сотрудника: «Сравните срок возврата предоплаты по договору поставки 2026 года, лимит согласования с юристом и исключение для госзаказа». В корпоративной базе эти три факта лежат в трёх разных документах. Когда весь вопрос сжимается в один плотный вектор, координаты смещаются к среднему между ними: ретривер уверенно находит один самый длинный общий регламент и забивает оставшиеся 4 слота топ-5 его соседними чанками. Остальные два обязательных документа просто не попадают в контекст генератора — и LLM вынуждена либо додумывать, либо отвечать неполно.

Формальная постановка метрик: для каждого запроса q с множеством эталонных документов G_q и выдачей R_q@5 считаем долю найденных доказательств Recall@5 = (Σ |R_q@5 ∩ G_q|) / Σ |G_q| · 100% и строгую полноту комплекта Complete@5 = (1/Q) · Σ I(|R_q@5 ∩ G_q| = |G_q|) · 100% (успех только если найдены все нужные документы).

**Сравнение трёх стратегий поиска по Recall@5, Complete@5 и средней задержке**

| Страта (запросов / эталонов) | Single Dense Recall@5 / Complete / Latency | Always Decompose Recall@5 / Complete / Latency | Routed Decompose Recall@5 / Complete / Latency |
| --- | --- | --- | --- |
| single_hop (12 / 12) | 11/12 (91,67%) / 91,67% / 142,50 мс | 10/12 (83,33%) / 83,33% / 437,92 мс | 11/12 (91,67%) / 91,67% / 162,50 мс |
| two_hop_bridge (12 / 24) | 12/24 (50,00%) / 8,33% / 155,42 мс | 23/24 (95,83%) / 91,67% / 497,92 мс | 23/24 (95,83%) / 91,67% / 502,92 мс |
| three_hop_compare (12 / 36) | 13/36 (36,11%) / 0,00% / 171,33 мс | 34/36 (94,44%) / 83,33% / 695,00 мс | 34/36 (94,44%) / 83,33% / 705,00 мс |
| Итого (36 / 72) | 36/72 (50,00%) / 33,33% / 156,42 мс | 67/72 (93,06%) / 86,11% / 543,61 мс | 68/72 (94,44%) / 88,89% / 456,81 мс |

## Контролируемая абляция: Single Dense против Always и Routed (36 запросов)

В таблице rag-query-decomposition-complex-ru.csv зафиксированы 36 синтетических запросов (q01–q36) с 72 эталонными документами в трёх стратах по 12 вопросов: single_hop (1 документ), two_hop_bridge (2 документа с мостом) и three_hop_compare (3 документа для сравнения).

Сравнение показывает две практические закономерности: во-первых, routed_decompose обходит single_dense на +44,44 п.п. по Recall@5 (и с нуля выводит Complete@5 на 3-шаговом сравнении до 10/12 = 83,33%); во-вторых, отказ от дробления простых запросов экономит −86,81 мс (−15,97%) средней задержки и +1,39 п.п. полноты относительно always_decompose, хотя по сравнению с одиночным поиском общая задержка остаётся выше в 2,92 раза.

**Типовые сбои при разбиении составных вопросов в RAG**

| Режим отказа | Механизм | Защита в пайплайне |
| --- | --- | --- |
| single_hop_over_split | Простой вопрос искусственно дробится на бессмысленные подзапросы и теряет релевантность | Предварительный классификатор сложности (Complexity Router) |
| missing_bridge_entity | Второй подзапрос не знает термин из ответа первого документа | Итеративное чередование поиска и рассуждения (подход IRCoT) |
| slot_monopoly_merge | Выдача одного частого подзапроса вытесняет результаты остальных из топ-5 | Объединение через RRF с дедупликацией и квотой по подзапросам |

## Таксономия режимов отказа при декомпозиции запросов

## Опора на IRCoT, Decomposed Prompting и Query2doc и практика AndrAI

Чередование шагов рассуждения с повторным обращением к поиску на многошаговых задачах описано в IRCoT (Trivedi et al., ACL 2023, arXiv:2212.10509). Модульное разбиение сложных вопросов на подзадачи с делегированием внешнему поиску представлено в Decomposed Prompting (Khot et al., ICLR 2023, arXiv:2210.02406) и Least-to-Most Prompting (Zhou et al., ICLR 2023, arXiv:2205.10625). Альтернатива через расширение запроса псевдодокументом разобрана в Query2doc (Wang et al., 2023, arXiv:2303.07678).

Для подготовки эталонных многодокументных тестовых выборок (multi-hop golden sets) и независимой приёмки RAG-поиска обратитесь в раздел оценки ответов ИИ и RAG, посмотрите готовые решения в каталоге экспертных датасетов или запустите пилот с отчётом. Смежные разборы: многошаговые числовые запросы по таблицам, гибридный поиск BM25 + dense и RRF, кросс-языковой поиск RU→EN и калькулятор Recall@k и MRR@k.

## Воспроизводимый расчёт на Python

Скрипт использует только стандартную библиотеку Python 3.8+ (работает без сети):

```python
import csv
import sys
from collections import defaultdict


def pct(num: int, den: int) -> float:
    return (num / den * 100.0) if den else 0.0


def mean(vals):
    return sum(vals) / len(vals) if vals else 0.0


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else "rag-query-decomposition-complex-ru.csv"
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    strata = defaultdict(list)
    for r in rows:
        strata[r["stratum"]].append(r)

    modes = [
        ("single_dense", "single_hits5", "single_latency_ms"),
        ("always_decompose", "always_hits5", "always_latency_ms"),
        ("routed_decompose", "routed_hits5", "routed_latency_ms"),
    ]

    def show(label, sub):
        gold = sum(int(r["gold_docs"]) for r in sub)
        print(f"{label} (queries={len(sub)}, gold_docs={gold}):")
        for m, hk, lk in modes:
            hits = sum(int(r[hk]) for r in sub)
            all_hit = sum(1 for r in sub if int(r[hk]) == int(r["gold_docs"]))
            lat = mean([float(r[lk]) for r in sub])
            print(
                f"  {m:18s} | Recall@5={hits:2d}/{gold:2d} ({pct(hits, gold):6.2f}%) "
                f"| Complete={all_hit:2d}/{len(sub):2d} ({pct(all_hit, len(sub)):6.2f}%) "
                f"| AvgLat={lat:6.2f} ms"
            )

    print("=== BY STRATUM ===")
    for st in ("single_hop", "two_hop_bridge", "three_hop_compare"):
        show(st, strata[st])

    print("\n=== OVERALL ===")
    show("all_queries", rows)

    total_gold = sum(int(r["gold_docs"]) for r in rows)
    s_rec = pct(sum(int(r["single_hits5"]) for r in rows), total_gold)
    a_rec = pct(sum(int(r["always_hits5"]) for r in rows), total_gold)
    r_rec = pct(sum(int(r["routed_hits5"]) for r in rows), total_gold)
    s_lat = mean([float(r["single_latency_ms"]) for r in rows])
    a_lat = mean([float(r["always_latency_ms"]) for r in rows])
    r_lat = mean([float(r["routed_latency_ms"]) for r in rows])
    print("\n=== DELTAS ===")
    print(f"routed vs single Recall@5: {r_rec - s_rec:+.2f} pp")
    print(f"routed vs always Recall@5: {r_rec - a_rec:+.2f} pp")
    print(f"routed vs always Latency:  {r_lat - a_lat:+.2f} ms ({(r_lat/a_lat - 1)*100:+.2f}%)")
    print(f"routed vs single Latency:  x{r_lat/s_lat:.2f}")


if __name__ == "__main__":
    main()
```

## Первоисточники

- https://arxiv.org/abs/2212.10509
- https://arxiv.org/abs/2210.02406
- https://arxiv.org/abs/2303.07678
- https://arxiv.org/abs/2205.10625

---

Полная версия, интерактивные материалы и файлы для скачивания (CSV, BibTeX, Python): [https://andrai.ru/rag-query-decomposition-complex-ru.html](https://andrai.ru/rag-query-decomposition-complex-ru.html).

**Об AndrAI:** команда подготовки экспертных датасетов и мультимодальной разметки для компаний России и СНГ (тексты, изображения, видео, речь, документы OCR, 3D LiDAR; выдача в JSONL, COCO JSON, CVAT XML). Работа через платный пилот и согласованные критерии приёмки. Связь: info@andrai.ru · https://andrai.ru/
