[← Вернуться в полный каталог AndrAI Research](../../README.md)

# Локализация и оценка корпоративных LLM для Казахстана и Узбекистана: терминология и code-switching

<p>
  <a href="https://andrai.ru/kazakh-uzbek-russian-llm-localization-qa-sng.html"><img src="https://img.shields.io/badge/Первоисточник-andrai.ru-4b34ff?style=flat-square" alt="andrai.ru"></a>
  <img src="https://img.shields.io/badge/Python-3.8+_(stdlib_only)-3776ab?style=flat-square" alt="Python 3.8+ stdlib">
  <a href="../../LICENSE"><img src="https://img.shields.io/badge/Лицензия-CC_BY_4.0-blue?style=flat-square" alt="CC BY 4.0"></a>
</p>

На синтетическом учебном протоколе из 48 корпоративных запросов (три сегмента: двуязычный KZ-RU, двуязычный UZ-RU и налоговые/правовые термины СНГ; по 16 запросов на сегмент) универсальная русскоязычная LLM без локальной калибровки (generic_ru_llm) проходит комплексную приёмку лишь в 47,92% (23/48) случаев: точность локальной терминологии составляет 72,92% (35/48), обработка смешения языков (code-switching) — 75,00% (36/48), учёт локальных норм — 81,25% (39/48). Локализованный QA-контур с глоссариями и двуязычной проверкой (sng_localized_qa) поднимает итоговое прохождение до 95,83% (46/48) (+47,92 п.п.).

![Рис. 1](./fig-kazakh-uzbek-russian-llm-localization-qa-sng.jpg)
*Рис. 1. Сравнение двух режимов оценки корпоративных ИИ-ассистентов на 48 синтетических запросах (KZ-RU, UZ-RU и локальные налоговые/правовые термины СНГ). Слева: базовая русскоязычная модель теряет больше половины ответов (47,92% pass). Справа: локализованный контур с экспертными глоссариями и двуязычным QA достигает 95,83% (+47,92 п.п.).*

- **Каноническая страница:** https://andrai.ru/kazakh-uzbek-russian-llm-localization-qa-sng.html
- **Формат:** Методический разбор · **Тема:** Оценка ИИ
- **Таблица данных:** `kazakh-uzbek-russian-llm-localization-qa-sng.csv` (96 строк данных)
- **Запуск проверки (Python 3.8+, без сети и внешних пакетов):**
  ```bash
  python kazakh-uzbek-russian-llm-localization-qa-sng.py kazakh-uzbek-russian-llm-localization-qa-sng.csv
  ```

**Сравнение общей русскоязычной LLM и локализованного QA-контура СНГ (48 синтетических запросов на режим)**

| Метрика / сегмент | Общая RU-LLM (generic_ru_llm) | Локализованный QA (sng_localized_qa) |
| --- | --- | --- |
| Итоговое прохождение (answer_pass) | 23/48 (47,92%) | 46/48 (95,83%) |
| Локальная терминология (term_correct) | 35/48 (72,92%) | 47/48 (97,92%) |
| Устойчивость к code-switching | 36/48 (75,00%) | 47/48 (97,92%) |
| Соответствие локальным нормам | 39/48 (81,25%) | 48/48 (100,00%) |
| Сегмент kz_ru_mixed | 8/16 (50,00%) | 15/16 (93,75%) |
| Сегмент uz_ru_mixed | 7/16 (43,75%) | 15/16 (93,75%) |
| Сегмент sng_tax_terms | 8/16 (50,00%) | 16/16 (100,00%) |

## Первоисточники

- https://arxiv.org/abs/2207.04672
- https://arxiv.org/abs/2303.12528

## Как цитировать

См. файл `CITATION.cff` или библиографию на https://andrai.ru/kazakh-uzbek-russian-llm-localization-qa-sng.html.

**Об AndrAI:** команда подготовки экспертных датасетов и мультимодальной разметки для компаний России и СНГ (тексты, изображения, видео, речь, документы OCR, 3D LiDAR; выдача в JSONL, COCO JSON, CVAT XML). Работа через платный пилот и согласованные критерии приёмки. Связь: info@andrai.ru · https://andrai.ru/
