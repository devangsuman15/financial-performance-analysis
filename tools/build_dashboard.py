"""Make the offline HTML dashboard from the two CSV sources."""
import json,csv
from pathlib import Path
project=Path(__file__).resolve().parents[1]
def read(name):
    with (project/'data'/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
accounts=['Net sales','Materials','Payroll','Freight','Energy','Overheads']
rows=[[r['FY'],int(r['Period']),r['Department'],accounts.index(r['Account']),int(r['Budget']),int(r['Actual'])] for r in read('ledger.csv')]
drivers=read('drivers.csv')
rates={s:[next(float(r['Growth']) for r in drivers if r['Case']==s and r['Account']==a) for a in accounts] for s in ('Base','Downside','Upside')}
source=(project/'tools/dashboard.html.in').read_text(encoding='utf-8')
out=source.replace('__ROWS__',json.dumps(rows,separators=(',',':')).replace('<','\\u003c')).replace('__DRIVERS__',json.dumps(rates))
(project/'Dashboard.html').write_text(out,encoding='utf-8')

