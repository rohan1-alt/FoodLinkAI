"""Convert the quoted GitHub mirror to daily product totals."""
import csv, sys
from pathlib import Path
import pandas as pd

items = ['TRADITIONAL BAGUETTE', 'BAGUETTE', 'BANETTE']
with open(sys.argv[1], encoding='utf-8-sig', newline='') as f:
    rows = csv.reader(f)
    next(rows)
    records = [next(csv.reader([r[0]])) if len(r)==1 else r for r in rows]
assert len(records)==234005
data = pd.DataFrame(records,columns=['id','date','time','ticket','item','qty','price'])
data.qty = pd.to_numeric(data.qty)
data['period'] = (data.time >= '16:00').astype(int)
out = pd.DataFrame(index=sorted(data.date.unique()))
for period in (0,1):
    for j,item in enumerate(items):
        part = data[(data.item==item)&(data.period==period)&(data.qty>0)]
        out[f'{["before","after"][period]}{j}'] = part.groupby('date').qty.sum()
assert len(out)==600
out.fillna(0).astype(int).to_csv(Path(__file__).with_name('daily.csv'),index_label='date')
