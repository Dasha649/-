BEGIN;
DO $$ DECLARE r text; BEGIN FOREACH r IN ARRAY ARRAY['bank_admin','bank_operator','bank_analyst','bank_manager'] LOOP
 IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname=r) THEN EXECUTE format('CREATE ROLE %I NOLOGIN',r); END IF;
END LOOP; END $$;
REVOKE ALL ON SCHEMA bank FROM PUBLIC;
REVOKE ALL ON ALL TABLES IN SCHEMA bank FROM PUBLIC;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA bank FROM PUBLIC;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA bank FROM PUBLIC;
GRANT USAGE ON SCHEMA bank TO bank_admin,bank_operator,bank_analyst,bank_manager;
GRANT SELECT,INSERT,UPDATE,DELETE ON bank.states,bank.cities,bank.jobs,bank.clients,bank.cards,bank.merchants,bank.categories,bank.transactions TO bank_admin;
GRANT SELECT ON ALL TABLES IN SCHEMA bank TO bank_admin;
GRANT USAGE,SELECT ON ALL SEQUENCES IN SCHEMA bank TO bank_admin;
GRANT EXECUTE ON FUNCTION bank.client_spend_level(bigint),bank.refresh_mart(),bank.publish_snapshot() TO bank_admin;
GRANT SELECT ON bank.states,bank.cities,bank.jobs,bank.merchants,bank.categories,bank.v_operator_cards TO bank_operator;
GRANT SELECT,INSERT,UPDATE ON bank.transactions TO bank_operator;
GRANT SELECT ON bank.v_daily_category,bank.mv_monthly_category,bank.v_monthly_totals,bank.v_latest_snapshot TO bank_analyst;
GRANT SELECT ON bank.mv_monthly_category,bank.v_monthly_totals,bank.v_latest_snapshot TO bank_manager;
COMMIT;
