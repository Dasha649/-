-- 1. CTE + JOIN: top 5 clients by recorded spend in last 12 months of dataset, not current date. Owner/admin only.
WITH bounds AS (SELECT max(trans_at) AS end_at FROM bank.transactions), totals AS (
 SELECT c.client_id,sum(t.amount) AS total,count(*) AS operations FROM bank.transactions t JOIN bank.cards c USING(card_id) CROSS JOIN bounds b
 WHERE t.trans_at>b.end_at-interval '1 year' AND t.trans_at<=b.end_at GROUP BY c.client_id)
SELECT u.client_id,totals.total,totals.operations FROM totals JOIN bank.clients u USING(client_id) ORDER BY total DESC,u.client_id LIMIT 5;
-- 2. Window: purchases above 3 times category mean (not fraud diagnosis). Owner/admin only.
WITH scored AS (SELECT transaction_id,category_id,amount,avg(amount) OVER(PARTITION BY category_id) AS category_avg FROM bank.transactions)
SELECT transaction_id,category_id,amount,round(category_avg,2) AS category_avg FROM scored WHERE amount>3*category_avg ORDER BY amount DESC LIMIT 100;
-- 3. JOIN + GROUP BY: category totals.
SELECT k.category_name,count(*) AS operations,sum(t.amount) AS total FROM bank.transactions t JOIN bank.categories k USING(category_id) GROUP BY k.category_name ORDER BY total DESC;
-- 4. Top 10 merchants by turnover.
SELECT m.merchant_name,sum(t.amount) AS total,count(*) AS operations FROM bank.transactions t JOIN bank.merchants m USING(merchant_id) GROUP BY m.merchant_name ORDER BY total DESC LIMIT 10;
-- 5. Monthly dynamics, window LAG.
WITH monthly AS (SELECT date_trunc('month',trans_at)::date AS month,sum(amount) AS total FROM bank.transactions GROUP BY 1)
SELECT month,total,total-lag(total) OVER(ORDER BY month) AS change_usd FROM monthly ORDER BY month;
-- 6. Average ticket by city (client residence, not merchant location).
SELECT g.city_name,g.state_code,round(avg(t.amount),2) AS avg_amount,count(*) AS operations FROM bank.transactions t JOIN bank.cards c USING(card_id) JOIN bank.clients u USING(client_id) JOIN bank.cities g USING(city_id) GROUP BY g.city_name,g.state_code ORDER BY operations DESC LIMIT 20;
-- 7. Spend for a day; view with suppressed groups (analyst can read).
SELECT * FROM bank.v_daily_category WHERE day=DATE '2019-06-01' ORDER BY total_amount DESC;
-- 8. Monthly mart (analyst and manager can read).
SELECT * FROM bank.mv_monthly_category ORDER BY month,category_name;
