# Описание предметной области и карта данных
База данных описывает операции по банковским картам и расходы клиентов. Она хранит информацию о клиентах, их картах, торговых организациях и покупках. Система позволяет централизованно загружать данные из CSV и проверять их качество. Оператор регистрирует покупки, а аналитик изучает структуру расходов без доступа к персональным сведениям. Руководитель использует агрегированные показатели для анализа активности клиентов и категорий покупок. Администратор управляет структурой, правами доступа и журналом изменений. На основе базы можно определить наиболее востребованные категории, торговые точки и динамику расходов. Исходные данные синтетические; банковские счета, балансы, кредиты и подтверждение подлинности операций отсутствуют.

## Сущности и ключи
| Сущность | Назначение | PK |
|---|---|---|
| states | Штаты | state_code |
| cities | Города | city_id |
| jobs | Профессии | job_id |
| clients | Клиенты | client_id |
| cards | Карты | card_id |
| merchants | Торговцы | merchant_id |
| categories | Категории | category_id |
| transactions | Покупки | transaction_id |
| audit_log | Журнал изменений | audit_id |

## Карта данных
| Источник данных | Сущность | Атрибут | Тип данных | Пример значения | Обязательность | Уникальность | Примечание |
|---|---|---|---|---|---|---|---|
| state | states | state_code | varchar(2) | MA | Да | Да | открытые; PK |
| генерация | cities | city_id | bigint | 1 | Да | Да | открытые; PK |
| state | cities | state_code | varchar(2) | MA | Да | Нет | открытые; FK states; UNIQUE совместно с city_name |
| city | cities | city_name | text | Boston | Да | Нет | открытые; UNIQUE совместно со state_code |
| генерация | jobs | job_id | bigint | 1 | Да | Да | открытые; PK |
| job | jobs | job_name | text | Teacher | Да | Да | открытые; UNIQUE |
| генерация | clients | client_id | bigint | 1 | Да | Да | ПДн*; PK |
| HMAC имени, фамилии, даты рождения, города, штата, индекса | clients | client_token | char(64) | a… (64) | Да | Да | ПДн*; UNIQUE |
| first | clients | first_name | text | Anna | Да | Нет | ПДн*;  |
| last | clients | last_name | text | Smith | Да | Нет | ПДн*;  |
| dob | clients | birth_date | date | 1990-01-01 | Да | Нет | ПДн*; CHECK |
| city, state | clients | city_id | bigint | 1 | Да | Нет | ПДн*; FK cities |
| zip | clients | postal_code | varchar(10) | 02108 | Да | Нет | ПДн*;  |
| job | clients | job_id | bigint | 1 | Да | Нет | ПДн*; FK jobs |
| генерация | cards | card_id | bigint | 1 | Да | Да | ПДн*; PK |
| HMAC cc_num | cards | card_token | char(64) | b… (64) | Да | Да | ПДн*; UNIQUE |
| ссылка на клиента | cards | client_id | bigint | 1 | Да | Нет | ПДн*; FK clients |
| cc_num последние 4 | cards | last4 | char(4) | 1234 | Да | Нет | ПДн*; CHECK |
| генерация | merchants | merchant_id | bigint | 1 | Да | Да | открытые; PK |
| merchant | merchants | merchant_name | text | Shop A | Да | Да | открытые; UNIQUE |
| генерация | categories | category_id | bigint | 1 | Да | Да | открытые; PK |
| category | categories | category_name | text | grocery_pos | Да | Да | открытые; UNIQUE |
| trans_num | transactions | transaction_id | text | demo-1 | Да | Да | тайна*; PK |
| cc_num → cards | transactions | card_id | bigint | 1 | Да | Нет | тайна*; FK cards |
| merchant | transactions | merchant_id | bigint | 1 | Да | Нет | тайна*; FK merchants |
| category | transactions | category_id | bigint | 1 | Да | Нет | тайна*; FK categories |
| trans_date_trans_time | transactions | trans_at | timestamp | 2019-01-01 10:00 | Да | Нет | тайна*;  |
| amt | transactions | amount | numeric(14,2) | 25.50 | Да | Нет | тайна*; CHECK > 0 |
| генерация | audit_log | audit_id | bigint | 1 | Да | Да | тайна*; PK |
| система | audit_log | changed_at | timestamptz | 2026-01-01 10:00+00 | Да | Нет | тайна*; DEFAULT |
| система | audit_log | actor | text | bank_operator | Да | Нет | тайна*;  |
| система | audit_log | login_name | text | bank_owner | Да | Нет | тайна*;  |
| система | audit_log | table_name | text | transactions | Да | Нет | тайна*;  |
| система | audit_log | operation | text | UPDATE | Да | Нет | тайна*; CHECK |
| OLD | audit_log | old_data | jsonb | {"amount":25.50} | Нет | Нет | ПДн/тайна*;  |
| NEW | audit_log | new_data | jsonb | {"amount":30.50} | Нет | Нет | ПДн/тайна*;  |

* Категории ПДн и тайны условно моделируются для реальной банковской системы; набор синтетический и опубликован. ФИО, дата рождения, адресные признаки и привязка карты к человеку защищаются как персональные данные в учебной модели; отдельный справочник городов/профессий сам по себе не раскрывает клиента. Суммы, время и идентификаторы операций моделируются как конфиденциальные банковские сведения (в реальной системе применима также банковская тайна; статус коммерческой тайны требует установленного режима). Токенизация не является полной анонимизацией; открытые аналитические выгрузки не предполагаются.

## Нормализация
1НФ: один атрибут — одно значение; 2НФ: атрибуты зависят от ключа; 3НФ: справочники отделены, например штат не хранится в clients и transactions, название торговца не хранится в transactions. Категория относится к операции, а не закрепляется жёстко за торговцем.

## Индексы
B-tree по (card_id, trans_at), (merchant_id, trans_at), (category_id, trans_at), trans_at, amount — для селективных фильтров и диапазонов. PK и UNIQUE создают собственные индексы. Проверка эффекта — этап 7.

## Дополнительные сущности этапа 6 (история витрины)
| Источник данных | Сущность | Атрибут | Тип данных | Пример значения | Обязательность | Уникальность | Примечание |
|---|---|---|---|---|---|---|---|
| генерация | snapshot_versions | version_id | bigint | 1 | Да | Да | PK; служебные |
| система | snapshot_versions | published_at | timestamptz | 2026-01-01 10:00+00 | Да | Нет | служебные |
| витрина | snapshot_versions | row_count | bigint | 40 | Да | Нет | CHECK ≥0; служебные |
| ссылка на версию | snapshot_rows | version_id | bigint | 1 | Да | Нет | FK; составной PK |
| витрина | snapshot_rows | month | date | 2019-01-01 | Да | Нет | составной PK; агрегат |
| витрина | snapshot_rows | category_name | text | food | Да | Нет | составной PK; агрегат |
| витрина | snapshot_rows | transaction_count | bigint | 100 | Да | Нет | агрегат |
| витрина | snapshot_rows | client_count | bigint | 20 | Да | Нет | агрегат |
| витрина | snapshot_rows | total_amount | numeric | 2500.50 | Да | Нет | агрегат |
| витрина | snapshot_rows | avg_amount | numeric | 25.01 | Да | Нет | агрегат |
