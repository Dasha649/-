-- A transaction is rolled back, so demo changes do not remain in the project data.
BEGIN;
DO $$
DECLARE tid text; original numeric; n bigint; demo_id text := 'audit-test-'||gen_random_uuid()::text;
BEGIN
 SELECT transaction_id,amount INTO STRICT tid,original FROM bank.transactions ORDER BY transaction_id LIMIT 1;
 BEGIN UPDATE bank.transactions SET amount=-1 WHERE transaction_id=tid;
 RAISE EXCEPTION 'FAIL: negative amount accepted'; EXCEPTION WHEN check_violation THEN RAISE NOTICE 'PASS: negative amount rejected'; END;
 INSERT INTO bank.transactions(transaction_id,card_id,merchant_id,category_id,trans_at,amount)
 SELECT demo_id,card_id,merchant_id,category_id,trans_at,amount FROM bank.transactions WHERE transaction_id=tid;
 UPDATE bank.transactions SET amount=original WHERE transaction_id=demo_id;
 DELETE FROM bank.transactions WHERE transaction_id=demo_id;
 SELECT count(*) INTO n FROM bank.audit_log WHERE table_name='transactions' AND (new_data->>'transaction_id'=demo_id OR old_data->>'transaction_id'=demo_id);
 IF n<>3 THEN RAISE EXCEPTION 'FAIL: no audit record'; END IF;
 RAISE NOTICE 'PASS: audit INSERT, UPDATE, DELETE; records=%',n;
END $$;
SELECT bank.client_spend_level((SELECT min(client_id) FROM bank.clients));
ROLLBACK;
