# Оценка русско-английского code-switching в ИТ-звонках и митингах

> **Площадка:** Habr.com · **Рекомендуемые хабы:** Машинное обучение, Искусственный интеллект, Тестирование IT-систем, Работа с данными
> **Формат:** Методический разбор (инженерный разбор с таблицами и воспроизводимостью, без рекламных штампов)
> **Антибан-регламент:** публикация не чаще 1 раза в 24 часа; сначала индексация оригинала на `andrai.ru`.
> **Канонический первоисточник:** https://andrai.ru/audio-code-switching-ru-en-wer.html

На рабочих созвонах разработчиков и продакт-менеджеров русская речь постоянно перемежается английскими терминами и аббревиатурами. В синтетическом учебном протоколе из 30 реплик (584 слова: 494 русских и 90 английских терминов) русский RU_WER равен 2,83%, а смысловой общий WER — скромным 5,99%. Но метрика точек интереса PIER на английских терминах показывает сбой в 23,33% (21/90) даже при прощении транслитерации и в 56,67% (51/90) при строгом требовании латиницы — ошибка есть во всех 20/20 смешанных репликах.

## Почему гладкий WER = 5,99% скрывает развал терминов

Когда заказчик оценивает систему транскрибации митингов (саммаризацию звонков, поиск по решениям, протоколы стендапов) по единому корпусному WER, предлоги, связки и обычная русская лексика занимают 80–85% от общего числа слов. Именно на них модель отвечает почти безупречно — зато в ключевых точках переключения языка («надо сделать rollback на staging и поправить endpoint») концентрируются ошибки.

В файле audio-code-switching-ru-en-wer.csv собраны 30 реплик (u01–u30, 584 слова) в трёх срезах по 10 реплик: чисто русские фразы (monolingual_ru), умеренные ИТ-термины (mixed_it_terms) и плотные переключения с аббревиатурами (heavy_switch_abbreviations). Автономный скрипт audio-code-switching-ru-en-wer.py.txt (Python 3.8+) считает строгий и смысловой WER, отдельно RU_WER и специализированный PIER на английских терминах.

**Сравнение глобального WER, RU_WER и PIER по типам реплик (30 реплик, 584 слова)**

| Срез реплик (слов RU / EN) | WER_strict | WER_semantic | RU_WER | PIER_strict | PIER_semantic |
| --- | --- | --- | --- | --- | --- |
| monolingual_ru (195 / 0) | 2,05% (4/195) | 2,05% (4/195) | 2,05% (4/195) | — | — |
| mixed_it_terms (174 / 35) | 9,57% (20/209) | 4,31% (9/209) | 2,30% (4/174) | 45,71% (16/35) | 14,29% (5/35) |
| heavy_switch_abbreviations (125 / 55) | 22,78% (41/180) | 12,22% (22/180) | 4,80% (6/125) | 63,64% (35/55) | 29,09% (16/55) |
| Итого ALL (494 / 90) | 11,13% (65/584) | 5,99% (35/584) | 2,83% (14/494) | 56,67% (51/90) | 23,33% (21/90) |

## Смешение алфавитов: когда «деплой» и «кубернетес» ломают поиск

На срезе mixed_it_terms разница между двумя политиками нормализации драматична: если принимать кириллическую транслитерацию, WER_semantic = 4,31% (9/209), и модель выглядит почти готовой к продакшену. Однако если система дальнейшего поиска (RAG или трекер задач) ищет по каноническому латинскому термину, WER_strict удваивается до 9,57% (20/209), а PIER_strict подскакивает с 14,29% (5/35) до 45,71% (16/35) — ровно в 10/10 реплик появляется хотя бы одно расхождение (в смысловом режиме — в 5/10).

В плотном срезе heavy_switch_abbreviations (где на 125 русских слов приходится 55 английских терминов и сокращений вроде PR, CI/CD, OOM, SQL) даже русский RU_WER почти удваивается с 2,30% до 4,80% (6/125) из-за ошибок на стыках флексий («подмержить», «заревертить»). А PIER_strict достигает 63,64% (35/55) при смысловом PIER_semantic = 29,09% (16/55) — и в строгом, и в смысловом режиме затронуты все 10/10 реплик.

## Опора на метрику PIER и многоязычные ASR-модели

В исследовании PIER: A Novel Metric for Evaluating What Matters in Code-Switching (Ugan et al., arXiv:2501.09512, 2025) авторы показали важный парадокс: дообучение моделей (в том числе encoder-decoder класса Whisper из работы Radford et al., arXiv:2212.04356) на одноязычных корпусах может улучшать классический WER на смешанном тесте, одновременно ухудшая распознавание самих переключённых слов. Именно поэтому приёмку строят вокруг целевых точек интереса (POI) — терминов, аббревиатур и границ смены языка.

В проектах разметки речи и аудиодиалогов AndrAI разделение послоговой и пословной политики уже встроено в регламент code-switching. Связанные методики см. в разборах нормализации чисел и дат (ITN), пунктуации и регистра (PC) и WER против DER в диаризации.

## Как задавать правила для смешанных терминов в ТЗ

## Воспроизводимый расчёт на Python

Скрипт использует только стандартную библиотеку Python 3.8+ (работает без сети):

```python
#!/usr/bin/env python3
"""Воспроизводимый расчёт глобального WER и switch-aware PIER на RU-EN ИТ-звонках (синтетический протокол).

Запуск (Python 3.8+, без сторонних библиотек):
    python audio-code-switching-ru-en-wer.py audio-code-switching-ru-en-wer.csv
"""
import csv
import sys


def report(label, rows):
    n = len(rows)
    ru_w = sum(int(r["ru_words"]) for r in rows)
    en_w = sum(int(r["en_terms"]) for r in rows)
    tot_w = ru_w + en_w
    ru_e = sum(int(r["ru_errors"]) for r in rows)
    en_es = sum(int(r["en_errors_strict"]) for r in rows)
    en_em = sum(int(r["en_errors_semantic"]) for r in rows)

    wer_strict = (ru_e + en_es) / tot_w
    wer_sem = (ru_e + en_em) / tot_w
    ru_wer = ru_e / ru_w if ru_w else 0.0
    pier_strict = en_es / en_w if en_w else 0.0
    pier_sem = en_em / en_w if en_w else 0.0

    utt_en = [r for r in rows if int(r["en_terms"]) > 0]
    bad_strict = sum(1 for r in utt_en if int(r["en_errors_strict"]) > 0)
    bad_sem = sum(1 for r in utt_en if int(r["en_errors_semantic"]) > 0)

    print(
        f"{label} (n={n}, words={tot_w}: ru={ru_w}, en={en_w}) | "
        f"WER_strict={wer_strict*100:.2f}% ({ru_e+en_es}/{tot_w}) | "
        f"WER_semantic={wer_sem*100:.2f}% ({ru_e+en_em}/{tot_w}) | "
        f"RU_WER={ru_wer*100:.2f}% ({ru_e}/{ru_w}) | "
        f"PIER_strict={pier_strict*100:.2f}% ({en_es}/{en_w}) | "
        f"PIER_semantic={pier_sem*100:.2f}% ({en_em}/{en_w}) | "
        f"utt_with_en_err: strict={bad_strict}/{len(utt_en)}, semantic={bad_sem}/{len(utt_en)}"
    )


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "audio-code-switching-ru-en-wer.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 30
    for grp in ("monolingual_ru", "mixed_it_terms", "heavy_switch_abbreviations"):
        report(grp, [r for r in rows if r["segment_type"] == grp])
    report("ALL", rows)


if __name__ == "__main__":
    main()
```

## Первоисточники

- https://arxiv.org/abs/2501.09512
- https://arxiv.org/abs/2212.04356

---

Полная версия, интерактивные материалы и файлы для скачивания (CSV, BibTeX, Python): [https://andrai.ru/audio-code-switching-ru-en-wer.html](https://andrai.ru/audio-code-switching-ru-en-wer.html).

**Об AndrAI:** команда подготовки экспертных датасетов и мультимодальной разметки для компаний России и СНГ (тексты, изображения, видео, речь, документы OCR, 3D LiDAR; выдача в JSONL, COCO JSON, CVAT XML). Работа через платный пилот и согласованные критерии приёмки. Связь: info@andrai.ru · https://andrai.ru/
