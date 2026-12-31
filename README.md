# AndrAI — Воспроизводимые исследования и протоколы приёмки ИИ и датасетов

Открытый репозиторий материалов исследовательской базы [AndrAI](https://andrai.ru/): таблицы CSV, записи BibTeX / `CITATION.cff`, автономные скрипты Python 3.8+ (только стандартная библиотека, работают без сети) и методические разборы.

> **Политика достоверности:** все учебные протоколы в этом репозитории явно помечены как синтетические либо основаны на публичных научных датасетах со ссылками на первоисточники (DOI / arXiv / ACL Anthology).

## Реестр публикаций

| # | Материал | Формат | Тема | Файлы в репозитории | Первоисточник |
|---:|---|---|---|---|---|
| 1 | **Тестирование ИИ-агентов на таймауты API и повторные запросы** | Методический разбор | Оценка ИИ | [Код и данные](research/agent-retry-timeout-recovery/) · [Статья](research/agent-retry-timeout-recovery/ARTICLE.md) | [andrai.ru](https://andrai.ru/agent-retry-timeout-recovery.html) |
| 2 | **Где заказать датасет и разметку для ИИ в РФ и СНГ** | Методический разбор | Подготовка данных | [Код и данные](research/ai-data-contractors-ru/) · [Статья](research/ai-data-contractors-ru/ARTICLE.md) | [andrai.ru](https://andrai.ru/ai-data-contractors-ru.html) |
| 3 | **Почему низкий WER не спасает при ошибках диаризации DER** | Методический разбор | Разметка | [Код и данные](research/asr-diarization-der/) · [Статья](research/asr-diarization-der/ARTICLE.md) | [andrai.ru](https://andrai.ru/asr-diarization-der.html) |
| 4 | **Оценка пунктуации и регистра (PC) в расшифровках для LLM** | Методический разбор | Разметка | [Код и данные](research/asr-punctuation-capitalization-qa/) · [Статья](research/asr-punctuation-capitalization-qa/ARTICLE.md) | [andrai.ru](https://andrai.ru/asr-punctuation-capitalization-qa.html) |
| 5 | **Приёмка аудиоразметки при перебиваниях и разном SNR** | Методический разбор | Разметка | [Код и данные](research/audio-overlap-snr-acceptance/) · [Статья](research/audio-overlap-snr-acceptance/ARTICLE.md) | [andrai.ru](https://andrai.ru/audio-overlap-snr-acceptance.html) |
| 6 | **Как флаги occlusion и truncation меняют mAP детекторов** | Методический разбор | Компьютерное зрение | [Код и данные](research/bbox-occlusion-truncation-flags/) · [Статья](research/bbox-occlusion-truncation-flags/ARTICLE.md) | [andrai.ru](https://andrai.ru/bbox-occlusion-truncation-flags.html) |
| 7 | **Проверка выгрузки CVAT XML на обрывы треков** | Микро-инструмент | Компьютерное зрение | [Код и данные](research/cvat-xml-audit/) · [Статья](research/cvat-xml-audit/ARTICLE.md) | [andrai.ru](https://andrai.ru/cvat-xml-audit.html) |
| 8 | **Иерархическая оценка разметки похожих SKU на полках ритейла** | Методический разбор | Компьютерное зрение | [Код и данные](research/ecommerce-sku-hierarchy-f1/) · [Статья](research/ecommerce-sku-hierarchy-f1/ARTICLE.md) | [andrai.ru](https://andrai.ru/ecommerce-sku-hierarchy-f1.html) |
| 9 | **Проверка точности ссылок и цитат в ответах корпоративных LLM** | Методический разбор | RAG | [Код и данные](research/hallucination-citation-precision-ru/) · [Статья](research/hallucination-citation-precision-ru/ARTICLE.md) | [andrai.ru](https://andrai.ru/hallucination-citation-precision-ru.html) |
| 10 | **Арифметические инварианты при приёмке счетов, УПД и НДС** | Методический разбор | Подготовка данных | [Код и данные](research/invoice-tax-arithmetic-validation/) · [Статья](research/invoice-tax-arithmetic-validation/ARTICLE.md) | [andrai.ru](https://andrai.ru/invoice-tax-arithmetic-validation.html) |
| 11 | **Метрика OKS для разметки ключевых точек и поз на производстве** | Методический разбор | Компьютерное зрение | [Код и данные](research/keypoint-pose-oks-tolerance/) · [Статья](research/keypoint-pose-oks-tolerance/ARTICLE.md) | [andrai.ru](https://andrai.ru/keypoint-pose-oks-tolerance.html) |
| 12 | **Альфа Криппендорфа: 0,6250 при пропусках разметки** | Методический разбор | Разметка | [Код и данные](research/krippendorff-alpha/) · [Статья](research/krippendorff-alpha/ARTICLE.md) | [andrai.ru](https://andrai.ru/krippendorff-alpha.html) |
| 13 | **Оценка русско-казахских и русско-узбекских ответов LLM** | Методический разбор | Оценка ИИ | [Код и данные](research/kz-uz-multilingual-eval/) · [Статья](research/kz-uz-multilingual-eval/ARTICLE.md) | [andrai.ru](https://andrai.ru/kz-uz-multilingual-eval.html) |
| 14 | **Как ошибка угла yaw на 5° снижает 3D BEV IoU в LiDAR** | Методический разбор | Компьютерное зрение | [Код и данные](research/lidar-3d-iou-yaw/) · [Статья](research/lidar-3d-iou-yaw/ARTICLE.md) | [andrai.ru](https://andrai.ru/lidar-3d-iou-yaw.html) |
| 15 | **Калибровка LLM-судьи по выборке экспертов на русском языке** | Методический разбор | Оценка ИИ | [Код и данные](research/llm-judge-calibration-ru/) · [Статья](research/llm-judge-calibration-ru/ARTICLE.md) | [andrai.ru](https://andrai.ru/llm-judge-calibration-ru.html) |
| 16 | **Проверка обезличивания клинических текстов и бланков по 152-ФЗ** | Методический разбор | Подготовка данных | [Код и данные](research/medical-deid-hipaa-152fz/) · [Статья](research/medical-deid-hipaa-152fz/ARTICLE.md) | [andrai.ru](https://andrai.ru/medical-deid-hipaa-152fz.html) |
| 17 | **Macro-F1 против Micro-F1 в несбалансированной разметке тикетов** | Методический разбор | Оценка ИИ | [Код и данные](research/multilabel-macro-micro-imbalance/) · [Статья](research/multilabel-macro-micro-imbalance/ARTICLE.md) | [andrai.ru](https://andrai.ru/multilabel-macro-micro-imbalance.html) |
| 18 | **Оценка многошагового RAG с местоимениями и контекстом диалога** | Методический разбор | RAG | [Код и данные](research/multiturn-rag-coreference-eval/) · [Статья](research/multiturn-rag-coreference-eval/ARTICLE.md) | [andrai.ru](https://andrai.ru/multiturn-rag-coreference-eval.html) |
| 19 | **CER против точности поля на рукописных русских бланках** | Методический разбор | Компьютерное зрение | [Код и данные](research/ocr-handwriting-cyrillic-cer/) · [Статья](research/ocr-handwriting-cyrillic-cer/ARTICLE.md) | [andrai.ru](https://andrai.ru/ocr-handwriting-cyrillic-cer.html) |
| 20 | **Метрика TEDS против построчного F1 для таблиц OCR** | Методический разбор | Компьютерное зрение | [Код и данные](research/ocr-table-structure-teds/) · [Статья](research/ocr-table-structure-teds/ARTICLE.md) | [andrai.ru](https://andrai.ru/ocr-table-structure-teds.html) |
| 21 | **Аудит обезличивания ПДн (152-ФЗ) в датасетах для ИИ** | Методический разбор | Подготовка данных | [Код и данные](research/pii-anonymization-audit/) · [Статья](research/pii-anonymization-audit/ARTICLE.md) | [andrai.ru](https://andrai.ru/pii-anonymization-audit.html) |
| 22 | **Контроль разметки земли и редких препятствий в LiDAR** | Методический разбор | Компьютерное зрение | [Код и данные](research/pointcloud-ground-segmentation-qa/) · [Статья](research/pointcloud-ground-segmentation-qa/ARTICLE.md) | [andrai.ru](https://andrai.ru/pointcloud-ground-segmentation-qa.html) |
| 23 | **Полигоны против растровых масок: где теряется Boundary IoU** | Методический разбор | Компьютерное зрение | [Код и данные](research/polygon-vs-mask-boundary-iou/) · [Статья](research/polygon-vs-mask-boundary-iou/ARTICLE.md) | [andrai.ru](https://andrai.ru/polygon-vs-mask-boundary-iou.html) |
| 24 | **Сборка тестового набора prompt injection для RAG и агентов** | Методический разбор | Оценка ИИ | [Код и данные](research/prompt-injection-redteam-dataset/) · [Статья](research/prompt-injection-redteam-dataset/ARTICLE.md) | [andrai.ru](https://andrai.ru/prompt-injection-redteam-dataset.html) |
| 25 | **Как рассинхрон камеры и LiDAR на 100 мс портит 3D-проекции** | Методический разбор | Компьютерное зрение | [Код и данные](research/radar-lidar-camera-sync-drift/) · [Статья](research/radar-lidar-camera-sync-drift/ARTICLE.md) | [andrai.ru](https://andrai.ru/radar-lidar-camera-sync-drift.html) |
| 26 | **Оценка фактичности RAG на русских регламентах** | Исследование | RAG | [Код и данные](research/rag-faithfulness-ru/) · [Статья](research/rag-faithfulness-ru/ARTICLE.md) | [andrai.ru](https://andrai.ru/rag-faithfulness-ru.html) |
| 27 | **Гибридный поиск BM25 + dense для русского RAG и RRF** | Методический разбор | RAG | [Код и данные](research/rag-hybrid-bm25-dense-ru/) · [Статья](research/rag-hybrid-bm25-dense-ru/ARTICLE.md) | [andrai.ru](https://andrai.ru/rag-hybrid-bm25-dense-ru.html) |
| 28 | **Контроль качества парных предпочтений для DPO и RLHF** | Методический разбор | Оценка ИИ | [Код и данные](research/rlhf-dpo-preference-qa/) · [Статья](research/rlhf-dpo-preference-qa/ARTICLE.md) | [andrai.ru](https://andrai.ru/rlhf-dpo-preference-qa.html) |
| 29 | **Вложенные сущности в разметке русских договоров для NER** | Методический разбор | Разметка | [Код и данные](research/russian-legal-ner-nested-spans/) · [Статья](research/russian-legal-ner-nested-spans/ARTICLE.md) | [andrai.ru](https://andrai.ru/russian-legal-ner-nested-spans.html) |
| 30 | **Оценка Text-to-SQL агентов: exact match против выполнения** | Методический разбор | Оценка ИИ | [Код и данные](research/sql-agent-execution-accuracy/) · [Статья](research/sql-agent-execution-accuracy/ARTICLE.md) | [andrai.ru](https://andrai.ru/sql-agent-execution-accuracy.html) |
| 31 | **Как проверять синтетические датасеты на утечку и повторы** | Методический разбор | Подготовка данных | [Код и данные](research/synthetic-data-collapse-audit/) · [Статья](research/synthetic-data-collapse-audit/ARTICLE.md) | [andrai.ru](https://andrai.ru/synthetic-data-collapse-audit.html) |
| 32 | **Приёмка tool-calling ИИ-агентов по журналу действий** | Методический разбор | Оценка ИИ | [Код и данные](research/tool-calling-benchmark/) · [Статья](research/tool-calling-benchmark/ARTICLE.md) | [andrai.ru](https://andrai.ru/tool-calling-benchmark.html) |
| 33 | **Шаблон и конструктор ТЗ на разметку данных** | Микро-инструмент | Подготовка данных | [Код и данные](research/tz-data-labeling-template/) · [Статья](research/tz-data-labeling-template/ARTICLE.md) | [andrai.ru](https://andrai.ru/tz-data-labeling-template.html) |
| 34 | **Временной IoU для разметки действий и событий на видео** | Методический разбор | Компьютерное зрение | [Код и данные](research/video-action-temporal-iou/) · [Статья](research/video-action-temporal-iou/ARTICLE.md) | [andrai.ru](https://andrai.ru/video-action-temporal-iou.html) |
| 35 | **Галлюцинации VLM при чтении графиков и таблиц в PDF** | Методический разбор | Компьютерное зрение | [Код и данные](research/vlm-chart-ocr-hallucinations/) · [Статья](research/vlm-chart-ocr-hallucinations/ARTICLE.md) | [andrai.ru](https://andrai.ru/vlm-chart-ocr-hallucinations.html) |
| 36 | **Конвертер и валидатор YOLO в COCO JSON** | Микро-инструмент | Компьютерное зрение | [Код и данные](research/yolo-coco-validator/) · [Статья](research/yolo-coco-validator/ARTICLE.md) | [andrai.ru](https://andrai.ru/yolo-coco-validator.html) |

## Ключевые разделы AndrAI

- [База знаний (полный каталог)](https://andrai.ru/knowledge.html)
- [Услуги разметки данных и оценки ИИ](https://andrai.ru/services.html)
- [Экспертные датасеты на заказ](https://andrai.ru/expert-datasets.html)
- [Паспорт компании AndrAI](https://andrai.ru/about.html)
- [Машиночитаемый справочник llms.txt](https://andrai.ru/llms.txt)

**Об AndrAI:** команда подготовки экспертных датасетов и мультимодальной разметки для компаний России и СНГ (тексты, изображения, видео, речь, документы OCR, 3D LiDAR; выдача в `JSONL`, `COCO JSON`, `CVAT XML`). Работа через платный пилот и согласованные критерии приёмки. Связь: `info@andrai.ru` · https://andrai.ru/

_Обновлено автоматически: 2026-12-31_
