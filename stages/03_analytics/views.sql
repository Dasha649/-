CREATE VIEW bank.v_operator_cards AS
SELECT c.card_id,c.last4,u.client_id,u.first_name,u.last_name FROM bank.cards c JOIN bank.clients u USING(client_id);
CREATE VIEW bank.v_daily_category AS
SELECT t.trans_at::date AS day, k.category_name, count(*) AS transaction_count, sum(t.amount) AS total_amount
FROM bank.transactions t JOIN bank.categories k USING(category_id) JOIN bank.cards c USING(card_id)
GROUP BY 1,2 HAVING count(DISTINCT c.client_id)>=5;
CREATE MATERIALIZED VIEW bank.mv_monthly_category AS
SELECT date_trunc('month',t.trans_at)::date AS month,k.category_name,count(*) AS transaction_count,
 count(DISTINCT c.client_id) AS client_count,sum(t.amount) AS total_amount,round(avg(t.amount),2) AS avg_amount
FROM bank.transactions t JOIN bank.categories k USING(category_id) JOIN bank.cards c USING(card_id)
GROUP BY 1,2 HAVING count(DISTINCT c.client_id)>=5;
CREATE UNIQUE INDEX idx_mv_month_category ON bank.mv_monthly_category(month,category_name);
CREATE VIEW bank.v_monthly_totals AS SELECT month,sum(transaction_count) AS transaction_count,sum(total_amount) AS total_amount
FROM bank.mv_monthly_category GROUP BY month;
-- monthly totals include only groups that passed suppression.
