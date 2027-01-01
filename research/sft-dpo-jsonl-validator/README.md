[← Вернуться в полный каталог AndrAI Research](../../README.md)

# Валидатор JSONL для обучения LLM (SFT и DPO) в браузере

<p>
  <a href="https://andrai.ru/sft-dpo-jsonl-validator.html"><img src="https://img.shields.io/badge/Первоисточник-andrai.ru-4b34ff?style=flat-square" alt="andrai.ru"></a>
  <img src="https://img.shields.io/badge/Python-3.8+_(stdlib_only)-3776ab?style=flat-square" alt="Python 3.8+ stdlib">
  <a href="../../LICENSE"><img src="https://img.shields.io/badge/Лицензия-CC_BY_4.0-blue?style=flat-square" alt="CC BY 4.0"></a>
</p>

Один повреждённый JSON, пустой ответ ассистента или пара DPO с одинаковыми chosen и rejected способны сорвать многочасовое дообучение модели либо незаметно испортить её поведение. Этот бесплатный инструмент локально проверяет файлы .jsonl на 9 типов дефектов, оценивает длину в токенах и подсвечивает риски персональных данных (152-ФЗ) без отправки данных на сервер.

- **Каноническая страница:** https://andrai.ru/sft-dpo-jsonl-validator.html
- **Формат:** Микро-инструмент · **Тема:** Оценка ИИ
- **Тип:** браузерный инструмент / методический материал

**Матрица проверок валидатора JSONL и влияние дефекта на обучение LLM**

| Код проверки | Что проверяется | Риск при пропуске |
| --- | --- | --- |
| JSON_SYNTAX | Валидность JSON на каждой непустой строке | Аварийная остановка загрузчика данных в середине подготовки |
| SCHEMA_UNKNOWN | Наличие ключей messages, prompt/completion или chosen/rejected | Неявный пропуск строк или пустые промпты в батче |
| BAD_ROLE / ROLE_ORDER | Допустимые роли (system, user, assistant, tool) и чередование | Ломается chat-template и теряется маска вычисления loss |
| NO_ASSISTANT_END | Финальная реплика диалога принадлежит assistant | Модель не получает целевой ответ для обучения |
| EMPTY_CONTENT | Нет пустых или пробельных строк в ответах и промптах | Появление обрывочных и пустых ответов на инференсе |
| DPO_IDENTICAL | Совпадение текстов chosen и rejected | Нулевой или зашумлённый градиент функции потерь DPO |
| LENGTH_BIAS | Отношение длины chosen и rejected &ge; 2,5&times; | Смещение в сторону лишней «воды» вместо точности фактов |
| DUP_PROMPT | Точные дубли нормализованных промптов | Переобучение на повторах и утечка между train/val |
| PII_RISK / TOKEN_OVERFLOW | Маркеры телефонов РФ, e-mail, СНИЛС и превышение max_tokens | Нарушение 152-ФЗ и тихая обрезка конца ответа на GPU |

## Первоисточники

- https://arxiv.org/abs/2305.18290
- https://jsonlines.org/

## Как цитировать

См. файл `CITATION.cff` или библиографию на https://andrai.ru/sft-dpo-jsonl-validator.html.

**Об AndrAI:** команда подготовки экспертных датасетов и мультимодальной разметки для компаний России и СНГ (тексты, изображения, видео, речь, документы OCR, 3D LiDAR; выдача в JSONL, COCO JSON, CVAT XML). Работа через платный пилот и согласованные критерии приёмки. Связь: info@andrai.ru · https://andrai.ru/
