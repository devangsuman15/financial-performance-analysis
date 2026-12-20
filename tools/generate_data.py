"""Reproduce the synthetic ledger and planning cases. Uses only Python 3 standard library."""
from pathlib import Path
import csv,random,datetime
BASE=Path(__file__).resolve().parents[1]
DEPTS=['Transformers','Switchgear','Panels','Services']
ACCTS=['Net sales','Materials','Payroll','Freight','Energy','Overheads']
MONTHS='Apr May Jun Jul Aug Sep Oct Nov Dec Jan Feb Mar'.split()
CASES={'Base':[9,8,7,6,6,5],'Downside':[2,6,7,8,9,6],'Upside':[14,11,8,9,7,6]}
def dataset():
    rng=random.Random(260331)
    scales=[.82,.88,.97,.91,.96,1.07,1.03,.89,1.08,.99,1.06,1.34]
    ratios=[[.565,.123,.042,.045,.067],[.52,.154,.039,.037,.078],[.545,.158,.047,.041,.066],[.21,.405,.088,.012,.103]]
    for y in range(3):
        for m,season in enumerate(scales):
            dt=datetime.date(2023+y+(m>=9),(m+3)%12+1,1)
            for d,dept in enumerate(DEPTS):
                run=[16100000,11800000,7800000,5300000][d]*[1,1.11,1.245][y]
                sale=run*season
                performance=[[.014,-.018,.012,.034],[.029,.017,-.015,.041],[-.039,.057,-.073,.076]][y][d]+rng.uniform(-.034,.034)
                if y==2 and d==0 and m in (4,5,6):performance-=.051
                if y==2 and d==2 and m in (7,8,9):performance-=.045
                for k,account in enumerate(ACCTS):
                    if k==0:
                        b=sale
                        delta=performance
                    else:
                        variable=[1,.12,.90,.65,.20][k-1]
                        b=run*ratios[d][k-1]*(1+variable*(season-1))
                        delta=variable*performance+rng.uniform(-.022,.022)+[.002,.008,.004,.003,-.007][k-1]
                        if y==2:
                            if d==0 and k==1:delta+=.060+(.045 if m in (4,5,6) else 0)
                            if d==2 and k==3:delta+=.23+(.16 if m in (7,8,9) else 0)
                            if d==2 and k==2:delta+=.047
                            if d<2 and k==4:delta+=.105
                            if d==1 and k==1:delta-=.028
                            if d==3 and k==2:delta-=.02
                    yield [dt.isoformat(),'FY'+str(2024+y),m+1,MONTHS[m],dept,account,'Revenue' if k==0 else 'Expense',round(b),round(b*(1+delta))]
def write(name,head,body):
    with (BASE/'data'/name).open('w',encoding='utf-8',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(head)
        out.writerows(body)
if __name__=='__main__':
    write('ledger.csv',['Date','FY','Period','Month','Department','Account','Type','Budget','Actual'],dataset())
    write('drivers.csv',['Case','Account','Growth'],([case,a,values[i]/100] for case,values in CASES.items() for i,a in enumerate(ACCTS)))

