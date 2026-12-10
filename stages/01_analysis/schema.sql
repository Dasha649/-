-- Run once on a fresh database as owner. PostgreSQL 16.
BEGIN;
CREATE SCHEMA bank;
SET search_path=bank,public;
CREATE TABLE states (state_code varchar(2) PRIMARY KEY CHECK (state_code ~ '^[A-Z]{2}$'));
CREATE TABLE cities (city_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, state_code varchar(2) NOT NULL REFERENCES states, city_name text NOT NULL CHECK (btrim(city_name)<>''), UNIQUE(state_code,city_name));
CREATE TABLE jobs (job_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, job_name text NOT NULL UNIQUE CHECK(btrim(job_name)<>''));
CREATE TABLE clients (client_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, client_token char(64) NOT NULL UNIQUE, first_name text NOT NULL, last_name text NOT NULL, birth_date date NOT NULL CHECK(birth_date>=DATE '1900-01-01'), city_id bigint NOT NULL REFERENCES cities, postal_code varchar(10) NOT NULL, job_id bigint NOT NULL REFERENCES jobs);
CREATE TABLE cards (card_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, card_token char(64) NOT NULL UNIQUE, client_id bigint NOT NULL REFERENCES clients, last4 char(4) NOT NULL CHECK(last4 ~ '^[0-9]{4}$'));
CREATE TABLE merchants (merchant_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, merchant_name text NOT NULL UNIQUE CHECK(btrim(merchant_name)<>''));
CREATE TABLE categories (category_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, category_name text NOT NULL UNIQUE CHECK(btrim(category_name)<>''));
CREATE TABLE transactions (transaction_id text PRIMARY KEY, card_id bigint NOT NULL REFERENCES cards, merchant_id bigint NOT NULL REFERENCES merchants, category_id bigint NOT NULL REFERENCES categories, trans_at timestamp NOT NULL, amount numeric(14,2) NOT NULL CHECK(amount>0 AND amount<>'NaN'::numeric));
CREATE TABLE audit_log (audit_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, changed_at timestamptz NOT NULL DEFAULT clock_timestamp(), actor text NOT NULL, login_name text NOT NULL, table_name text NOT NULL, operation text NOT NULL CHECK(operation IN ('INSERT','UPDATE','DELETE')), old_data jsonb, new_data jsonb);
COMMIT;
-- Secondary indexes are in indexes.sql; baseline benchmarking removes only these.
