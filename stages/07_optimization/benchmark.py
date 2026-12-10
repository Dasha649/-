"""Five real EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) comparisons.
Run in disposable local DB: temporarily removes secondary indexes. Restores in finally.
Default measures warmed cache consistently; --cold-pause prompts manual server+OS cache reset.
"""
import argparse, csv, json, os, statistics
from pathlib import Path
import psycopg
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'results'/'explain'
INDEXES=ROOT/'stages/01_analysis/indexes.sql'; DROP=Path(__file__).with_name('drop_indexes.sql')

def walk(node):
    yield node
    for p in node.get('Plans',[]): yield from walk(p)

def statements(cur):
    cur.execute('SELECT card_id,merchant_id,category_id,trans_at FROM bank.transactions ORDER BY trans_at,transaction_id LIMIT 1'); first=cur.fetchone()
    if first is None: raise ValueError('Load CSV first')
    card,merchant,category,start=first
    # Five filters, all representative of spending analytics, fixed for both phases.
    from datetime import timedelta
    return [
      ('01_card','idx_tx_card_date','SELECT count(*),sum(amount) FROM bank.transactions WHERE card_id=%s AND trans_at >= %s AND trans_at < %s',(card,start,start+timedelta(days=90))),
      ('02_merchant','idx_tx_merchant_date','SELECT count(*),sum(amount) FROM bank.transactions WHERE merchant_id=%s AND trans_at >= %s AND trans_at < %s',(merchant,start,start+timedelta(days=30))),
      ('03_category','idx_tx_category_date','SELECT count(*),avg(amount) FROM bank.transactions WHERE category_id=%s AND trans_at >= %s AND trans_at < %s',(category,start,start+timedelta(days=1))),
      ('04_day','idx_tx_date','SELECT count(*),sum(amount) FROM bank.transactions WHERE trans_at >= %s AND trans_at < %s',(start,start+timedelta(days=1))),
      ('05_large','idx_tx_amount','SELECT count(*),sum(amount) FROM bank.transactions WHERE amount >= %s',(1000,))]

def summarize(plans):
    # Representative actual run: choose closest to median execution time; never combine mismatched buffer metrics.
    median=statistics.median(p['Execution Time'] for p in plans)
    p=min(plans,key=lambda x:abs(x['Execution Time']-median)); root=p['Plan']; nodes=list(walk(root))
    return dict(ms=median,planning_ms=p['Planning Time'],hit=root.get('Shared Hit Blocks',0),read=root.get('Shared Read Blocks',0),temp_read=root.get('Temp Read Blocks',0),scan=' / '.join(sorted({n['Node Type'] for n in nodes if 'Scan' in n['Node Type']})),indexes=' / '.join(sorted({n['Index Name'] for n in nodes if 'Index Name' in n})),actual_rows=root.get('Actual Rows',0))

def exec_file(cur,path):
    for stmt in path.read_text(encoding='utf-8').split(';'):
        if stmt.strip(): cur.execute(stmt)

def main():
    a=argparse.ArgumentParser();a.add_argument('--repeats',type=int,default=3);a.add_argument('--cold-pause',action='store_true');args=a.parse_args()
    if args.repeats<1: raise ValueError('repeats must be positive')
    OUT.mkdir(parents=True,exist_ok=True)
    dsn=os.environ['BANK_DSN']
    with psycopg.connect(dsn,autocommit=True) as conn,conn.cursor() as cur:
        cur.execute('ANALYZE bank.transactions'); queries=statements(cur)
    all_results={}
    try:
        for phase in ('before','after'):
            with psycopg.connect(dsn,autocommit=True) as conn,conn.cursor() as cur:
                exec_file(cur,DROP if phase=='before' else INDEXES);cur.execute('ANALYZE bank.transactions')
            for name,index,sql,params in queries:
                plans=[]
                if not args.cold_pause:
                    with psycopg.connect(dsn,autocommit=True) as c,c.cursor() as cur:
                        cur.execute('SET jit=off');cur.execute(sql,params);cur.fetchall() # warmup not measured
                for i in range(args.repeats):
                    if args.cold_pause: input(f'{phase} {name} #{i+1}: restart PostgreSQL and clear OS file cache on dedicated host, then Enter. ')
                    with psycopg.connect(dsn,autocommit=True) as c,c.cursor() as cur:
                        cur.execute('SET jit=off');cur.execute('EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) '+sql,params); plan=cur.fetchone()[0][0]
                    plans.append(plan)
                (OUT/f'{name}_{phase}.json').write_text(json.dumps(plans,indent=2),encoding='utf-8');all_results[name,phase]=summarize(plans)
                print(name,phase,all_results[name,phase])
    finally:
        with psycopg.connect(dsn,autocommit=True) as conn,conn.cursor() as cur: exec_file(cur,INDEXES)
    rows=[]
    for name,index,sql,params in queries:
        b,a=all_results[name,'before'],all_results[name,'after'];row={'query':name,'proposed_index':index,'cache_mode':'manual_cold' if args.cold_pause else 'warm','repeats':args.repeats,'speedup':round(b['ms']/a['ms'],3) if a['ms'] else None}
        row.update({f'before_{k}':v for k,v in b.items()});row.update({f'after_{k}':v for k,v in a.items()});rows.append(row)
    with (OUT/'comparison.csv').open('w',newline='',encoding='utf-8-sig') as f: w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    lines=['# Фактические результаты EXPLAIN ANALYZE','',f'Режим: {rows[0]["cache_mode"]}; повторов: {args.repeats}; время — медиана. Буферы и тип сканирования — из ближайшего к медиане запуска.','', '| Запрос | Индекс | До, ms | После, ms | Сканирование до → после | Shared read до → после | Ускорение |','|---|---|---:|---:|---|---|---:|']
    for r in rows: lines.append(f'| {r["query"]} | {r["proposed_index"]} | {r["before_ms"]:.3f} | {r["after_ms"]:.3f} | {r["before_scan"]} → {r["after_scan"]} | {r["before_read"]} → {r["after_read"]} | {r["speedup"]} |')
    lines+=['','## Интерпретация по запросам']
    for r in rows:
        lines.append(f'- {r["query"]}: фактически использованы индексы: {r["after_indexes"] or "нет"}; shared hit {r["before_hit"]} → {r["after_hit"]}; shared read {r["before_read"]} → {r["after_read"]}; planning {r["before_planning_ms"]} → {r["after_planning_ms"]} ms. '+('Время уменьшилось.' if r['after_ms']<r['before_ms'] else 'Ускорение не подтверждено; проверьте селективность, кэш и статистику.'))
    report='\n'.join(lines)+'\n';(OUT/'comparison.md').write_text(report,encoding='utf-8')
    # Update a clearly marked section of root README with actual measurements.
    readme=ROOT/'README.md'; text=readme.read_text(encoding='utf-8'); start='<!-- BENCHMARK_START -->';end='<!-- BENCHMARK_END -->'
    if start in text and end in text: readme.write_text(text.split(start,1)[0]+start+'\n'+report+end+text.split(end,1)[1],encoding='utf-8')
if __name__=='__main__': main()
