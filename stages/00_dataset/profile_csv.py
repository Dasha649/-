import argparse, json
from pathlib import Path
import pandas as pd

REQUIRED = 'trans_date_trans_time cc_num merchant category amt first last city state zip job dob trans_num'.split()
def main():
    p=argparse.ArgumentParser(); p.add_argument('csv',type=Path); p.add_argument('--out',type=Path,default=Path('results/profile.json')); a=p.parse_args()
    count=0; seen=set(); dup=0; missing={}; columns=[]
    for chunk in pd.read_csv(a.csv,dtype=str,chunksize=50_000,encoding='utf-8-sig',keep_default_na=False):
        columns=list(chunk.columns)
        absent=set(REQUIRED)-set(columns)
        if absent: raise ValueError(f'Нет столбцов: {absent}')
        count+=len(chunk)
        for c in columns: missing[c]=missing.get(c,0)+int(chunk[c].str.strip().eq('').sum())
        for x in chunk.trans_num:
            if x in seen: dup+=1
            seen.add(x)
    result=dict(rows=count, columns=columns, blank_by_column=missing, duplicate_trans_num=dup, meets_million=count>=1_000_000)
    a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8'); print(result)
    if dup or any(missing.get(c,0) for c in REQUIRED) or not count: raise SystemExit('Проверка качества не пройдена')

if __name__ == "__main__": main()
