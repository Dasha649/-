# База данных операций по банковским картам и расходов клиентов
Групповой проект по дисциплине «Базы данных». PostgreSQL 16, Python, pandas, psycopg. Датасет Sparkov (fraudTrain.csv), 1 296 675 строк по опубликованному описанию. Имена участников: **Романец Дарья, Коновалова Мария** (аналитик, администратор, разработчик).

## Структура репозитория
| Папка | Этап / роль | Содержимое |
|---|---|---|
| stages/00_dataset | 0 / аналитик | источник, профиль CSV, демогенератор |
| stages/01_analysis | 1 / аналитик | карта данных, схема SQL, индексы, ER и потоки |
| stages/02_access | 2 / аналитик | матрица доступа и защита |
| stages/03_analytics | 3 / аналитик | 8 запросов, VIEW, MATERIALIZED VIEW |
| stages/04_server | 4 / администратор | функции, триггеры, аудит, статистика, тесты |
| stages/05_roles | 5 / администратор | DCL, проверки прав |
| stages/06_python | 6 / разработчик | пакетная загрузка, проверка качества, Python-доступ, версионирование |
| stages/07_optimization | 7 / разработчик | EXPLAIN, индексы, сравнение |
| docs/, sql/, python/ | структура методички | копии документации и входные скрипты, ссылающиеся на этапы |
| data/, results/ | локальные данные | CSV и доказательства запуска, исключены из Git по умолчанию |
| report.pdf | пояснительная записка | проектная часть и ограничения проверки |


## Запуск (Windows PowerShell, самый простой вариант: Docker Desktop)
Установите Docker Desktop (с Docker Compose), Python 3.11+ и Git. Откройте терминал VS Code в папке проекта. Команды выполнять по одной; при ошибке остановиться и исправить её. База должна быть новой. Порт 5432 должен быть свободен.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:BANK_DSN = 'postgresql://bank_owner:local_demo_password@localhost:5432/bank_cards'
$env:BANK_TOKEN_KEY = ( .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))" )
docker compose up -d
docker compose exec db pg_isready -U bank_owner -d bank_cards
```

### 0–1. Датасет, схема, загрузка
Скачайте https://www.kaggle.com/datasets/kartik2112/fraud-detection, извлеките fraudTrain.csv в data/. Демо ниже — альтернатива только для проверки кода, не сдачи.

```powershell
.\.venv\Scripts\python.exe stages/00_dataset/profile_csv.py data/fraudTrain.csv
docker compose exec db psql -X -U bank_owner -d bank_cards -v ON_ERROR_STOP=1 -f /project/sql/schema.sql
.\.venv\Scripts\python.exe stages/06_python/load_data.py data/fraudTrain.csv
```

### 2–6. Витрины, сервер, версии, роли, тесты
Матрица доступа — этап 2. Технический порядок зависимостей: сначала views, triggers, versioning, затем roles. Загрузка сделана раньше, чтобы не создать миллион записей аудита первичного импорта.

```powershell
docker compose exec db psql -X -U bank_owner -d bank_cards -v ON_ERROR_STOP=1 -f /project/sql/views.sql
docker compose exec db psql -X -U bank_owner -d bank_cards -v ON_ERROR_STOP=1 -f /project/sql/triggers_functions.sql
docker compose exec db psql -X -U bank_owner -d bank_cards -v ON_ERROR_STOP=1 -f /project/sql/versioning.sql
docker compose exec db psql -X -U bank_owner -d bank_cards -v ON_ERROR_STOP=1 -f /project/sql/roles.sql
docker compose exec db psql -X -U bank_owner -d bank_cards -v ON_ERROR_STOP=1 -f /project/sql/queries.sql
docker compose exec db psql -X -U bank_owner -d bank_cards -v ON_ERROR_STOP=1 -f /project/stages/04_server/test_triggers.sql 2>&1 | Tee-Object results/trigger_test.txt
docker compose exec db psql -X -U bank_owner -d bank_cards -v ON_ERROR_STOP=1 -f /project/stages/05_roles/test_roles.sql 2>&1 | Tee-Object results/role_test.txt
.\.venv\Scripts\python.exe stages/06_python/test_normalize.py
.\.venv\Scripts\python.exe python/db_access.py demo
.\.venv\Scripts\python.exe python/db_access.py publish
```

### 7. Оптимизация и статистика
```powershell
.\.venv\Scripts\python.exe stages/07_optimization/benchmark.py
docker compose exec db psql -X -U bank_owner -d bank_cards -v ON_ERROR_STOP=1 -f /project/stages/04_server/statistics.sql 2>&1 | Tee-Object results/server_stats.txt
```

## Результаты EXPLAIN ANALYZE
<!-- BENCHMARK_START -->
Фактические значения пока отсутствуют; таблицу автоматически заполняет benchmark.py.

| Запрос | Индекс | До, ms | После, ms | Тип сканирования до/после |
|---|---|---|---|---|
| Карта за 90 дней | idx_tx_card_date | — | — | — |
| Торговец за месяц | idx_tx_merchant_date | — | — | — |
| Категория за день | idx_tx_category_date | — | — | — |
| Операции за день | idx_tx_date | — | — | — |
| Крупные покупки | idx_tx_amount | — | — | — |
<!-- BENCHMARK_END -->
