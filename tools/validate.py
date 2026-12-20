"""Validate the shipped, unedited simulation. Python 3.10+ standard library only.
This reads Excel caches, not a calculation engine. It does not execute M, DAX or COM.
"""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from datetime import date
from decimal import Decimal as D
from base64 import b64decode
from math import isclose
import csv,json,re,itertools,sys
root=Path(__file__).resolve().parents[1]
data=root/'data'
pbi=root/'powerbi'
validation=root/'validation'
validation.mkdir(exist_ok=True)
def csvrows(name):
 with (data/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def get(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def save(name,rows):
 with (validation/name).open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerows(rows)
tests=[]
def check(label,condition):
 if not condition:raise AssertionError(label)
 tests.append(label)
def close(a,b):return isclose(float(a),float(b),abs_tol=1e-5,rel_tol=1e-10)
L=csvrows('ledger.csv');rates=csvrows('drivers.csv')
M='Apr May Jun Jul Aug Sep Oct Nov Dec Jan Feb Mar'.split()
Y=['FY2024','FY2025','FY2026']
T=['Transformers','Switchgear','Panels','Services']
A=['Net sales','Materials','Payroll','Freight','Energy','Overheads']
S=['Base','Downside','Upside']
check('864 unique fiscal month, department and account tuples',len(L)==864 and {(r['FY'],r['Month'],r['Department'],r['Account']) for r in L}==set(itertools.product(Y,M,T,A)))
for r in L:
 d=date.fromisoformat(r['Date'])
 if not (d.day==1 and d.year+(d.month>=4)==int(r['FY'][2:]) and int(r['Period'])==(d.month-4)%12+1==M.index(r['Month'])+1):raise ValueError('Bad fiscal date')
 if r['Type']!=('Revenue' if r['Account']=='Net sales' else 'Expense') or min(int(r['Actual']),int(r['Budget']))<0:raise ValueError('Invalid classification or amount')
check('Calendar and amount checks across all historical records',True)
g={(r['Case'],r['Account']):D(r['Growth']) for r in rates}
check('All 18 scenario and account rates are present',len(rates)==18 and set(g)==set(itertools.product(S,A)) and min(g.values())>=-1)
def select(**kw):return [r for r in L if all(r[k]==v for k,v in kw.items())]
def sums(rows,field,case=None):
 return [sum(D(r[field])*(1+g[case,a] if case else 1) for r in rows if r['Account']==a) for a in A]
def profit(x):return x[0]-sum(x[1:])
def result(rows):
 b=sums(rows,'Budget');a=sums(rows,'Actual')
 return [b[0],a[0],sum(b[1:]),sum(a[1:]),profit(b),profit(a),profit(a)-profit(b)]
headers=['SalesBudget','Revenue','ExpenseBudget','Expenses','EBITDABudget','EBITDA','Gap']
annual=[['FY']+headers];monthly=[['FY','Month']+headers];team=[['FY','Department']+headers];forecast=[['Scenario','Month','Revenue','Expenses','EBITDA','Margin']]
for y in Y:
 annual.append([y]+result(select(FY=y)))
 for m in M:monthly.append([y,m]+result(select(FY=y,Month=m)))
 for t in T:team.append([y,t]+result(select(FY=y,Department=t)))
for c in S:
 for m in M+['Total']:
  a=sums(select(FY='FY2026',**({'Month':m} if m!='Total' else {})),'Actual',c)
  forecast.append([c,m,a[0],sum(a[1:]),profit(a),round(profit(a)/a[0],8)])
check('Baseline FY2026 EBITDA and gap',annual[-1][-2:]==[86668104,-12733696])
check('Three independent forecast totals', [r[4] for r in forecast if r[1]=='Total']==list(map(D,['103222205.14','65187804.54','121514134.36'])))
save('annual.csv',annual);save('monthly.csv',monthly);save('departments.csv',team);save('forecast.csv',forecast)
with ZipFile(root/'excel/Financial_Performance.xlsx') as z:
 check('Workbook ZIP integrity and XML parsing',z.testzip()==None and all(ET.fromstring(z.read(k)) is not None for k in z.namelist() if k.endswith(('.xml','.rels'))))
 names=[n.get('name') for n in ET.fromstring(z.read('xl/workbook.xml')).findall('.//{*}sheet')]
 ws={n:ET.fromstring(z.read('xl/worksheets/sheet'+str(i+1)+'.xml')) for i,n in enumerate(names)}
 cells={n:{c.get('r'):c.findtext('{*}v') for c in w.findall('.//{*}c')} for n,w in ws.items()}
 check('Nine worksheets and no Excel error caches',len(names)==9 and not any(w.findall('.//{*}c[@t="e"]') for w in ws.values()))
 check('All formula cells have cached results',all(c.find('{*}v') is not None for w in ws.values() for c in w.findall('.//{*}c') if c.find('{*}f') is not None))
 check('Ledger in Excel agrees with all nine source fields and signed impacts',all(all(cells['Ledger'][c+str(i)]==str(v) for c,v in zip('BCDEFGHIJK',[r['Date']+'T00:00:00.000Z',r['FY'],r['Period'],r['Month'],r['Department'],r['Account'],r['Type'],r['Budget'],r['Actual'],(int(r['Actual'])-int(r['Budget']))*(1 if r['Type']=='Revenue' else -1)])) for i,r in enumerate(L,8)))
 check('All 18 workbook driver cells match the CSV',all(close(cells['Assumptions'][k+str(i)],g[s,a]) for i,s in enumerate(S,9) for k,a in zip('CDEFGH',A)))
 for label,tab,rows,start in [('36 monthly results','Monthly',monthly[1:],8),('Three annual results','Performance',annual[1:],8),('Four FY2026 departments','Performance',team[-4:],16)]:
  check(label+' match across seven measures',all(close(cells[tab][k+str(i)],v) for i,r in enumerate(rows,start) for k,v in zip('DEFGHIJ',r[-7:])))
 check('Monthly and full-year Base forecasts agree with Excel',all(close(cells['Forecast'][c+str(i)],v) for i,r in enumerate(forecast[1:14],11) for c,v in zip('CIJK',r[2:])))
 check('Dashboard EBITDA, variance, annual margin and outlook',all(close(cells['Dashboard'][c],v) for c,v in [('J12',86668104),('K12',-12733696),('J13',86668104/605934718),('J16',103222205.14)]))
 check('Twelve workbook controls return OK',all(cells['Checks']['F'+str(i)]=='OK' for i in range(8,20)))
 check('Three selection lists and two native charts',len(ws['Dashboard'].findall('.//{*}dataValidation'))==3 and len([k for k in z.namelist() if re.search(r'/charts/chart\d+.xml$',k)])==2)
 check('Two PivotTables and 864 cached source rows',len([k for k in z.namelist() if re.search(r'/pivotTables/pivotTable\d*.xml$',k)])==2 and len(ET.fromstring(z.read('pivotCache/pivotCacheRecords1.xml')))==864)
 for first,dim,keys in [(11,'Department',sorted(T)),(22,'Account',sorted(A))]:
  check('PivotTable displayed values for '+dim,all(close(cells['Pivots'][c+str(i)],result(select(FY=y,**{dim:k}))[-1]) for i,k in enumerate(keys,first) for c,y in zip('CDE',Y)))
print('Checked',sum(len(w.findall('.//{*}f')) for w in ws.values()),'workbook formulas for stored results.')
project=get(pbi/'Finance.pbip');report=pbi/project['artifacts'][0]['report']['path']
model_dir=(report/get(report/'definition.pbir')['datasetReference']['byPath']['path']).resolve()
bim=get(model_dir/'model.bim');model=bim['model'];tables={x['name']:x for x in model['tables']}
cols={n:{c['name'] for c in t['columns']} for n,t in tables.items()}
measures={n:{m['name'] for m in t.get('measures',[])} for n,t in tables.items()}
check('Five tables and 26 measures',len(tables)==5 and sum(map(len,measures.values()))==26)
check('Five relationship endpoints resolve',len(model['relationships'])==5 and all(r[x+'Column'] in cols[r[x+'Table']] for r in model['relationships'] for x in ['from','to']))
for n,f in [('Ledger','ledger.csv'),('Outlook','drivers.csv')]:
 m='\n'.join(tables[n]['partitions'][0]['source']['expression'])
 raw=b64decode(re.search(r'Binary.FromText\\?\("([A-Za-z0-9/=+]+)"',m)[1])
 check(f+' matches the embedded Power Query source',raw.replace(b'\r\n',b'\n')==(data/f).read_bytes().replace(b'\r\n',b'\n'))
check('Five standalone Power Query files match the model',all((pbi/'queries'/(n+'.pq')).read_text(encoding='utf8').strip()=='\n'.join(t['partitions'][0]['source']['expression']).strip() for n,t in tables.items()))
pages=report/'definition/pages';order=get(pages/'pages.json')['pageOrder'];count=0
for pid in order:
 page=get(pages/pid/'page.json');bounds=[]
 for vfile in (pages/pid/'visuals').glob('*/visual.json'):
  v=get(vfile);count+=1;p=v['position'];x,y=p['x'],p['y'];right,bottom=x+p['width'],y+p['height']
  if not (0<=x<right<=page['width'] and 0<=y<bottom<=page['height']):raise ValueError('Bounds')
  for l,t,r,b in bounds:
   if min(r,right)>max(l,x) and min(b,bottom)>max(t,y):raise ValueError('Overlap')
  bounds.append((x,y,right,bottom))
  for state in v['visual'].get('query',{}).get('queryState',{}).values():
   for proj in state['projections']:
    kind,val=next(iter(proj['field'].items()));n=val['Expression']['SourceRef']['Entity']
    if val['Property'] not in (cols if kind=='Column' else measures)[n]:raise ValueError(proj)
check('Three PBIR pages, 30 non-overlapping objects and valid visual field references',count==30 and len(order)==3)
with ZipFile(pbi/'Financial_Performance.pbit') as z:
 check('Template integrity and matching semantic model',z.testzip() is None and json.loads(z.read('DataModelSchema').decode('utf-16le'))==bim)
 layout=json.loads(z.read('Report/Layout').decode('utf-16le'));views=[v for page in layout['sections'] for v in page['visualContainers']]
 check('Template layout JSON and 30 objects',len(views)==30 and all(json.loads(v[k]) is not None for v in views for k in ('config','query','dataTransforms') if k in v))
text='\n'.join('PASS   '+line for line in tests)
summary=f'{len(tests)} verification groups passed.\n'+text+'\n\nScope: original CSVs, saved Excel values and structure, Power BI source references and template packaging.\nNot executed: Excel desktop refresh, Windows automation, Power Query, DAX and rendering in Power BI Desktop.\n'
(validation/'results.txt').write_text(summary,encoding='utf-8')
print(summary)

