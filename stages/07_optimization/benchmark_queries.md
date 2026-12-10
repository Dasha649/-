# Набор запросов для измерений
Параметры фиксируются по первой операции исходной базы и одинаковы до/после. SQL с параметрами находится в benchmark.py.

| Запрос | Фильтр | Агрегат | Индекс |
|---|---|---|---|
| 01_card | card_id и диапазон 90 дней | COUNT, SUM | idx_tx_card_date |
| 02_merchant | merchant_id и диапазон 30 дней | COUNT, SUM | idx_tx_merchant_date |
| 03_category | category_id и диапазон 1 день | COUNT, AVG | idx_tx_category_date |
| 04_day | диапазон 1 день | COUNT, SUM | idx_tx_date |
| 05_large | amount ≥ 1000 | COUNT, SUM | idx_tx_amount |

Это дополнительные 5 запросов оптимизации к 8 аналитическим запросам этапа 3. Сравнение исполняет PostgreSQL, а не Python.
