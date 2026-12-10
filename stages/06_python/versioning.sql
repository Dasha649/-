-- Publication pattern: transactional staging -> immutable version -> latest published pointer (view).
CREATE TABLE bank.snapshot_versions(version_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,published_at timestamptz NOT NULL DEFAULT clock_timestamp(),row_count bigint NOT NULL CHECK(row_count>=0));
CREATE TABLE bank.snapshot_rows(version_id bigint NOT NULL REFERENCES bank.snapshot_versions,month date NOT NULL,category_name text NOT NULL,transaction_count bigint NOT NULL,client_count bigint NOT NULL,total_amount numeric NOT NULL,avg_amount numeric NOT NULL,PRIMARY KEY(version_id,month,category_name));
CREATE VIEW bank.v_latest_snapshot AS SELECT r.* FROM bank.snapshot_rows r WHERE r.version_id=(SELECT max(version_id) FROM bank.snapshot_versions);
CREATE FUNCTION bank.publish_snapshot() RETURNS bigint LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,bank AS $$
DECLARE v bigint; n bigint;
BEGIN
 -- serialize publication; no partially published version is visible before commit.
 PERFORM pg_advisory_xact_lock(86104001);
 REFRESH MATERIALIZED VIEW bank.mv_monthly_category;
 SELECT count(*) INTO n FROM bank.mv_monthly_category;
 INSERT INTO bank.snapshot_versions(row_count) VALUES(n) RETURNING version_id INTO v;
 INSERT INTO bank.snapshot_rows SELECT v,month,category_name,transaction_count,client_count,total_amount,avg_amount FROM bank.mv_monthly_category;
 RETURN v;
END $$;
REVOKE ALL ON FUNCTION bank.publish_snapshot() FROM PUBLIC;
