[← Вернуться в полный каталог AndrAI Research](../../README.md)

# Сравнение русскоязычных эмбеддингов и реранкеров для корпоративного RAG: Recall@5 и MRR

<p>
  <a href="https://andrai.ru/rag-reranker-russian-embeddings-benchmark-ru.html"><img src="https://img.shields.io/badge/Первоисточник-andrai.ru-4b34ff?style=flat-square" alt="andrai.ru"></a>
  <img src="https://img.shields.io/badge/Python-3.8+_(stdlib_only)-3776ab?style=flat-square" alt="Python 3.8+ stdlib">
  <a href="../../LICENSE"><img src="https://img.shields.io/badge/Лицензия-CC_BY_4.0-blue?style=flat-square" alt="CC BY 4.0"></a>
</p>

На синтетическом учебном протоколе из 60 русскоязычных запросов (3 страты × 20 карточек по корпоративным регламентам, ГОСТ и кодам первички) показано: лексический поиск BM25 с лемматизацией находит нужный фрагмент в первой пятёрке лишь в 36/60 (60,00%) случаев при MRR@5 = 0,4350. Одиночный векторный поиск (Dense Bi-Encoder) поднимает полноту до 45/60 (75,00%) и MRR@5 = 0,5800, но на точных номерах ГОСТ и кодах 1С уступает BM25 по ранжированию (0,4700 против 0,5200). Двухстадийный контур «BM25 + Dense со слиянием RRF и кросс-энкодерным реранкером» выводит результат на 57/60 (95,00%, +35,00 п.п. к BM25 и +20,00 п.п. к Dense) и MRR@5 = 0,8600. Протокол носит учебный синтетический характер и предназначен для проверки методики приёмки ретривера до закрытого пилота.

![Рис. 1](./fig-rag-reranker-russian-embeddings-benchmark-ru.jpg)
*Рис. 1. Сравнение лексического BM25, одиночного dense-энкодера и двухстадийного гибрида RRF с кросс-реранкером на синтетическом протоколе из 60 запросов (3 страты × 20).*

- **Каноническая страница:** https://andrai.ru/rag-reranker-russian-embeddings-benchmark-ru.html
- **Формат:** Методический разбор · **Тема:** RAG
- **Таблица данных:** `rag-reranker-russian-embeddings-benchmark-ru.csv` (60 строк данных)
- **Запуск проверки (Python 3.8+, без сети и внешних пакетов):**
  ```bash
  python rag-reranker-russian-embeddings-benchmark-ru.py rag-reranker-russian-embeddings-benchmark-ru.csv
  ```

**Итоговые метрики трёх контуров поиска на синтетическом протоколе (n = 60 запросов)**

| Контур поиска | Hit@5 / Recall@5 | Сумма RR@5 | MRR@5 | Прирост к BM25 |
| --- | --- | --- | --- | --- |
| BM25 (леммы) | 36 / 60 (60,00%) | 26,10 | 0,4350 | база |
| Dense Bi-Encoder | 45 / 60 (75,00%) | 34,80 | 0,5800 | +15,00 п.п. · +0,1450 MRR |
| Гибрид RRF + Реранкер | 57 / 60 (95,00%) | 51,60 | 0,8600 | +35,00 п.п. · +0,4250 MRR |

## Первоисточники

- https://arxiv.org/abs/2408.12503
- https://arxiv.org/abs/2402.03216
- https://arxiv.org/abs/2402.05672
- https://arxiv.org/abs/1908.10084

## Как цитировать

См. файл `CITATION.cff` или библиографию на https://andrai.ru/rag-reranker-russian-embeddings-benchmark-ru.html.

**Об AndrAI:** команда подготовки экспертных датасетов и мультимодальной разметки для компаний России и СНГ (тексты, изображения, видео, речь, документы OCR, 3D LiDAR; выдача в JSONL, COCO JSON, CVAT XML). Работа через платный пилот и согласованные критерии приёмки. Связь: info@andrai.ru · https://andrai.ru/
