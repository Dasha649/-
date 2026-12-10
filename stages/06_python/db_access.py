"""Examples: parameterized SELECT, transaction with rollback, pandas CSV, version publication."""
import argparse, os, uuid, json
from pathlib import Path
import pandas as pd
import psycopg

def select_client(conn, client_id):
    with conn.cursor() as cur:
        cur.execute("""SELECT client_id,count(t.transaction_id),coalesce(sum(t.amount),0)
        FROM bank.clients u LEFT JOIN bank.cards c USING(client_id) LEFT JOIN bank.transactions t USING(card_id)
        WHERE u.client_id=%s GROUP BY client_id""",(client_id,))
        return cur.fetchone()

def test_transaction(conn):
    # Autocommit connection; transaction() starts a real transaction and rolls back on exception.
    with conn.cursor() as cur:
        cur.execute('SELECT card_id,merchant_id,category_id,trans_at,amount FROM bank.transactions LIMIT 1'); base=cur.fetchone()
    if base is None: raise ValueError('Load CSV first')
    good='demo-'+uuid.uuid4().hex; bad='demo-'+uuid.uuid4().hex
    insert='INSERT INTO bank.transactions(transaction_id,card_id,merchant_id,category_id,trans_at,amount) VALUES(%s,%s,%s,%s,%s,%s)'
    try:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(insert,(good,*base));cur.execute(insert,(bad,*base[:-1],-1))
    except psycopg.errors.CheckViolation:
        print('PASS: invalid amount rejected, transaction rolled back')
    else: raise RuntimeError('Invalid transaction unexpectedly accepted')
    with conn.cursor() as cur:
        cur.execute('SELECT count(*) FROM bank.transactions WHERE transaction_id IN (%s,%s)',(good,bad))
        if cur.fetchone()[0]: raise RuntimeError('Rollback failed')
    # Successful transaction demonstrated by updating existing row to same amount (no financial change).
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute('UPDATE bank.transactions SET amount=amount WHERE transaction_id=(SELECT min(transaction_id) FROM bank.transactions)')
            if cur.rowcount!=1: raise RuntimeError('Expected one row')
    print('PASS: update committed')

def export_mart(conn, out):
    with conn.cursor() as cur:
        cur.execute('SELECT * FROM bank.mv_monthly_category ORDER BY month,category_name')
        df=pd.DataFrame(cur.fetchall(),columns=[d.name for d in cur.description])
    df.to_csv(out,index=False,encoding='utf-8-sig'); print(f'Exported {len(df)} rows to {out}')

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['demo','export','publish']);p.add_argument('--client-id',type=int);a=p.parse_args()
    Path('results').mkdir(exist_ok=True)
    with psycopg.connect(os.environ['BANK_DSN'],autocommit=True) as conn:
        if a.mode=='demo':
            with conn.cursor() as cur:
                cur.execute('SELECT min(client_id) FROM bank.clients'); cid=a.client_id or cur.fetchone()[0]
            print('Parameterized SELECT:',select_client(conn,cid));test_transaction(conn)
        if a.mode=='publish':
            with conn.transaction():
                with conn.cursor() as cur:
                    cur.execute('SELECT bank.publish_snapshot()'); print('Published version:',cur.fetchone()[0])
        export_mart(conn,Path('results/monthly_category.csv'))
if __name__=='__main__': main()
