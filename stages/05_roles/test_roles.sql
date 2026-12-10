-- Run with psql -v ON_ERROR_STOP=1 as technical superuser, on a populated DB.
BEGIN;
SET LOCAL ROLE bank_analyst;
SELECT * FROM bank.mv_monthly_category LIMIT 2;
DO $$ BEGIN
 BEGIN PERFORM first_name FROM bank.clients LIMIT 1; RAISE EXCEPTION 'FAIL analyst can read clients'; EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS analyst cannot read clients'; END;
 BEGIN DELETE FROM bank.transactions WHERE false; RAISE EXCEPTION 'FAIL analyst can delete'; EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS analyst cannot delete transactions'; END;
END $$;
RESET ROLE;
SET LOCAL ROLE bank_operator;
SELECT card_id,last4 FROM bank.v_operator_cards LIMIT 2;
-- update one row and verify audit as owner below
UPDATE bank.transactions SET amount=amount WHERE transaction_id=(SELECT min(transaction_id) FROM bank.transactions);
DO $$ BEGIN
 BEGIN DELETE FROM bank.transactions WHERE false; RAISE EXCEPTION 'FAIL operator can delete'; EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS operator cannot delete'; END;
 BEGIN PERFORM * FROM bank.audit_log LIMIT 1; RAISE EXCEPTION 'FAIL operator can read audit'; EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS operator cannot read audit'; END;
END $$;
RESET ROLE;
DO $$ BEGIN IF NOT EXISTS(SELECT 1 FROM bank.audit_log WHERE actor='bank_operator' AND operation='UPDATE') THEN RAISE EXCEPTION 'FAIL operator audit missing'; END IF; RAISE NOTICE 'PASS operator audit'; END $$;
SET LOCAL ROLE bank_manager;
SELECT * FROM bank.v_monthly_totals LIMIT 2;
DO $$ BEGIN
 BEGIN PERFORM * FROM bank.v_daily_category LIMIT 1; RAISE EXCEPTION 'FAIL manager can read daily view'; EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS manager cannot read daily view'; END;
END $$;
RESET ROLE;
SET LOCAL ROLE bank_admin;
SELECT count(*) FROM bank.audit_log;
DO $$ BEGIN
 BEGIN DELETE FROM bank.audit_log WHERE false; RAISE EXCEPTION 'FAIL admin can delete audit'; EXCEPTION WHEN insufficient_privilege THEN RAISE NOTICE 'PASS admin cannot delete audit'; END;
END $$;
RESET ROLE;
ROLLBACK;
