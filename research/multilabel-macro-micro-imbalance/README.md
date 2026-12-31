# Macro-F1 против Micro-F1 в несбалансированной разметке тикетов

В синтетическом учебном протоколе из 40 обращений в службу поддержки (28 типовых вопросов оплаты billing_mass, 8 технических сбоев tech_bug и 4 критичных случая мошенничества fraud_critical) общая точность выглядит высокой: Micro-F1 = 85,00% (34/40), а Weighted-F1 = 83,07%. Однако Macro-F1 опускается до 68,84% (разрыв 16,16 п.п.), потому что на критичном классе fraud_critical пропущены 3 из 4 тикетов (Recall = 25,00%, F1 = 40,00%).

- **Каноническая страница:** https://andrai.ru/multilabel-macro-micro-imbalance.html
- **Формат:** Методический разбор · **Тема:** Оценка ИИ
- **Таблица данных:** `multilabel-macro-micro-imbalance.csv` (40 строк данных)
- **Запуск проверки (Python 3.8+, без сети и внешних пакетов):**
  ```bash
  python multilabel-macro-micro-imbalance.py multilabel-macro-micro-imbalance.csv
  ```

**Сравнение классов и способов усреднения F1 на 40 тикетах поддержки**

| Класс / усреднение | Доля (n) | TP / FP / FN | Precision | Recall | F1 |
| --- | --- | --- | --- | --- | --- |
| billing_mass | 28 (70,0%) | 27 / 4 / 1 | 87,10% | 96,43% | 91,53% |
| tech_bug | 8 (20,0%) | 6 / 2 / 2 | 75,00% | 75,00% | 75,00% |
| fraud_critical | 4 (10,0%) | 1 / 0 / 3 | 100,00% | 25,00% | 40,00% |
| Micro-F1 (= Accuracy) | 40 (100%) | 34 / 6 / 6 | 85,00% | 85,00% | 85,00% |
| Weighted-F1 | 40 (100%) | — | — | — | 83,07% |
| Macro-F1 | 40 (100%) | — | — | — | 68,84% |

## Первоисточники

- https://scikit-learn.org/stable/modules/model_evaluation.html
- https://arxiv.org/abs/1402.1892

## Как цитировать

См. файл `CITATION.cff` или библиографию на https://andrai.ru/multilabel-macro-micro-imbalance.html.

**Об AndrAI:** команда подготовки экспертных датасетов и мультимодальной разметки для компаний России и СНГ (тексты, изображения, видео, речь, документы OCR, 3D LiDAR; выдача в JSONL, COCO JSON, CVAT XML). Работа через платный пилот и согласованные критерии приёмки. Связь: info@andrai.ru · https://andrai.ru/
