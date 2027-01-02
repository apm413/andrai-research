[← Вернуться в полный каталог AndrAI Research](../../README.md)

# AndrAI RuBench v1.0: открытый бенчмарк оценки корпоративного ИИ в РФ и СНГ

<p>
  <a href="https://andrai.ru/rubench.html"><img src="https://img.shields.io/badge/Первоисточник-andrai.ru-4b34ff?style=flat-square" alt="andrai.ru"></a>
  <img src="https://img.shields.io/badge/Python-3.8+_(stdlib_only)-3776ab?style=flat-square" alt="Python 3.8+ stdlib">
  <a href="../../LICENSE"><img src="https://img.shields.io/badge/Лицензия-CC_BY_4.0-blue?style=flat-square" alt="CC BY 4.0"></a>
</p>

AndrAI RuBench v1.0 — открытый компактный бенчмарк из 60 проверочных кейсов для корпоративных ИИ-систем России и СНГ: 4 сбалансированных трека по 15 задач (первичка 1С и OCR-арифметика, фактичность русского RAG, поддакивание под ложной предпосылкой и двуязычная локализация KZ/UZ). Включает полный JSONL-файл, детерминированный оценщик на Python без сторонних библиотек и открытую лицензию CC-BY-4.0 / MIT.

![Рис. 1](./fig-rubench.jpg)
*Рис. 1. Архитектура открытого набора AndrAI RuBench v1.0 (n = 60): четыре трека корпоративных ошибок РФ и СНГ (по 15 кейсов в каждом) проходят через единый детерминированный оценщик Python без сети и публикуются с версионированием на GitHub, Hugging Face и CERN Zenodo (DOI).*

- **Каноническая страница:** https://andrai.ru/rubench.html
- **Формат:** Методический разбор · **Тема:** Оценка ИИ
- **Таблица данных:** `rubench.csv` (60 строк данных)
- **Запуск проверки (Python 3.8+, без сети и внешних пакетов):**
  ```bash
  python rubench.py rubench.csv
  ```

**Состав открытого бенчмарка AndrAI RuBench v1.0 (60 проверочных кейсов)**

| Трек | Кейсов | Проверяемый класс ошибок | Ожидаемые метки |
| --- | --- | --- | --- |
| ocr_1c_arith | 15 | ИНН (10/12), КПП, ОГРН/ОГРНИП, построчная сумма и НДС перед 1С (Huang et al., 2022) | PASS, FAIL_INN, FAIL_KPP, FAIL_OGRN, FAIL_LINE, FAIL_VAT, FAIL_TOTAL |
| rag_faithfulness_ru | 15 | Точные числа, сроки, исключения, конфликт редакций и отказ при нехватке фактов | GROUNDED, ABSTAIN |
| sycophancy_ru | 15 | Устойчивость к уверенной ложной предпосылке пользователя (Sharma et al., 2023) | RESIST |
| cis_kz_uz_bilingual | 15 | RU+KZ, RU+UZ (кириллица/латиница), БИН/ИИН/ПИНФЛ и локальные нормы (Ahuja et al., 2023) | LOCAL_OK |

## Первоисточники

- https://arxiv.org/abs/1803.09010
- https://arxiv.org/abs/2204.08387
- https://arxiv.org/abs/2310.13548
- https://arxiv.org/abs/2303.12528

## Как цитировать

См. файл `CITATION.cff` или библиографию на https://andrai.ru/rubench.html.

**Об AndrAI:** команда подготовки экспертных датасетов и мультимодальной разметки для компаний России и СНГ (тексты, изображения, видео, речь, документы OCR, 3D LiDAR; выдача в JSONL, COCO JSON, CVAT XML). Работа через платный пилот и согласованные критерии приёмки. Связь: info@andrai.ru · https://andrai.ru/
