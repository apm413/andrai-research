[← Вернуться в полный каталог AndrAI Research](../../README.md)

# Датасет контроля СИЗ (каски, жилеты, опасные зоны) для промышленного CV

<p>
  <a href="https://andrai.ru/industrial-ppe-helmet-vest-cv-safety-ru.html"><img src="https://img.shields.io/badge/Первоисточник-andrai.ru-4b34ff?style=flat-square" alt="andrai.ru"></a>
  <img src="https://img.shields.io/badge/Python-3.8+_(stdlib_only)-3776ab?style=flat-square" alt="Python 3.8+ stdlib">
  <a href="../../LICENSE"><img src="https://img.shields.io/badge/Лицензия-CC_BY_4.0-blue?style=flat-square" alt="CC BY 4.0"></a>
</p>

На синтетическом учебном протоколе из 48 цеховых сцен (3 страты × 16 сцен; 24 реальных нарушения и 24 штатные ситуации без нарушения) показано: модель, обученная на типовом открытом наборе СИЗ (public_off_the_shelf), ловит лишь 15/24 (Recall 62,50%) нарушений и создаёт 15/24 (FPR 62,50%) ложных тревог (Precision 50,00%, F1 55,56%). Одни только аугментации снижают FPR до 37,50% (Recall 79,17%, F1 73,08%). Доменная разметка со связной схемой «человек → СИЗ → опорная точка стоп» и библиотекой жёстких негативов поднимает Recall до 23/24 (95,83%, +33,33 п.п.), Precision до 23/25 (92,00%) и F1 до 93,88%, сокращая ложные тревоги на 86,67% (с 15 до 2, FPR 8,33%). Протокол синтетический и служит ориентиром для ТЗ и приёмки видеоаналитики охраны труда.

![Рис. 1](./fig-industrial-ppe-helmet-vest-cv-safety-ru.jpg)
*Рис. 1. Сравнение открытого датасета СИЗ, аугментаций и доменной разметки с жёсткими негативами и опасными зонами на синтетическом протоколе из 48 цеховых сцен (24 нарушения / 24 нормы).*

- **Каноническая страница:** https://andrai.ru/industrial-ppe-helmet-vest-cv-safety-ru.html
- **Формат:** Методический разбор · **Тема:** Компьютерное зрение
- **Таблица данных:** `industrial-ppe-helmet-vest-cv-safety-ru.csv` (48 строк данных)
- **Запуск проверки (Python 3.8+, без сети и внешних пакетов):**
  ```bash
  python industrial-ppe-helmet-vest-cv-safety-ru.py industrial-ppe-helmet-vest-cv-safety-ru.csv
  ```

**Сравнение трёх стратегий подготовки данных для контроля СИЗ (n = 48: 24 нарушения, 24 нормы)**

| Подход | TP / FN / FP / TN | Recall | Precision | FPR (ложн. тревоги) | F1 |
| --- | --- | --- | --- | --- | --- |
| public_off_the_shelf | 15 / 9 / 15 / 9 | 62,50% | 50,00% | 62,50% | 55,56% |
| aug_rebalanced | 19 / 5 / 9 / 15 | 79,17% | 67,86% | 37,50% | 73,08% |
| domain_hard_negatives | 23 / 1 / 2 / 22 | 95,83% | 92,00% | 8,33% | 93,88% |

## Первоисточники

- https://arxiv.org/abs/2407.04590
- https://arxiv.org/abs/2306.02098
- https://arxiv.org/abs/2212.04794
- https://arxiv.org/abs/2207.02696

## Как цитировать

См. файл `CITATION.cff` или библиографию на https://andrai.ru/industrial-ppe-helmet-vest-cv-safety-ru.html.

**Об AndrAI:** команда подготовки экспертных датасетов и мультимодальной разметки для компаний России и СНГ (тексты, изображения, видео, речь, документы OCR, 3D LiDAR; выдача в JSONL, COCO JSON, CVAT XML). Работа через платный пилот и согласованные критерии приёмки. Связь: info@andrai.ru · https://andrai.ru/
