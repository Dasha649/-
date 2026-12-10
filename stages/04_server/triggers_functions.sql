-- Classification is descriptive, not credit risk or fraud.
CREATE FUNCTION bank.client_spend_level(p_client_id bigint) RETURNS text LANGUAGE plpgsql STABLE SET search_path=pg_catalog,bank AS $$
DECLARE total numeric; end_at timestamp;
BEGIN
 IF NOT EXISTS(SELECT 1 FROM bank.clients WHERE client_id=p_client_id) THEN RAISE EXCEPTION 'Unknown client %',p_client_id; END IF;
 SELECT max(trans_at) INTO end_at FROM bank.transactions;
 SELECT coalesce(sum(t.amount),0) INTO total FROM bank.transactions t JOIN bank.cards c USING(card_id)
 WHERE c.client_id=p_client_id AND t.trans_at>end_at-interval '30 days' AND t.trans_at<=end_at;
 RETURN CASE WHEN total>=5000 THEN 'HIGH' WHEN total>=1000 THEN 'MEDIUM' ELSE 'LOW' END;
END $$;
CREATE FUNCTION bank.validate_transaction() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,bank AS $$
BEGIN
 IF NEW.amount IS NULL OR NEW.amount='NaN'::numeric OR NEW.amount<=0 OR NEW.amount>100000 THEN
   RAISE EXCEPTION 'Amount must be positive and no greater than 100000 USD' USING ERRCODE='23514';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER validate_transaction BEFORE INSERT OR UPDATE ON bank.transactions FOR EACH ROW EXECUTE FUNCTION bank.validate_transaction();
CREATE FUNCTION bank.write_audit() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,bank AS $$
BEGIN
 INSERT INTO bank.audit_log(actor,login_name,table_name,operation,old_data,new_data)
 VALUES (coalesce(nullif(current_setting('role',true),'none'),session_user),session_user,TG_TABLE_NAME,TG_OP,
 CASE WHEN TG_OP IN ('UPDATE','DELETE') THEN to_jsonb(OLD) END,
 CASE WHEN TG_OP IN ('INSERT','UPDATE') THEN to_jsonb(NEW) END);
 IF TG_OP='DELETE' THEN RETURN OLD; ELSE RETURN NEW; END IF;
END $$;
CREATE TRIGGER audit_clients AFTER INSERT OR UPDATE OR DELETE ON bank.clients FOR EACH ROW EXECUTE FUNCTION bank.write_audit();
CREATE TRIGGER audit_cards AFTER INSERT OR UPDATE OR DELETE ON bank.cards FOR EACH ROW EXECUTE FUNCTION bank.write_audit();
CREATE TRIGGER audit_transactions AFTER INSERT OR UPDATE OR DELETE ON bank.transactions FOR EACH ROW EXECUTE FUNCTION bank.write_audit();
CREATE FUNCTION bank.refresh_mart() RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,bank AS $$
BEGIN REFRESH MATERIALIZED VIEW bank.mv_monthly_category; END $$;
REVOKE ALL ON FUNCTION bank.write_audit(), bank.refresh_mart(), bank.validate_transaction(),bank.client_spend_level(bigint) FROM PUBLIC;
