[← Вернуться в полный каталог AndrAI Research](../../README.md)

# 3D-разметка облаков точек LiDAR для складских роботов и погрузчиков: паллеты, стеллажи и слепые зоны

<p>
  <a href="https://andrai.ru/lidar-warehouse-robotics-forklift-3d-dataset-ru.html"><img src="https://img.shields.io/badge/Первоисточник-andrai.ru-4b34ff?style=flat-square" alt="andrai.ru"></a>
  <img src="https://img.shields.io/badge/Python-3.8+_(stdlib_only)-3776ab?style=flat-square" alt="Python 3.8+ stdlib">
  <a href="../../LICENSE"><img src="https://img.shields.io/badge/Лицензия-CC_BY_4.0-blue?style=flat-square" alt="CC BY 4.0"></a>
</p>

На синтетическом учебном протоколе из 48 складских 3D-сцен (три класса: карманы паллет, сотрудники в проходах и стойки стеллажей; по 16 сцен на класс) перенос дорожного гайдлайна 3D-разметки (road_guideline_3d) даёт лишь 68,75% полноты (Recall, 33/48), 12 ложных отражений-призраков (Precision 73,33%, F1 70,97%), среднюю ошибку курса 5,40° и 60,42% (29/48) сцен, пригодных для безопасной навигации (safety_pass). Специализированный складской регламент (warehouse_aisle_3d) снижает число призраков до 1, уменьшает ошибку угла до 1,65° и поднимает долю безопасных сцен до 97,92% (47/48) (+37,50 п.п.).

![Рис. 1](./fig-lidar-warehouse-robotics-forklift-3d-dataset-ru.jpg)
*Рис. 1. Сравнение двух регламентов 3D-разметки на 48 синтетических складских сценах (карманы паллет, сотрудники и стойки стеллажей). Слева: дорожные правила оставляют 12 ложных «призраков» от стретч-плёнки и стоек, ошибку угла 5,40° и 29/48 (60,42%) безопасных сцен. Справа: складской стандарт сокращает ошибку yaw до 1,65° и поднимает safety pass до 47/48 (97,92%, +37,50 п.п.).*

- **Каноническая страница:** https://andrai.ru/lidar-warehouse-robotics-forklift-3d-dataset-ru.html
- **Формат:** Методический разбор · **Тема:** Компьютерное зрение
- **Таблица данных:** `lidar-warehouse-robotics-forklift-3d-dataset-ru.csv` (96 строк данных)
- **Запуск проверки (Python 3.8+, без сети и внешних пакетов):**
  ```bash
  python lidar-warehouse-robotics-forklift-3d-dataset-ru.py lidar-warehouse-robotics-forklift-3d-dataset-ru.csv
  ```

**Сравнение дорожного и складского регламентов 3D-разметки LiDAR (48 синтетических сцен на режим)**

| Метрика / класс | Дорожный регламент (road_guideline_3d) | Складской стандарт (warehouse_aisle_3d) |
| --- | --- | --- |
| Полнота (Recall) | 33/48 (68,75%) | 47/48 (97,92%) |
| Точность (Precision) | 33/45 (73,33%) | 47/48 (97,92%) |
| F1-мера | 70,97% | 97,92% |
| Ложные «призраки» (FP ghosts) | 12 | 1 |
| Средняя ошибка угла yaw | 5,40° | 1,65° |
| Безопасных сцен (safety_pass) | 29/48 (60,42%) | 47/48 (97,92%) |
| Карманы паллет (pallet_fork_pocket) | 10/16 (62,50%) | 16/16 (100,00%) |
| Сотрудники (warehouse_worker) | 10/16 (62,50%) | 16/16 (100,00%) |
| Стойки стеллажей (rack_upright_beam) | 9/16 (56,25%) | 15/16 (93,75%) |

## Первоисточники

- https://arxiv.org/abs/1812.05784
- https://arxiv.org/abs/1903.11027

## Как цитировать

См. файл `CITATION.cff` или библиографию на https://andrai.ru/lidar-warehouse-robotics-forklift-3d-dataset-ru.html.

**Об AndrAI:** команда подготовки экспертных датасетов и мультимодальной разметки для компаний России и СНГ (тексты, изображения, видео, речь, документы OCR, 3D LiDAR; выдача в JSONL, COCO JSON, CVAT XML). Работа через платный пилот и согласованные критерии приёмки. Связь: info@andrai.ru · https://andrai.ru/
