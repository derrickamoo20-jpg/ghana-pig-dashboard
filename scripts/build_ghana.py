"""Build Ghana-only tables: ministry/census figures, swine fever events, sources and the yearly summary.
Run after build_faostat.py. Usage: python -I scripts/build_ghana.py <project folder>"""
import sys,csv,pathlib
out=pathlib.Path(sys.argv[1])/'data'
def write(name,head,data):
    with open(out/name,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(head);w.writerows(data)
    print(name,len(data))
def read(name):return csv.DictReader(open(out/name,encoding='utf-8-sig',newline=''))
F='https://bulks-faostat.fao.org/production/'
write('dim_source.csv',['source_id','title','publisher','url','accessed'],[(*s,'2026-12-25') for s in [
('S01','FAOSTAT Crops and livestock products (bulk file)','FAO',F+'Production_Crops_Livestock_E_All_Data_(Normalized).zip'),
('S02','FAOSTAT Trade: crops and livestock products, Africa','FAO',F+'Trade_CropsLivestock_E_Africa.zip'),
('S03','FAOSTAT Food balance sheets, Africa','FAO',F+'FoodBalanceSheets_E_Africa.zip'),
('S04','FAOSTAT Producer prices, Africa','FAO',F+'Prices_E_Africa.zip'),
('S05','Agriculture in Ghana: Facts and Figures 2018','Ghana Ministry of Food and Agriculture','https://mofa.gov.gh/site/images/pdf/AGRIC%20IN%20GHANA%20F&F_2018.pdf'),
('S06','Agriculture in Ghana: Facts and Figures 2010','Ghana Ministry of Food and Agriculture','https://new-ndpc-static1.s3.amazonaws.com/CACHES/PUBLICATIONS/2016/04/16/AGRICULTURE-IN-GHANA-Facts+and+Figures-2010.pdf'),
('S07','Ghana Agricultural Census 2017/18, main results','Ghana Statistical Service / FAO microdata','https://microdata.fao.org/index.php/catalog/3005/download/17157'),
('S08','EMPRES Transboundary Animal Diseases Bulletin 12','FAO','https://www.fao.org/4/x4589e/X4589e01.htm'),
('S09','EMPRES Transboundary Animal Diseases Bulletin (2002 outbreak)','FAO','https://www.fao.org/4/Y4429E/y4429e02.htm'),
('S10','Swine fever hits Ashanti Region','MyJoyOnline','https://www.myjoyonline.com/swine-fever-hits-ashanti-region-400-pigs-killed-sources/'),
('S11','African swine fever: new cases in Ghana','The Pig Site','https://www.thepigsite.com/news/2018/07/african-swine-fever-new-cases-in-ghana-1'),
('S12','Cases of African Swine Fever confirmed in the Bono Region','MyJoyOnline','https://www.myjoyonline.com/cases-of-african-swine-fever-confirmed-in-the-bono-region/'),
('S13','Current ASF situation in Africa and FAO support to countries (Oct 2025)','FAO, hosted by WOAH','https://rr-africa.woah.org/app/uploads/2025/10/02.-Wolde.pdf')]])
d=[]
def series(measure,unit,start,vals,basis,src,table):
    for i,v in enumerate(vals):d.append((start+i,measure,unit,v,basis,src,table))
proj='Ministry projection'
series('Pig population','head',1999,[v*1000 for v in (332,324,312,310,303,297,290,477,491,506)],'Ministry series',"S06",'4.2.1')
series('Pig population','head',2009,[v*1000 for v in (521,536,568,602,638,682,730,777,816,845)],proj,'S05','4.11')
calc='Calculated by ministry from herd size (80% slaughtered x 42 kg)'
series('Pork production','t',1999,(11173,10056,9653,10416,10181,9979,9744,16027,16498,17002),calc,'S06','4.2.3')
series('Pork production','t',2009,(17506,18010,19072,20224,21432,22932,24513,26107,27412,28392),calc,'S05','4.16')
series('Recorded pig slaughter','head',2010,(18196,20086,23608,24062,21735,13618,11923,13195,15648),'Veterinary Services count','S05','4.12')
series('Pork imports','t',2014,(4689.24,6972.42,8271.47,5722.35,3082.25),'Ghana Statistical Service trade data','S05','4.15.a')
series('Pork import value','GHS',2014,(10055383.27,18985366.92,22062256.58,20155125.25,12966671.37),'Ghana Statistical Service trade data','S05','4.15.b')
series('Pork import value','USD',2014,(3425499.76,5027050.11,5627229.48,4626732.25,2827863.10),'Ghana Statistical Service trade data','S05','4.15.c')
d.append((2018,'Pig population','head',507259,'Census count; excludes 4,875 juridical holdings that reported pigs but no head count','S07','Livestock, by type'))
write('fact_ghana_official.csv',['year','measure','unit','value','basis','source_id','source_table'],d)
N=''
write('fact_asf_events.csv',['event_id','year','period','region','place','record_type','pigs_dead','pigs_destroyed','pigs_eaten_by_owners','pigs_affected','value_qualifier','reported_by','source_id','notes'],[
('A01',1999,'By end of 1999','National total','Greater Accra and Volta',"Cumulative total",N,6451,N,N,'exact','FAO bulletin','S08','US$185,000 compensation paid. Includes A02; do not add.'),
('A02',1999,'December 1999','Greater Accra','Burma Camp, Accra','Event',2,84,N,86,'exact','FAO bulletin','S08','Detected 14 December, destroyed 17 December.'),
('A03',2000,'1999 to February 2000','National total','Greater Accra and Volta','Cumulative total',1000,6607,N,N,'about (deaths)','FAO bulletin','S09','Later total for the same epidemic as A01; do not add.'),
('A04',2002,'September to December 2002','Northern','Zabzugu-Tatale and nearby','Event',7061,N,1743,N,'estimated','FAO bulletin','S09','About 6,000 more were expected to be destroyed; no final count found.'),
('A05',2016,'2016','Ashanti','Not stated','Event',N,N,N,6000,'more than','Press','S10','Article says pigs were "killed"; disease or culling not separated.'),
('A06',2017,'May to June 2017','Ashanti','Bosomtwe, Atwima Nwabiagya, Ahafo Ano North','Event',N,N,N,400,'more than','Veterinary Services, via press','S10','Disease or culling not separated. May overlap A07.'),
('A07',2017,'July 2017','Ashanti and Upper East','Not stated','Event',N,15000,N,N,'more than','Press','S11','No named official for this total. May overlap A06; do not add.'),
('A08',2018,'July 2018','Central','Cape Coast area','Event',N,N,N,N,'not stated','Regional veterinary director, via press','S11','Official could not confirm numbers.'),
('A09',2021,'September 2021 (report date)','Bono','Jankufa, Jaman North','Event',200,N,N,N,'about','Regional veterinary director, via press','S12','Seven farms affected.'),
('A10',2024,'July 2024','Not stated','Not stated','Event',N,N,N,120,'exact','FAO presentation','S13','Source says "affecting 120 pigs".')])
# yearly summary
g={}
def pull(name,codes):
    for r in read(name):
        k=(r['item_code'],r['element_code'])
        if r['area_code']=='81' and k in codes:
            y=g.setdefault(int(r['year']),{});y[codes[k]]=float(r['value']);y[codes[k]+'_flag']=r['flag']
pull('fact_production.csv',{('1034','5111'):'herd',('1035','5320'):'slaughtered',('1035','5510'):'pork_t',('1035','5417'):'carcass_kg'})
pull('fact_trade_africa.csv',{('2073','5610'):'imports_t',('2073','5622'):'imports_kusd',('2073','5910'):'exports_t'})
pull('fact_food_supply_africa.csv',{('2733','645'):'supply_kg_per_person'})
off={r['year']:r['value'] for r in read('fact_ghana_official.csv') if r['measure']=='Pig population' and r['source_id']!='S07'}
rows=[]
for y in sorted(g):
    r=g[y];p,m,x=r.get('pork_t'),r.get('imports_t'),r.get('exports_t',0)
    share=round(100*m/(p+m-x),1) if p and m is not None else N
    prev=g.get(y-1,{}).get('herd');gr=round(100*(r['herd']/prev-1),1) if prev and r.get('herd') else N
    rows.append([y,r.get('herd',N),r.get('herd_flag',N),gr,off.get(str(y),N),r.get('slaughtered',N),r.get('slaughtered_flag',N),p or N,r.get('pork_t_flag',N),r.get('carcass_kg',N),N if m is None else m,r.get('imports_t_flag',N),r.get('imports_kusd',N),r.get('exports_t',N),share,r.get('supply_kg_per_person',N)])
write('ghana_annual.csv',['year','pig_herd_head','herd_flag','herd_growth_pct','ministry_herd_head','pigs_slaughtered_head','slaughtered_flag','pork_production_t','pork_flag','carcass_kg_per_animal','pork_imports_t_meat_equiv','imports_flag','pork_imports_thousand_usd','pork_exports_t_meat_equiv','import_share_of_supply_pct','pork_supply_kg_per_person'],rows)
