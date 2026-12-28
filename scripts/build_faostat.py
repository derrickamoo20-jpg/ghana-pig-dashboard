"""Build pig-sector tables from the FAOSTAT archives in raw/. Usage: python -I scripts/build_faostat.py <project folder>"""
import sys,zipfile,csv,io,re,pathlib
root=pathlib.Path(sys.argv[1]);raw=root/'raw';out=root/'data'
PROD={'1034','1035','1036','1037'}
TRADE={'1034','1035','1036','1037','1038','1039','1041','1042','1043','1045','1221','842','2073'}
FLAG={'A':'Official figure','E':'Estimated value','I':'Imputed value','X':'Figure from international organizations','M':'Missing value','B':'Time series break','P':'Provisional value','T':'Unofficial figure'}
countries={};items={};flags_seen=set()
africa={'62','206'}  # Ethiopia PDR and Sudan (former); the rest come from the Africa-only files
def rows(rel):
    z=zipfile.ZipFile(raw/rel)
    name=max((i for i in z.infolist() if 'NOFLAG' not in i.filename),key=lambda i:i.file_size).filename
    return csv.reader(io.TextIOWrapper(z.open(name),encoding='utf-8-sig',newline=''))
def note(code,m49,area,item_code,item):
    c=int(code)
    # 351 "China" is the sum of mainland, Hong Kong, Macao and Taiwan, which are also listed
    countries[code]=(code,m49.strip("'"),area,'Yes' if c>=5000 or c==351 else 'No')
    items[item_code]=item
def write(name,head,data):
    with open(out/name,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(head);w.writerows(data)
    print(name,len(data))
def flag(f):
    flags_seen.add(f)
    return [f,FLAG[f]]
def production():
    r=rows('faostat_production/production.zip');h={n:i for i,n in enumerate(next(r))};d=[]
    ic=h['Item Code']
    for x in r:
        if x[ic] not in PROD:continue
        note(x[h['Area Code']],x[h['Area Code (M49)']],x[h['Area']],x[ic],x[h['Item']])
        if x[h['Value']]=='':continue
        d.append([x[h['Area Code']],x[ic],int(x[h['Year']]),x[h['Element Code']],x[h['Element']],x[h['Unit']],float(x[h['Value']]),*flag(x[h['Flag']]),'S01'])
    write('fact_production.csv',['area_code','item_code','year','element_code','measure','unit','value','flag','flag_meaning','source_id'],d)
def wide(rel,keep,name,src,months=False):
    r=rows(rel);head=next(r);h={n:i for i,n in enumerate(head)};d=[]
    ys=[(int(c[1:]),i,h[c+'F']) for c,i in h.items() if re.fullmatch(r'Y\d{4}',c)]
    for x in r:
        africa.add(x[h['Area Code']])
        if x[h['Item Code']] not in keep:continue
        if months and x[h['Months']]!='Annual value':continue
        note(x[h['Area Code']],x[h['Area Code (M49)']],x[h['Area']],x[h['Item Code']],x[h['Item']])
        for y,i,fi in ys:
            if x[i]=='':continue
            d.append([x[h['Area Code']],x[h['Item Code']],y,x[h['Element Code']],x[h['Element']],x[h['Unit']],float(x[i]),*flag(x[fi]),src])
    write(name,['area_code','item_code','year','element_code','measure','unit','value','flag','flag_meaning','source_id'],d)
production()
wide('faostat_trade/trade.zip',TRADE,'fact_trade_africa.csv','S02')
wide('faostat_fbs/fbs.zip',{'2733'},'fact_food_supply_africa.csv','S03')
wide('faostat_prices/prices.zip',{'1034','1035'},'fact_prices_africa.csv','S04',True)
write('dim_country.csv',['area_code','m49_code','country','is_aggregate','is_africa'],[c+('Yes' if c[0] in africa and c[3]=='No' else 'No',) for c in sorted(countries.values(),key=lambda c:int(c[0]))])
write('dim_item.csv',['item_code','item'],sorted(items.items(),key=lambda i:int(i[0])))
print('flags',flags_seen)
