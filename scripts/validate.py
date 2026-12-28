"""Check the built tables. Usage: python -I scripts/validate.py <project folder>"""
import sys,csv,pathlib,zipfile,io,re
root=pathlib.Path(sys.argv[1]);D=root/'data';bad=0
def L(n):return list(csv.DictReader(open(D/n,encoding='utf-8-sig',newline='')))
def ck(name,ok,info=''):
    global bad;bad+=not ok;print('PASS' if ok else 'FAIL',name,info)
T={p.name:L(p.name) for p in D.glob('*.csv')}
C={r['area_code'] for r in T['dim_country.csv']};I={r['item_code'] for r in T['dim_item.csv']};S={r['source_id'] for r in T['dim_source.csv']}
for n in ('fact_production.csv','fact_trade_africa.csv','fact_food_supply_africa.csv','fact_prices_africa.csv'):
    t=T[n];k=[(r['area_code'],r['item_code'],r['year'],r['element_code'],r['unit']) for r in t]
    ck(n+' unique keys',len(k)==len(set(k)),f'{len(k)-len(set(k))} dup')
    ck(n+' keys resolve',all(r['area_code'] in C and r['item_code'] in I and r['source_id'] in S for r in t))
    ck(n+' no negatives',all(float(r['value'])>=0 for r in t) or 'food' in n)
ck('sources resolve',all(r['source_id'] in S for n in ('fact_ghana_official.csv','fact_asf_events.csv') for r in T[n]))
O={(r['measure'],r['unit'],int(r['year']),r['source_id']):float(r['value']) for r in T['fact_ghana_official.csv']}
ck('MoFA import tonnes sum to printed total 28,737.73',abs(sum(O['Pork imports','t',y,'S05'] for y in range(2014,2019))-28737.73)<.02)
ck('MoFA import GHS sum to printed total',abs(sum(O['Pork import value','GHS',y,'S05'] for y in range(2014,2019))-84224803.39)<.02)
ck('MoFA import USD sum to printed total',abs(sum(O['Pork import value','USD',y,'S05'] for y in range(2014,2019))-21534374.70)<.02)
e=[(y,round(O['Pig population','head',y,s]*.8*.042-O['Pork production','t',y,s])) for y in range(1999,2019) for s in ('S05','S06') if ('Pig population','head',y,s) in O]
# 2000 and 2001: the ministry's printed pork figures break its own formula (index tables confirm the transcription)
KNOWN={2000,2001}
ck('MoFA pork = herd x 0.8 x 42kg (within 1%, except 2000-01 as printed)',{y for y,_ in e}==set(range(1999,2019)) and all(abs(x)<=.01*O['Pork production','t',y,'S06' if y<2009 else 'S05'] for y,x in e if y not in KNOWN),str([a for a in e if abs(a[1])>1]))
G={int(r['year']):r for r in T['ghana_annual.csv']}
ck('ghana_annual covers 1961-2024',sorted(G)==list(range(1961,2025)))
x=[y for y,r in G.items() if abs(float(r['pigs_slaughtered_head'])*float(r['carcass_kg_per_animal'])/1000/float(r['pork_production_t'])-1)>.03]
ck('slaughter x carcass = pork (3%)',not x,str(x))
P=T['fact_production.csv'];iso={r['area_code'] for r in T['dim_country.csv'] if r['is_aggregate']=='No'}
for item,el in (('1034','5111'),('1035','5510')):
    h=[r for r in P if r['year']=='2024' and r['item_code']==item and r['element_code']==el]
    a=sum(float(r['value']) for r in h if r['area_code'] in iso);w=[float(r['value']) for r in h if r['area_code']=='5000'][0]
    ck(f'2024 countries sum to World {item}',abs(a/w-1)<.005,f'{a:.0f} vs {w:.0f}')
africa={r['area_code'] for r in T['dim_country.csv'] if r['is_africa']=='Yes'}
h=[r for r in P if r['year']=='2024' and r['item_code']=='1034' and r['element_code']=='5111']
a=sum(float(r['value']) for r in h if r['area_code'] in africa);w=[float(r['value']) for r in h if r['area_code']=='5100'][0]
ck('2024 African countries sum to Africa',abs(a/w-1)<.005,f'{a:.0f} vs {w:.0f}, {len(africa)} areas')
for area,label in ((africa,'Africa'),(iso,'world')):
    q=sorted((float(r['value']),r['area_code']) for r in h if r['area_code'] in area)[::-1];print('rank',label,[c for _,c in q].index('81')+1,'of',len(q))
for y in (1961,1999,2005,2006,2018,2020,2021,2023,2024):print(y,{k:v for k,v in G[y].items() if k!='year'})
print('failures',bad);sys.exit(bool(bad))
