"""CSV -> pandas chunks -> validated COPY into temporary staging -> normalized tables.
One transaction; fresh database only, no silent duplicate deletion."""
import argparse, os, json
from pathlib import Path
import pandas as pd
import psycopg
from normalize import normalize, REQUIRED

STAGE="""CREATE TEMP TABLE stage_import (
 state_code varchar(2) NOT NULL,city_name text NOT NULL,job_name text NOT NULL,client_token char(64) NOT NULL,
 first_name text NOT NULL,last_name text NOT NULL,birth_date date NOT NULL,postal_code varchar(10) NOT NULL,
 card_token char(64) NOT NULL,last4 char(4) NOT NULL,merchant_name text NOT NULL,category_name text NOT NULL,
 transaction_id text NOT NULL,trans_at timestamp NOT NULL,amount numeric(14,2) NOT NULL) ON COMMIT DROP"""
INSERTS=[
 "INSERT INTO bank.states SELECT DISTINCT state_code FROM stage_import",
 "INSERT INTO bank.cities(state_code,city_name) SELECT DISTINCT state_code,city_name FROM stage_import",
 "INSERT INTO bank.jobs(job_name) SELECT DISTINCT job_name FROM stage_import",
 """INSERT INTO bank.clients(client_token,first_name,last_name,birth_date,city_id,postal_code,job_id)
 SELECT DISTINCT s.client_token,s.first_name,s.last_name,s.birth_date,g.city_id,s.postal_code,j.job_id
 FROM stage_import s JOIN bank.cities g USING(state_code,city_name) JOIN bank.jobs j USING(job_name)""",
 """INSERT INTO bank.cards(card_token,client_id,last4)
 SELECT DISTINCT s.card_token,u.client_id,s.last4 FROM stage_import s JOIN bank.clients u USING(client_token)""",
 "INSERT INTO bank.merchants(merchant_name) SELECT DISTINCT merchant_name FROM stage_import",
 "INSERT INTO bank.categories(category_name) SELECT DISTINCT category_name FROM stage_import",
 """INSERT INTO bank.transactions(transaction_id,card_id,merchant_id,category_id,trans_at,amount)
 SELECT s.transaction_id,c.card_id,m.merchant_id,k.category_id,s.trans_at,s.amount FROM stage_import s
 JOIN bank.cards c USING(card_token) JOIN bank.merchants m USING(merchant_name) JOIN bank.categories k USING(category_name)"""
]
TABLES='states cities jobs clients cards merchants categories transactions audit_log'.split()
def load(path, allow_small=False):
    secret=os.environ['BANK_TOKEN_KEY'].encode()
    if len(secret)<16: raise ValueError('BANK_TOKEN_KEY must have at least 16 characters')
    result={}
    with psycopg.connect(os.environ['BANK_DSN']) as conn:
        with conn.cursor() as cur:
            # one loader at a time; block concurrent writes while initializing.
            cur.execute('LOCK TABLE '+','.join('bank.'+t for t in TABLES)+' IN ACCESS EXCLUSIVE MODE')
            for t in TABLES:
                cur.execute(f'SELECT EXISTS(SELECT 1 FROM bank.{t})')
                if cur.fetchone()[0]: raise ValueError('Use a fresh database; target not empty')
            cur.execute(STAGE)
            count=0
            for chunk in pd.read_csv(path,dtype=str,usecols=REQUIRED,keep_default_na=False,encoding='utf-8-sig',chunksize=50_000):
                with cur.copy('COPY stage_import FROM STDIN') as cp:
                    for row in chunk.to_dict('records'):
                        try: cp.write_row(normalize(row,secret))
                        except Exception as e: raise ValueError(f'Invalid CSV data row {count+1}: {type(e).__name__}') from None
                        count+=1
                print(f'Staged {count:,} rows')
            if not count or (count<1_000_000 and not allow_small): raise ValueError('At least one million rows required; --allow-small only for demo')
            cur.execute('ANALYZE stage_import')
            cur.execute('SELECT count(*)-count(DISTINCT transaction_id), count(*) FILTER(WHERE amount IS NULL OR trans_at IS NULL) FROM stage_import')
            dup,missing=cur.fetchone()
            if dup or missing: raise ValueError(f'Duplicates: {dup}, missing: {missing}')
            cur.execute('SELECT count(*) FROM (SELECT card_token FROM stage_import GROUP BY card_token HAVING count(DISTINCT client_token)>1) q')
            if cur.fetchone()[0]: raise ValueError('One card mapped to multiple client profiles; review source')
            cur.execute('SELECT count(*) FROM (SELECT client_token FROM stage_import GROUP BY client_token HAVING count(DISTINCT job_name)>1) q')
            if cur.fetchone()[0]: raise ValueError('Conflicting occupation for client; review source')
            for statement in INSERTS: cur.execute(statement)
            for t in TABLES:
                cur.execute(f'SELECT count(*) FROM bank.{t}'); result[t]=cur.fetchone()[0]
            if result['transactions']!=count: raise ValueError('Source/target count mismatch')
            cur.execute('SELECT count(*)-count(DISTINCT transaction_id),count(*) FILTER(WHERE amount IS NULL OR trans_at IS NULL OR card_id IS NULL OR category_id IS NULL OR merchant_id IS NULL) FROM bank.transactions')
            target_dup,target_null=cur.fetchone()
            if target_dup or target_null: raise ValueError('Target quality check failed')
            result.update(source_rows=count,source_duplicates=dup,source_key_nulls=missing,target_duplicates=target_dup,target_key_nulls=target_null,demo=allow_small)
    # Connection context committed successfully at this point.
    Path('results').mkdir(exist_ok=True)
    Path('results/load_quality.json').write_text(json.dumps(result,indent=2),encoding='utf-8'); print(result)

def main():
    p=argparse.ArgumentParser();p.add_argument('csv',type=Path);p.add_argument('--allow-small',action='store_true'); a=p.parse_args();load(a.csv,a.allow_small)
if __name__=='__main__': main()
