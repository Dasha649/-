"""Rebuild report.pdf; pip install reportlab. Set REPORT_FONT_DIR if DejaVu Sans is elsewhere."""
from pathlib import Path
import os, csv, json
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image as PILImage
R=Path(__file__).resolve().parent
F=Path(os.environ.get('REPORT_FONT_DIR','/usr/share/fonts/truetype/dejavu'))
for name,file in [('DejaVu','DejaVuSans.ttf'),('DejaVu-Bold','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(name,str(F/file)))
navy=colors.HexColor('#163653'); gray=colors.HexColor('#506071'); pale=colors.HexColor('#e8eff5')
styles={
 'title':ParagraphStyle('Title',fontName='DejaVu-Bold',fontSize=22,leading=29,textColor=navy,spaceAfter=18),
 'h':ParagraphStyle('Heading',fontName='DejaVu-Bold',fontSize=15,leading=20,textColor=navy,spaceBefore=10,spaceAfter=10),
 'sub':ParagraphStyle('Sub',fontName='DejaVu-Bold',fontSize=11,leading=15,textColor=navy,spaceBefore=9,spaceAfter=5),
 'p':ParagraphStyle('Body',fontName='DejaVu',fontSize=10.4,leading=15,spaceAfter=8),
 'small':ParagraphStyle('Small',fontName='DejaVu',fontSize=8.5,leading=12,spaceAfter=5,textColor=gray),
 'th':ParagraphStyle('TH',fontName='DejaVu-Bold',fontSize=8.4,leading=11,textColor=colors.white),
 'td':ParagraphStyle('TD',fontName='DejaVu',fontSize=8.4,leading=11),
}
flow=[]
def p(s,style='p'):flow.append(Paragraph(escape(s),styles[style]))
def h(s):p(s,'h')
def sub(s):p(s,'sub')
def page():flow.append(PageBreak())
def table(headers,rows,widths):
 data=[[Paragraph(escape(str(x)),styles['th']) for x in headers]]+[[Paragraph(escape(str(x)),styles['td']) for x in row] for row in rows]
 t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),navy),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,pale]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,0),(-1,0),0.5,navy)]));flow.append(t);flow.append(Spacer(1,8))
def img(path,maxw=484,maxh=480):
 path=R/path
 with PILImage.open(path) as a:w,hh=a.size
 scale=min(maxw/w,maxh/hh);flow.append(Image(str(path),width=w*scale,height=hh*scale));flow.append(Spacer(1,6))
def footer(c,doc):
 c.setStrokeColor(colors.HexColor('#cdd7df'));c.line(55,43,A4[0]-55,43);c.setFont('DejaVu',8);c.setFillColor(gray);c.drawString(55,29,'Базы данных / групповой проект');c.drawRightString(A4[0]-55,29,str(doc.page))
flow.append(Spacer(1,95));p('ГРУППОВАЯ РАБОТА ПО ДИСЦИПЛИНЕ «БАЗЫ ДАННЫХ»','small');p('База данных операций по банковским картам и расходов клиентов','title');p('Пояснительная записка','h');p('PostgreSQL 16 • Python • pandas • psycopg');flow.append(Spacer(1,24));p('Аналитик: ______________________________');p('Администратор: _________________________');p('Разработчик: ____________________________');p('Группа: _________________________________');p('Преподаватель: __________________________');flow.append(Spacer(1,36));p('2026','sub');p('Проектная версия. Фактические результаты запуска отражаются в разделе 7 при наличии файлов измерений.','small');page()
h('Введение. Цель и задачи')
p('Цель проекта — спроектировать и реализовать реляционную базу данных карточных покупок, которая обеспечивает хранение, контроль целостности, разграничение доступа и аналитическую обработку расходов клиентов.')
p('Работа построена по этапам 0–7 методических указаний. Задачи включают выбор источника, нормализацию, карту данных, роли, аналитические запросы, серверный код, программный доступ и сравнение планов запросов. Примеры кредитного кейса заменены эквивалентными задачами карточных операций; это изменение следует согласовать с преподавателем.')
sub('Этапы и результаты')
table(['Этап','Ответственный','Результат'],[(0,'Аналитик','Выбор и профилирование CSV'),(1,'Аналитик','Карта данных, ER, DDL, индексы'),(2,'Аналитик','Матрица доступа и защита'),(3,'Аналитик','8 запросов, VIEW, MATERIALIZED VIEW'),(4,'Администратор','PL/pgSQL, триггеры, аудит, статистика'),(5,'Администратор','Четыре роли и тесты запретов'),(6,'Разработчик','COPY, pandas, транзакции, версии'),(7,'Разработчик','5 пар планов EXPLAIN ANALYZE')],[45,118,322])
sub('Этап 0. Исходные данные')
p('Используется синтетический Sparkov Credit Card Fraud Detection, файл fraudTrain.csv. По опубликованным описаниям содержит 1 296 675 операций в 2019–2020 годах. В проекте используются идентификаторы операций, дата, сумма, карта, клиент, категория и торговец. Метка мошенничества не используется, поэтому сумма означает зарегистрированную покупку, а не гарантированно признанный клиентом расход. Денежная единица — USD.')
p('Исходник не входит в архив. Скрипт profile_csv.py проверяет число строк, обязательные поля и дубли. Исходные данные не проверены локально. Демо из 10 000 записей используется только для самостоятельного тестирования.','small');page()
h('Этап 1. Проектирование базы данных')
p('Данные о клиенте, карте, городе, профессии, торговце и категории выделены из плоского CSV в отдельные сущности. Операция хранит ключи связанных записей. Это снижает повторение данных и позволяет изменять справочную информацию независимо от операций.')
table(['Таблица','Назначение','Ключ'],[
 ('states','Штаты','state_code'),('cities','Города','city_id'),('jobs','Профессии','job_id'),('clients','Клиенты','client_id'),('cards','Карты','card_id'),('merchants','Торговцы','merchant_id'),('categories','Категории расходов','category_id'),('transactions','Операции','transaction_id'),('audit_log','Журнал изменений','audit_id'),('snapshot_versions','Версии витрины','version_id'),('snapshot_rows','Строки версии','version_id, month, category_name')],[145,162,178])
sub('Целостность и типы')
p('PRIMARY KEY идентифицирует запись; FOREIGN KEY контролирует существование связанной сущности; UNIQUE препятствует дублированию бизнес-ключей; NOT NULL обеспечивает обязательность; CHECK ограничивает значения. Суммы хранятся в numeric(14,2), время — timestamp, идентификаторы — bigint или text. Связь города со штатом, клиента с картой и карты с операциями имеет тип один-ко-многим.')
p('Полная карта атрибутов: docs/analysis/data_map.md. Пять вторичных B-tree индексов находятся в stages/01_analysis/indexes.sql. Схема создаётся скриптом sql/schema.sql.')
page();h('Этап 1. Диаграммы')
p('Рисунок 1. ER-диаграмма: связи 1:N; пунктир — запись аудита, не внешний ключ. История витрины вынесена в отдельные сущности.')
img('docs/diagrams/er_diagram.png',484,480)
p('Диаграмма доступна в исходном PNG с полным разрешением: docs/diagrams/er_diagram.png. DOT-исходник находится в папке этапа 1.','small')
sub('Поток данных')
img('docs/analysis/data_flow.png',484,150)
p('Рисунок 2. CSV → проверка Python → временная таблица → нормализованная БД → витрина → пользователи.','small');page()
h('Этапы 2–3. Доступ и аналитика')
sub('Матрица доступа и защита')
table(['Роль','Доступ'],[('bank_admin','CRUD основных таблиц, чтение журнала, публикация витрины'),('bank_operator','Чтение справочников и ограниченного представления карт, INSERT/UPDATE/SELECT операций'),('bank_analyst','Чтение агрегированных дневных и месячных представлений'),('bank_manager','Чтение месячной витрины и итогов')],[135,350])
p('ФИО, дата рождения, адресные признаки и связанный идентификатор карты в учебной модели защищаются как персональные данные. Детальные операции конфиденциальны. Аналитик получает агрегаты по группам минимум из пяти клиентов без индивидуальных идентификаторов. Полные номера карт заменяются HMAC-токенами; сохраняются последние четыре цифры. Для реального банка нужны TLS, шифрование резервов, защищённое хранение секретов и установленная политика доступа. Исходник синтетический; указанные меры моделируют требования безопасности.')
sub('Аналитические SQL-запросы')
table(['№','Задача','Конструкция'],[(1,'Топ-5 клиентов по сумме за год','CTE, JOIN'),(2,'Покупки выше трёх средних по категории','AVG OVER'),(3,'Расходы по категориям','JOIN, GROUP BY'),(4,'Топ торговцев по обороту','JOIN, GROUP BY'),(5,'Динамика по месяцам','CTE, LAG'),(6,'Средний чек по городу проживания','JOIN, GROUP BY'),(7,'Категории расходов за день','VIEW'),(8,'Месячная витрина','MATERIALIZED VIEW')],[28,295,162])
p('VIEW вычисляется при обращении. MATERIALIZED VIEW хранит агрегированные строки и обновляется REFRESH. Индивидуальные аналитические запросы выполняет доверенный администратор; аналитик читает только витрины.','small');page()
h('Этапы 4–5. Серверный код и роли')
sub('Функции и триггеры')
p('Функция client_spend_level принимает идентификатор клиента, рассчитывает зарегистрированные расходы за 30 дней от максимальной даты в наборе и возвращает LOW, MEDIUM или HIGH. Пороги 1 000 и 5 000 USD условны и не выражают кредитный риск.')
p('Триггер BEFORE INSERT OR UPDATE отклоняет неположительную сумму и сумму свыше учебного лимита 100 000 USD с кодом SQLSTATE 23514. Триггеры AFTER INSERT/UPDATE/DELETE для клиентов, карт и операций сохраняют время, роль, логин и старые/новые строки JSONB в audit_log. Аудит выполняется в той же транзакции и откатывается вместе с ней.')
p('SECURITY DEFINER позволяет защищённой функции писать в журнал от имени владельца. search_path фиксирован, а обычные роли не могут создавать объекты в схеме bank. Прямые изменения журнала не предоставлены прикладным ролям.')
sub('Права доступа')
p('GRANT USAGE выдаёт доступ к схеме, SELECT/INSERT/UPDATE назначаются только необходимым объектам. REVOKE от PUBLIC ограничивает доступ по умолчанию. Четыре роли NOLOGIN предназначены для выдачи членства отдельным логинам. Скрипт test_roles.sql проверяет разрешения через SET ROLE и перехватывает insufficient_privilege. test_triggers.sql проверяет отклонение суммы и записи трёх операций аудита, затем откатывает тестовые изменения.')
sub('Мониторинг')
p('pg_stat_statements содержит счётчик вызовов, суммарное и среднее время выполнения и буферы. pg_stat_user_tables и pg_stat_user_indexes позволяют оценивать число сканирований; pg_total_relation_size показывает размер таблиц с индексами и TOAST. Скрипт statistics.sql формирует отчёт. Фактические показатели требуют запуска PostgreSQL.')
p('Файлы: stages/04_server/triggers_functions.sql, statistics.sql, test_triggers.sql; stages/05_roles/roles.sql, test_roles.sql.','small');page()
h('Этап 6. Программный доступ')
sub('Загрузка и качество данных')
p('pandas читает CSV порциями по 50 000 строк. Python проверяет обязательные поля, дату, сумму и токенизирует идентификаторы. psycopg COPY передаёт записи во временную таблицу. Затем INSERT SELECT DISTINCT формирует справочники, а JOIN связывает их с операциями. Все действия выполняются в одной транзакции. При нарушении целостности загрузка откатывается.')
p('Проверяются число строк, дубли trans_num, пропуски ключевых значений и согласованность карточного и клиентского профиля. При успешной загрузке число операций должно совпасть с числом строк CSV. Для сдачи требуется не менее миллиона операций; флаг --allow-small предусмотрен только для демо.')
sub('Доступ, транзакции, выгрузка')
p('db_access.py реализует параметризованный SELECT по client_id. Две вставки в транзакции показывают откат при отрицательной сумме; отдельный UPDATE демонстрирует успешную фиксацию. После этого материализованная витрина выгружается в pandas DataFrame и CSV. Параметры передаются через %s, а не конкатенируются со строкой SQL.')
sub('Паттерн переливки и версионирования')
p('Переливка реализована через staging и нормализованные таблицы. Публикация витрины создаёт запись версии и копирует строки агрегатов в snapshot_rows. Представление v_latest_snapshot выбирает последнюю версию. Advisory lock сериализует публикации; транзакция исключает частично видимый снимок. Старые версии сохраняются. Точные файлы преподавателя с описанием паттернов не приложены, поэтому реализацию следует сверить с ними.')
sub('Локальные проверки')
p('Четыре unit-теста normalize.py выполнены успешно. Профиль специально сгенерированного CSV: 10 000 строк, 0 пустых обязательных полей, 0 повторов trans_num. Синтаксис Python-файлов проверен compileall. Проверка не эквивалентна интеграционному запуску PostgreSQL на исходном наборе.')
p('Файлы: stages/06_python/normalize.py, load_data.py, db_access.py, versioning.sql, test_normalize.py.','small');page()
h('Этап 7. Оптимизация запросов')
p('Метод оптимизации — пять B-tree индексов. benchmark.py фиксирует одинаковые параметры, удаляет вторичные индексы, выполняет ANALYZE и EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON), затем создаёт индексы и повторяет запросы. Первичные ключи не удаляются. Сравнение включает время исполнения, типы сканирования, фактически использованные индексы и буферы.')
comp=R/'results/explain/comparison.csv'
if comp.exists():
 with comp.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
 table(['Запрос / индекс','До, мс','После, мс','Типы сканирования до → после'],[(r['query']+' / '+r['proposed_index'],r['before_ms'],r['after_ms'],r['before_scan']+' → '+r['after_scan']) for r in rows],[180,55,55,195]);p('Фактические показатели из comparison.csv; режим: '+rows[0]['cache_mode']+'. Подробные планы — results/explain/.')
else:
 table(['Запрос','Индекс','До, мс','После, мс'],[('Карта / 90 дней','idx_tx_card_date','—','—'),('Торговец / 30 дней','idx_tx_merchant_date','—','—'),('Категория / день','idx_tx_category_date','—','—'),('Операции / день','idx_tx_date','—','—'),('Крупные покупки','idx_tx_amount','—','—')],[166,185,67,67]);p('Замеры отсутствуют: в среде подготовки нет PostgreSQL и исходного CSV. После запуска скрипта таблица в README.md заполняется автоматически. Для обновления этой записки запустите build_report.py.')
p('Индекс может не использоваться, если последовательный проход дешевле. Shared Hit — буфер уже в shared_buffers; Shared Read — загрузка блока в shared_buffers (не обязательно с физического диска). По умолчанию применяется одинаковый прогретый режим; для холодных измерений предусмотрена ручная процедура на выделенном хосте. Не следует искусственно запрещать Seq Scan.')
sub('Заключение')
p('Подготовлены исходный код, схема, карта данных, матрица доступа, диаграммы, SQL-запросы, функции и триггеры, роли, загрузчик, версия витрины, скрипты тестов и измерений. До сдачи необходимо выполнить полный запуск на исходном наборе, сохранить результаты, проверить критерии семинара 14 и согласовать адаптацию кредитного примера.')
sub('Источники')
for line in ['1. Методические указания «Групповая работа по дисциплине Базы данных» (methodology.md).','2. Sparkov Credit Card Fraud Detection: https://www.kaggle.com/datasets/kartik2112/fraud-detection','3. PostgreSQL 16: https://www.postgresql.org/docs/16/','4. Федеральные законы № 152-ФЗ и № 149-ФЗ (указаны в методичке).','5. psycopg: https://www.psycopg.org/psycopg3/docs/; pandas: https://pandas.pydata.org/docs/']:p(line,'small')
SimpleDocTemplate(str(R/'report.pdf'),pagesize=A4,leftMargin=55,rightMargin=55,topMargin=49,bottomMargin=57,title='База данных операций по банковским картам и расходов клиентов',author='Групповой проект').build(flow,onFirstPage=footer,onLaterPages=footer)
