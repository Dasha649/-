import csv, random
from datetime import datetime, timedelta
from pathlib import Path
random.seed(42)
p=Path('data/demo.csv'); p.parent.mkdir(exist_ok=True)
cols='trans_date_trans_time cc_num merchant category amt first last city state zip job dob trans_num'.split()
with p.open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(cols)
    for i in range(10000):
        n=i%100; city,state,zipc=[('Boston','MA','02108'),('Austin','TX','73301')][n%2]
        w.writerow([(datetime(2019,1,1)+timedelta(hours=i)).isoformat(' '),str(9000000000000000+n),f'Shop {i%20}', ['food','travel','shopping'][i%3],f'{random.uniform(1,500):.2f}',f'Name{n}',f'Last{n}',city,state,zipc,'Teacher' if n%2 else 'Engineer','1990-01-01',f'demo-{i}'])
print(p)
