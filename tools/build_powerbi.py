"""Rebuild the PBIP source and companion PBIT from the two simulated CSVs.
Run from the project root with Python 3.10 or later. Standard library only.
This is a file generator, not the Power BI engine. Rebuilding replaces the
supplied report definitions. Keep any Desktop edits in a separate copy.
"""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from base64 import b64encode
import json,uuid,copy
root=Path(__file__).resolve().parents[1]
out=root/'powerbi'
rep=out/'Finance.Report'
modelpath=out/'Finance.SemanticModel'
def obj(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def put(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text((value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,indent=2))+'\n',encoding='utf-8')
def identifier(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'portfolio.finance/'+s))
def csvsource(filename):
 payload=b64encode((root/'data'/filename).read_bytes()).decode()
 return 'Table.PromoteHeaders(Csv.Document(Binary.FromText("'+payload+'", BinaryEncoding.Base64), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true])'
# Small independent queries keep source data portable and remove local path dependencies.
ledger='''let
    Source = '''+csvsource('ledger.csv')+''',
    Typed = Table.TransformColumnTypes(Source, {{"Date", type date}, {"FY", type text}, {"Period", Int64.Type}, {"Month", type text}, {"Department", type text}, {"Account", type text}, {"Type", type text}, {"Budget", Int64.Type}, {"Actual", Int64.Type}}, "en-US"),
    Clean = Table.TransformColumns(Typed, {{"Department", Text.Trim, type text}, {"Account", Text.Trim, type text}}),
    Bad = Table.SelectRows(Clean, each List.Contains(Record.FieldValues(_),null) or [Budget] < 0 or [Actual] < 0 or not List.Contains({"Revenue","Expense"}, [Type])),
    Keys = Table.Distinct(Clean, {"Date","Department","Account"}),
    Checked = if Table.RowCount(Clean) <> 864 or Table.RowCount(Keys) <> 864 or not Table.IsEmpty(Bad) then error "Check source row count, unique keys and amounts" else Clean,
    Signed = Table.AddColumn(Checked, "Impact", each if [Type] = "Revenue" then [Actual] - [Budget] else [Budget] - [Actual], Int64.Type)
in
    Signed'''
periods='''let
    Months = Table.Distinct(Table.SelectColumns(Ledger, {"Date", "FY", "Period", "Month"})),
    Label = Table.AddColumn(Months, "YearMonth", each Date.ToText([Date], "yyyy-MM", "en-US"), type text)
in
    Label'''
dept='''let
    Teams = Table.Distinct(Table.SelectColumns(Ledger, {"Department"}))
in
    Teams'''
accounts='''let
    Items = Table.Distinct(Table.SelectColumns(Ledger, {"Account", "Type"}))
in
    Items'''
outlook='''let
    Source = '''+csvsource('drivers.csv')+''',
    Typed = Table.TransformColumnTypes(Source, {{"Case",type text},{"Account",type text},{"Growth", type number}}, "en-US"),
    Rates = if Table.RowCount(Typed) <> 18 or Table.RowCount(Table.Distinct(Typed, {"Account","Case"})) <> 18 or List.NonNullCount(Typed[Growth]) <> 18 or List.Min(Typed[Growth]) < -1 then error "Check growth rates" else Typed,
    Prior = Table.SelectRows(Ledger, each [FY] = "FY2026"),
    Paired = Table.NestedJoin(Prior, {"Account"}, Rates, {"Account"}, "Drivers", JoinKind.Inner),
    Expanded = Table.ExpandTableColumn(Paired, "Drivers", {"Case","Growth"}, {"Scenario","Growth"}),
    ForecastDate = Table.AddColumn(Expanded,"ForecastDate", each Date.AddYears([Date],1), type date),
    ForecastAmount = Table.AddColumn(ForecastDate, "Amount", each Number.Round([Actual] * (1 + [Growth]),2), Currency.Type),
    Result = Table.SelectColumns(ForecastAmount,{"ForecastDate","Month","Period","Department","Account","Type","Scenario","Growth","Amount"})
in
    if Table.RowCount(Result) = 864 then Result else error "One or more forecast assumptions are missing"'''
fmt='"₹"#,0;("₹"#,0);"–"'
pc='0.0%;(0.0%);0.0%'
mdef={}
def measure(name,expr,f=fmt,t='Ledger'):
 mdef[name]=(t,expr,f)
measure('Revenue','CALCULATE(SUM(Ledger[Actual]), Ledger[Type] = "Revenue")')
measure('Revenue budget','CALCULATE(SUM(Ledger[Budget]), Ledger[Type] = "Revenue")')
measure('Expenses','CALCULATE(SUM(Ledger[Actual]), Ledger[Type] = "Expense")')
measure('Expense budget','CALCULATE(SUM(Ledger[Budget]), Ledger[Type] = "Expense")')
measure('EBITDA','[Revenue] - [Expenses]')
measure('Budget EBITDA','[Revenue budget] - [Expense budget]')
measure('EBITDA gap','[EBITDA] - [Budget EBITDA]')
measure('EBITDA gap %','DIVIDE([EBITDA gap], [Budget EBITDA])',pc)
measure('Margin','DIVIDE([EBITDA], [Revenue])',pc)
measure('Budget margin','DIVIDE([Budget EBITDA], [Revenue budget])',pc)
measure('Margin gap in pts','([Margin] - [Budget margin]) * 100','0.00" pts"')
measure('Sales gap','[Revenue] - [Revenue budget]')
measure('Overrun','[Expenses] - [Expense budget]')
measure('Cost gap %','DIVIDE([Overrun], [Expense budget])',pc)
measure('Impact on EBITDA','SUM(Ledger[Impact])')
measure('Recorded amount','SUM(Ledger[Actual])')
measure('Planned amount','SUM(Ledger[Budget])')
measure('Impact %','DIVIDE([Impact on EBITDA], [Planned amount])',pc)
measure('Bridge residual','[EBITDA gap] - [Impact on EBITDA]')
measure('Rows loaded','COUNTROWS(Ledger)','#,0')
for k,ty in [('sales','Revenue'),('cost','Expense')]:
 measure('FY27 '+k,'VAR Choice = SELECTEDVALUE(Outlook[Scenario], "Base") RETURN CALCULATE(SUM(Outlook[Amount]), Outlook[Scenario] = Choice, Outlook[Type] = "'+ty+'")',fmt,'Outlook')
measure('FY27 EBITDA','[FY27 sales] - [FY27 cost]',fmt,'Outlook')
measure('FY27 margin','DIVIDE([FY27 EBITDA], [FY27 sales])',pc,'Outlook')
measure('FY27 case','SELECTEDVALUE(Outlook[Scenario], "Base")','','Outlook')
measure('FY27 growth','VAR Choice = [FY27 case] RETURN IF(HASONEVALUE(Accounts[Account]), CALCULATE(MAX(Outlook[Growth]), Outlook[Scenario] = Choice))',pc,'Outlook')
def table(n,m,cols):
 columns=[]
 for c in cols.split():
  dtype='dateTime' if c in ('Date','ForecastDate') else 'int64' if c in ('Actual','Budget','Impact','Period') else 'decimal' if c=='Amount' else 'double' if c=='Growth' else 'string'
  key={'name':c,'dataType':dtype,'sourceColumn':c,'summarizeBy':'none'}
  if dtype=='dateTime':key['formatString']='yyyy-mm-dd'
  if c=='Month':key['sortByColumn']='Period'
  if (n=='Ledger' or n=='Outlook' and c in ['Department','Account','Type','Amount','Period','Growth']):key['isHidden']=True
  columns.append(key)
 measures=[dict(name=k,expression=e,**({'formatString':f} if f else {})) for k,(t,e,f) in mdef.items() if n==t]
 t={'name':n,'columns':columns,'partitions':[{'name':n,'mode':'import','source':{'type':'m','expression':m.splitlines()}}]}
 if measures:t['measures']=measures
 put(out/'queries'/(n+'.pq'),m)
 return t
tables=[table('Ledger',ledger,'Date FY Period Month Department Account Type Budget Actual Impact'),table('Periods',periods,'Date FY Period Month YearMonth'),table('Teams',dept,'Department'),table('Accounts',accounts,'Account Type'),table('Outlook',outlook,'ForecastDate Month Period Department Account Type Scenario Growth Amount')]
rels=[]
for fr,to,col in [('Ledger','Periods','Date'),('Ledger','Teams','Department'),('Ledger','Accounts','Account'),('Outlook','Teams','Department'),('Outlook','Accounts','Account')]:
 rels.append(dict(name=identifier(fr+to),fromTable=fr,fromColumn=col,toTable=to,toColumn=col,fromCardinality='many',toCardinality='one',crossFilteringBehavior='oneDirection'))
model={'name':'Finance','compatibilityLevel':1567,'model':{'culture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','sourceQueryCulture':'en-US','dataAccessOptions':{'legacyRedirects':True,'returnErrorValuesAsNull':True},'tables':tables,'relationships':rels,'annotations':[{'name':'PBI_QueryOrder','value':obj([t['name'] for t in tables])},{'name':'__PBI_TimeIntelligenceEnabled','value':'0'}]}}
put(modelpath/'model.bim',model)
put(modelpath/'definition.pbism',{'version':'1.0','settings':{}})
put(out/'Measures.dax','// Measure catalogue. Create each measure on the named table.\n\n'+'\n\n'.join('// '+t+'\n'+k+' = '+e for k,(t,e,f) in mdef.items()))
put(out/'CheckTotals.dax','''// Run in DAX Query View after refresh.
EVALUATE
SUMMARIZECOLUMNS(
    Periods[FY],
    "Rows", [Rows loaded], "Sales", [Revenue], "Spend", [Expenses],
    "Actual EBITDA", [EBITDA], "Budget EBITDA", [Budget EBITDA],
    "Gap", [EBITDA gap], "Bridge check", [Bridge residual])
ORDER BY Periods[FY]

EVALUATE
SUMMARIZECOLUMNS(
    Outlook[Scenario], "Revenue", [FY27 sales], "Cost", [FY27 cost],
    "EBITDA", [FY27 EBITDA], "Margin", [FY27 margin])
ORDER BY Outlook[Scenario]''')
schema='https://developer.microsoft.com/json-schemas/fabric/'
def sch(path,v):return {'$schema':schema+path+'/'+v+'/schema.json'}
def rs(path,v):return sch('item/report/definition/'+path,v)
put(out/'Finance.pbip',{**sch('pbip/pbipProperties','1.0.0'),'version':'1.0','artifacts':[{'report':{'path':'Finance.Report'}}],'settings':{'enableAutoRecovery':True}})
put(rep/'definition.pbir',{**sch('item/report/definitionProperties','2.0.0'),'version':'4.0','datasetReference':{'byPath':{'path':'../Finance.SemanticModel'}}})
defn=rep/'definition'
put(defn/'version.json',{**rs('versionMetadata','1.0.0'),'version':'2.0.0'})
theme={'name':'Finance','dataColors':['#096D72','#CA773B','#385676','#8A4E62','#668F9A','#EAA04A','#334251','#547962'],'background':'#FFFFFF','foreground':'#152F42','tableAccent':'#096D72','good':'#147760','neutral':'#B3762B','bad':'#AA463A'}
put(out/'Finance_Theme.json',theme)
res='CY24SU10'
shared={'name':res,'path':'BaseThemes/'+res+'.json','type':'BaseTheme'}
put(rep/'StaticResources'/'SharedResources'/shared['path'],{**theme,'name':res})
base={'name':res,'reportVersionAtImport':{'visual':'1.8.0','report':'2.0.0','page':'1.3.0'},'type':'SharedResources'}
put(defn/'report.json',{**rs('report','3.0.0'),'themeCollection':{'baseTheme':base},'resourcePackages':[{'name':'SharedResources','type':'SharedResources','items':[shared]}],'settings':{'useStylableVisualContainerHeader':True,'exportDataMode':'AllowSummarized','defaultDrillFilterOtherVisuals':True,'allowChangeFilterTypes':True,'useEnhancedTooltips':True}})
def lit(x):return {'expr':{'Literal':{'Value':x}}}
def txt(x):return lit("'"+x.replace("'","''")+"'")
def paint(c):return {'solid':{'color':txt(c)}}
def props(p):return [{'properties':p}]
def field(name,alias=None):
 if name in mdef:t=mdef[name][0];a=name;kind='Measure'
 else:t,a=name.split('.');kind='Column'
 return {kind:{'Expression':{'SourceRef':({'Entity':t} if alias is None else {'Source':alias[t]})},'Property':a}}
def ref(n):return mdef[n][0]+'.'+n if n in mdef else n
def names(n):return n if n in mdef else n.split('.')[-1]
def role(v,cols):
 if v=='card':return {'Values':cols}
 if v=='slicer':return {'Values':cols}
 if v=='tableEx':return {'Values':cols}
 return {'Category':cols[:1],'Y':cols[1:]}
def chart(v,title,box,*items):return (v,title,box,list(items))
def sliced(title,dim,x,w):return chart('slicer',title,(x,12,w,124),dim)
def kpi(title,val,i):return chart('card',title,(24+312*i,150,296,114),val)
def top(title):
 return [chart('textbox',title,(22,22,675,97)),sliced('Fiscal year','Periods.FY',710,201),sliced('Department','Teams.Department',925,330)]
pages=[
 ('Performance',top('Financial performance')+[
 kpi('Revenue','Revenue',0),kpi('Expenses','Expenses',1),kpi('EBITDA','EBITDA',2),kpi('EBITDA margin','Margin',3),
 chart('lineChart','Monthly EBITDA and budget (₹)',(24,280,762,260),'Periods.YearMonth','EBITDA','Budget EBITDA'),
 chart('clusteredColumnChart','Annual sales and budget (₹)',(801,280,454,260),'Periods.FY','Revenue','Revenue budget'),
 chart('tableEx','Fiscal year comparison (₹)',(24,556,1231,184),'Periods.FY','Revenue','Expenses','Budget EBITDA','EBITDA','EBITDA gap','EBITDA gap %','Margin','Budget margin')]),
 ('Budget variance',top('Budget variance')+[
 kpi('Sales less budget','Sales gap',0),kpi('Cost above budget','Overrun',1),kpi('EBITDA gap','EBITDA gap',2),kpi('EBITDA gap %','EBITDA gap %',3),
 chart('clusteredBarChart','EBITDA gap by department (₹)',(24,280,600,253),'Teams.Department','EBITDA gap'),
 chart('clusteredBarChart','Impact on EBITDA by account (₹)',(639,280,616,253),'Accounts.Account','Impact on EBITDA'),
 chart('tableEx','Cost and sales detail (₹)',(24,549,1231,220),'Accounts.Account','Planned amount','Recorded amount','Impact on EBITDA','Impact %')]),
 ('FY2027 forecast',[chart('textbox','FY2027 forecast',(22,22,675,97)),sliced('Scenario','Outlook.Scenario',710,201),sliced('Department','Teams.Department',925,330),
 kpi('Case (default Base)','FY27 case',0),kpi('Revenue','FY27 sales',1),kpi('EBITDA','FY27 EBITDA',2),kpi('EBITDA margin','FY27 margin',3),
 chart('lineChart','Monthly EBITDA for the active case (₹)',(24,280,720,263),'Outlook.Month','FY27 EBITDA'),
 chart('clusteredColumnChart','EBITDA by case (₹)',(759,280,496,263),'Outlook.Scenario','FY27 EBITDA'),
 chart('tableEx','Forecast by department (₹)',(24,560,1231,204),'Teams.Department','FY27 sales','FY27 cost','FY27 EBITDA','FY27 margin')])]
def ident(s):return identifier(s).replace('-','')[:20]
pageids=[ident(n) for n,_ in pages]
put(defn/'pages/pages.json',{**rs('pagesMetadata','1.0.0'),'pageOrder':pageids,'activePageName':pageids[0]})
sections=[]
for pageindex,(name,visuals) in enumerate(pages):
 pid=pageids[pageindex];folder=defn/'pages'/pid
 page={'name':pid,'displayName':name,'displayOption':'FitToPage','height':790,'width':1280,'objects':{'background':props({'color':paint('#EFF4F5'),'transparency':lit('0D')})}}
 put(folder/'page.json',{**rs('page','2.0.0'),**page})
 containers=[]
 for i,(v,title,box,items) in enumerate(visuals):
  vid=ident(name+str(i));x,y,w,h=box;pos={'x':x,'y':y,'z':i*1000,'height':h,'width':w,'tabOrder':i*1000}
  decoration={'background':props({'show':lit('true'),'color':paint('#FFFFFF'),'transparency':lit('0D')})}
  spec={'visualType':v,'visualContainerObjects':decoration}
  old={'visualType':v,'vcObjects':decoration}
  if v=='textbox':
   subtitle='SIMULATED   /   INR     /   '+('FY2026 ACTUALS AS BASELINE' if pageindex==2 else 'SELECT ONE FY OR VIEW ALL THREE YEARS')
   def paragraph(t,size,c,weight):
    return {'textRuns':[{'value':t,'textStyle':{'fontSize':size,'fontFamily':'Segoe UI','color':c,'fontWeight':weight}}]}
   config={'general':props({'paragraphs':[paragraph(title,'24pt','#143447','bold'),paragraph(subtitle,'10pt','#096D72','normal')]})}
   spec['objects']=config;old['objects']=config
  else:
   decoration['title']=props({'show':lit('true'),'text':txt(title),'fontColor':paint('#143447'),'fontSize':lit('12D')})
   states={};byRole=role(v,items)
   for rl,fields in byRole.items():
    states[rl]={'projections':[{'field':field(n),'queryRef':ref(n),'nativeQueryRef':names(n)} for n in fields]}
   spec['query']={'queryState':states}
   if v=='slicer':
    config={'header':props({'show':lit('false')}),'data':props({'mode':txt('Dropdown')})}
    if items[0]=='Outlook.Scenario':config['selection']=props({'singleSelect':lit('true')})
    spec['objects']=config;old['objects']=config
   if v=='card':
    config={'labels':props({'fontSize':lit('24D'),'color':paint('#096D72')}),'categoryLabels':props({'show':lit('false')})}
    spec['objects']=config;old['objects']=config
   if v in ('lineChart','clusteredColumnChart','tableEx'):
    spec['query']['sortDefinition']={'sort':[{'field':field(items[0]),'direction':'Ascending'}]}
   alias={};sels=[]
   for n in items:
    table_name=ref(n).split('.')[0]
    if table_name not in alias:alias[table_name]='t'+str(len(alias))
    sels.append({**field(n,alias),'Name':ref(n),'NativeReferenceName':names(n)})
   proto={'Version':2,'From':[{'Name':a,'Entity':t,'Type':0} for t,a in alias.items()],'Select':sels}
   if 'sortDefinition' in spec['query']:proto['OrderBy']=[{'Direction':1,'Expression':field(items[0],alias)}]
   old.update(projections={k:[{'queryRef':ref(n)} for n in f] for k,f in byRole.items()},prototypeQuery=proto)
  if v not in ('textbox','slicer'):
   spec['drillFilterOtherVisuals']=True;old['drillFilterOtherVisuals']=True
  put(folder/'visuals'/vid/'visual.json',{**rs('visualContainer','2.1.0'),'name':vid,'position':pos,'visual':spec})
  cfg={'name':vid,'layouts':[{'id':0,'position':pos}],'singleVisual':old}
  container={**pos,'config':obj(cfg),'filters':'[]'}
  if items:
   binding={'DataReduction':{'DataVolume':3,'Primary':{'Window':{'Count':1000}}},'Primary':{'Groupings':[{'Projections':list(range(len(items)))}]},'Version':1}
   container['query']=obj({'Commands':[{'SemanticQueryDataShapeCommand':{'Query':proto,'Binding':binding,'ExecutionMetricsKind':1}}]})
   selects=[];metadata=[]
   for j,n in enumerate(items):
    rl=next(r for r,l in byRole.items() if n in l);m=n in mdef;numeric=m and n!='FY27 case'
    selects.append({'displayName':names(n),'queryName':ref(n),'roles':{rl:True},'type':{'category':None,'underlyingType':259 if numeric else 1},'expr':field(n)})
    metadata.append({'Restatement':names(n),'Name':ref(n),'Type':1 if numeric else 2048,**({'Format':mdef[n][2]} if numeric else {})})
   container['dataTransforms']=obj({'projectionOrdering':{rl:[items.index(n) for n in ns] for rl,ns in byRole.items()},'queryMetadata':{'Select':metadata},'visualElements':[{'DataRoles':[{'Name':next(r for r,l in byRole.items() if n in l),'Projection':j,'isActive':True} for j,n in enumerate(items)]}],'selects':selects,**({'objects':old['objects']} if 'objects' in old else {})})
  containers.append(container)
 sections.append({'id':pageindex,'name':'ReportSection'+pid,'displayName':name,'filters':'[]','ordinal':pageindex,'visualContainers':containers,'config':obj({'objects':page['objects']}),'displayOption':1,'width':1280,'height':790})
legacy={'id':0,'resourcePackages':[{'resourcePackage':{'name':'SharedResources','type':2,'items':[dict(shared,type=202)],'disabled':False}}],'sections':sections,'config':obj({'version':'5.55','themeCollection':{'baseTheme':{'name':res,'version':'5.55','type':2}},'activeSectionIndex':0,'defaultDrillFilterOtherVisuals':True,'settings':{'useStylableVisualContainerHeader':True,'exportDataMode':1,'useEnhancedTooltips':True}}),'layoutOptimization':0,'filters':'[]'}
parts={'Version':'1.28','DataModelSchema':model,'Report/Layout':legacy,'Settings':{'Version':4,'ReportSettings':{},'QueriesSettings':{'TypeDetectionEnabled':True,'RelationshipImportEnabled':False}},'Metadata':{'Version':5,'AutoCreatedRelationships':[],'CreatedFrom':'Desktop','CreatedFromRelease':'2024.10'},'DiagramLayout':{'version':'1.1.0','diagrams':[],'selectedDiagram':''}}
with ZipFile(out/'Financial_Performance.pbit','w',compression=ZIP_DEFLATED) as z:
 for k,data in parts.items():z.writestr(k,(data if isinstance(data,str) else obj(data)).encode('utf-16le'))
 z.writestr('Report/StaticResources/SharedResources/'+shared['path'],obj({**theme,'name':res}).encode('utf-8'))
 content=''.join('<Override PartName="/'+k+'" ContentType="application/octet-stream" />' for k in parts)
 z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="utf-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="json" ContentType="application/json" />'+content+'</Types>')
print('Wrote',len(tables),'tables,',len(mdef),'measures and',sum(len(v) for _,v in pages),'visuals.')

