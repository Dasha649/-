# Этап 0. Выбор датасета | Аналитик
**Источник:** Sparkov Credit Card Fraud Detection, https://www.kaggle.com/datasets/kartik2112/fraud-detection. Файл fraudTrain.csv — по опубликованному описанию 1 296 675 синтетических операций за 2019–2020 годы. Подтверждение структуры и объёма: https://github.com/0xsquawk/fraud-detection и https://github.com/praveen-ramanan/Credit-Card-Fraud-Detection-Using-Transaction-Analytics. Файл fraudTest.csv не требуется. Наша задача — хранение и анализ покупок, не классификация мошенничества. Суммы в USD; времени часовой пояс не назначаем (источник его не задаёт).

1. Скачать и распаковать fraudTrain.csv в data/.
2. Создать виртуальное окружение и установить requirements.txt по корневому README.
3. Выполнить `python stages/00_dataset/profile_csv.py data/fraudTrain.csv`.
4. Проверить число строк ≥ 1 000 000, отсутствие пустых ключевых полей, дублей trans_num. Скрипт читает по 50 тыс. строк, сохраняет профиль JSON.
5. Если профиль выявил пропуски/дубли, не скрывать их: проверить исходник, описать решение. Загрузчик намеренно отклоняет невалидный пакет.

Используются trans_date_trans_time, cc_num, merchant, category, amt, first, last, city, state, zip, job, dob, trans_num. Поля gender, street, lat, long, city_pop, unix_time, merch_lat, merch_long, is_fraud, экспортный индекс и возможные дополнительные поля не нужны; метка мошенничества не используется, поэтому расходы трактуются как суммы зарегистрированных покупок, а не подтверждённые клиентом траты. Не публикуем полные номера карт, даже синтетические.

Демонстрационный CSV создаётся `python stages/00_dataset/demo_csv.py`. Это отдельный тест, не замена миллиону исходных записей.
`demo_profile_verified.json` — фактический профиль созданного тестового CSV, не профиль Kaggle.
