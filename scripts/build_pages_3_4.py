"""Write the plain visuals for pages 3 and 4 and the measures they need. Pages 2 and 5 are not touched.
Close Power BI Desktop first. Refuses to replace existing visuals unless --force is given.
Usage: python -I scripts/build_pages_3_4.py <project folder> [--force] [--open=page]"""
import sys,json,pathlib
root=pathlib.Path(sys.argv[1]).resolve();force='--force' in sys.argv
pages=root/'dashboard/GhanaPigs.Report/definition/pages'
for p in('plate','neighbours'):
    if list((pages/p).glob('visuals/*/visual.json')) and not force:sys.exit(f'{p} already has visuals; not overwriting')
# ---- measures
f=root/'dashboard/GhanaPigs.SemanticModel/definition/tables/Key Measures.tmdl'
raw=f.read_bytes().decode('utf-8');nl='\r\n' if '\r\n' in raw else '\n';s=raw.replace('\r\n','\n')
DYN="formatStringDefinition = SWITCH(SELECTEDVALUE('Compare By'[Order], 1), 4, \"0.00\", \"#,0\")"
# Country Value: swap its fixed format for one that follows Compare By (must come after the plain properties)
a=s.index("\tmeasure 'Country Value' =");b=s.index("\n\n",a);block=s[a:b]
if not s[b:].lstrip().startswith('formatStringDefinition'):s=s[:a]+block.replace("\t\tformatString: #,0.##\n","")+f"\n\n\t\t{DYN}"+s[b:]
prod=lambda c:"VAR y = [Report Year] RETURN CALCULATE(SUM('Trade Africa'[value]), 'Year'[Year] = y, 'Country'[area_code] = 81, 'Trade Africa'[element_code] = 5610, 'Item'[item_code] IN {"+c+"})"
ADD=[
('Import Share Reliable','Trade','formatString: 0.0%',"IF([Report Year] <> 2024, [Import Share])"),
('Import Share Doubtful','Trade','formatString: 0.0%',"IF([Report Year] = 2024, [Import Share])"),
('Imported Sausages t','Trade','formatString: #,0',prod('1041')),
('Imported Offal t','Trade','formatString: #,0',prod('1036')),
('Imported Fresh Pork t','Trade','formatString: #,0',prod('1035, 1038')),
('Imported Bacon and Ham t','Trade','formatString: #,0',prod('1039')),
('Imported Other t','Trade','formatString: #,0',prod('1037, 1042')),
('Country Value 2010','Neighbours',DYN,"CALCULATE([Country Value], 'Year'[Year] = 2010)"),
('Leading Countries and Ghana','Neighbours',DYN,"IF([Africa Rank] <= 14 || SELECTEDVALUE('Country'[area_code]) = 81, [Country Value])"),
('Ghana Value','Neighbours',DYN,"CALCULATE([Country Value], REMOVEFILTERS('Country'), 'Country'[area_code] = 81)"),
('Map Value','Neighbours',DYN,"SUMX(VALUES('Country'[country]), [Country Value])"),
('Map Rank','Neighbours','formatString: 0',"MINX(VALUES('Country'[country]), [Africa Rank])"),
('Countries Ranked','Neighbours','formatString: 0',"COUNTROWS(FILTER(CALCULATETABLE(VALUES('Country'[country]), REMOVEFILTERS('Country'), 'Country'[is_africa] = \"Yes\"), NOT ISBLANK([Country Value])))"),
('Ghana Rank Text','Neighbours','',"[Ghana Africa Rank] & \" of \" & [Countries Ranked]")]
for n,fo,fm,dx in ADD:
    if f"measure '{n}'" in s:continue
    i=s.index('\tcolumn Blank');s=s[:i]+f"\tmeasure '{n}' = {dx}\n"+(f"\t\t{fm}\n" if fm.startswith('formatString:') else '')+f"\t\tdisplayFolder: {fo}\n\n"+(f"\t\t{fm}\n\n" if fm==DYN else '')+s[i:]
f.write_bytes(s.replace('\n',nl).encode('utf-8'))
# map-only country name: online maps place plain "Congo" in the Democratic Republic of the Congo
g=f.parent/'Country.tmdl';raw=g.read_bytes().decode('utf-8');nl='\r\n' if '\r\n' in raw else '\n';c=raw.replace('\r\n','\n')
if "column 'Map Name'" not in c:
    i=c.index('\tpartition Country')
    c=c[:i]+"\tcolumn 'Map Name' = SWITCH('Country'[area_code], 46, \"Republic of the Congo\", 206, \"Sudan\", 62, \"Ethiopia\", 'Country'[country])\n\t\tdataType: string\n\t\tisHidden\n\t\tdataCategory: Country\n\t\tsummarizeBy: none\n\n"+c[i:]
    g.write_bytes(c.replace('\n',nl).encode('utf-8'))
# ---- helpers
SCH='https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.0.0/schema.json'
lit=lambda v:{"expr":{"Literal":{"Value":v}}}
txt=lambda t:lit("'"+t.replace("'","''")+"'")
T,F=lit('true'),lit('false');num=lambda n:lit(f'{n}D')
col=lambda h:{"solid":{"color":txt(h)}}
PINK,GREEN,AMBER,FADED,GREY,INK='#C8644F','#3F6B4F','#D9962F','#F0D9B0','#B8AFA5','#3B332D'
mexp=lambda n:{"Measure":{"Expression":{"SourceRef":{"Entity":"Key Measures"}},"Property":n}}
cexp=lambda t,c:{"Column":{"Expression":{"SourceRef":{"Entity":t}},"Property":c}}
def meas(n,d=None):return {"field":mexp(n),"queryRef":f"Key Measures.{n}","nativeQueryRef":n,**({"displayName":d} if d else {})}
def colm(t,c,d=None):return {"field":cexp(t,c),"queryRef":f"{t}.{c}","nativeQueryRef":c,**({"displayName":d} if d else {})}
def isin(name,t,c,vals):
    return {"name":name,"field":cexp(t,c),"type":"Categorical","filter":{"Version":2,"From":[{"Name":"t","Entity":t,"Type":0}],"Where":[{"Condition":{"In":{"Expressions":[{"Column":{"Expression":{"SourceRef":{"Source":"t"}},"Property":c}}],"Values":[[{"Literal":{"Value":v}}] for v in vals]}}}]}}
count={}
def put(page,name,kind,box,roles=None,objects=None,title=None,alt=None,sort=None,filters=None):
    z=count[page]=count.get(page,0)+1;x,y,w,h=box;v={"visualType":kind}
    if roles:
        v["query"]={"queryState":{r:{"projections":ps} for r,ps in roles.items()}}
        if sort:v["query"]["sortDefinition"]={"sort":[{"field":mexp(sort),"direction":"Descending"}],"isDefaultSort":False}
    if objects:v["objects"]=objects
    vc={"title":[{"properties":{"show":T,"text":txt(title),"fontSize":num(11),"fontColor":col(INK)}} if title else {"properties":{"show":F}}]}
    if alt:vc["general"]=[{"properties":{"altText":txt(alt)}}]
    v["visualContainerObjects"]=vc;v["drillFilterOtherVisuals"]=True
    o={"$schema":SCH,"name":name,"position":{"x":x,"y":y,"z":z*1000,"width":w,"height":h,"tabOrder":z*1000},"visual":v}
    if filters:o["filterConfig"]={"filters":filters}
    d=pages/page/'visuals'/name;d.mkdir(parents=True,exist_ok=True)
    (d/'visual.json').write_text(json.dumps(o,indent=2,ensure_ascii=False),encoding='utf-8')
def text(page,name,box,runs):
    put(page,name,'textbox',box,objects={"general":[{"properties":{"paragraphs":[{"textRuns":[{"value":t,"textStyle":{"fontSize":f"{z}pt","color":c,**({"fontWeight":"bold"} if b else {})}}]} for t,z,b,c in runs]}}]})
def card(page,name,box,m,title,size=24,colour=INK):
    put(page,name,'card',box,{"Values":[meas(m)]},{"labels":[{"properties":{"fontSize":num(size),"color":col(colour),"labelDisplayUnits":num(1)}}],"categoryLabels":[{"properties":{"show":F}}]},title,title)
fills=lambda d:[{"properties":{"fill":col(c)},"selector":{"metadata":f"Key Measures.{m}"}} for m,c in d.items()]
noT={"showAxisTitle":F};top=[{"properties":{"show":T,"position":txt('Top')}}]
# ---- page 3
P='plate'
text(P,'title',(24,4,700,84),[("Most of Ghana's pork is home-grown, but imports fill a gap",20,True,INK),("Imports were about 14% of supply in 2023. The 2024 import figure is doubtful, so it is faded.",11,False,INK)])
card(P,'showingYear',(740,12,130,72),'Report Year','Cards show year',18)
put(P,'yearSlicer','slicer',(886,12,370,72),{"Values":[colm('Year','Year')]},{"data":[{"properties":{"mode":txt('Between')}}],"header":[{"properties":{"show":F}}]},'Choose years','Year range slider')
for i,(m,t,c) in enumerate((('Pork Output t','Pork produced in Ghana (tonnes)',GREEN),('Pork Imports t','Pork imported (tonnes)',AMBER),('Import Share','Imports as a share of supply',AMBER),('Pork Supply per Person kg','Pork supply per person (kg)',PINK))):
    card(P,f'card{i}',(24+i*312,92,296,84),m,t,22,c)
put(P,'supply','columnChart',(24,188,820,316),{"Category":[colm('Year','Year')],"Y":[meas('Pork Output t','Produced in Ghana'),meas('Pork Imports Reliable t','Imported'),meas('Pork Imports Doubtful t','Imported (doubtful)')]},
 {"categoryAxis":[{"properties":{"axisType":txt('Scalar'),**noT}}],"valueAxis":[{"properties":dict(noT)}],"legend":top,"dataPoint":fills({'Pork Output t':GREEN,'Pork Imports Reliable t':AMBER,'Pork Imports Doubtful t':FADED})},"Where Ghana's pork comes from (tonnes)",'Stacked columns of pork produced and imported each year, 1961-2024')
put(P,'share','lineChart',(24,512,820,192),{"Category":[colm('Year','Year')],"Y":[meas('Import Share Reliable','Import share'),meas('Import Share Doubtful','2024 (doubtful)')]},
 {"categoryAxis":[{"properties":{"axisType":txt('Scalar'),**noT}}],"valueAxis":[{"properties":{"start":num(0),**noT}}],"legend":top,"dataPoint":fills({'Import Share Reliable':AMBER,'Import Share Doubtful':FADED}),"lineStyles":[{"properties":{"strokeWidth":num(0),"showMarker":T,"markerSize":num(8)},"selector":{"metadata":"Key Measures.Import Share Doubtful"}}]},'Imports as a share of pork supply','Line chart of import share by year')
put(P,'products','donutChart',(860,188,396,316),{"Y":[meas('Imported Sausages t','Sausages'),meas('Imported Offal t','Offal'),meas('Imported Fresh Pork t','Fresh or chilled pork'),meas('Imported Bacon and Ham t','Bacon and ham'),meas('Imported Other t','Other')]},
 {"legend":[{"properties":{"show":T,"position":txt('Bottom')}}],"labels":[{"properties":{"show":T,"labelStyle":txt('Data value, percent of total'),"labelDisplayUnits":num(1)}}],"dataPoint":fills({'Imported Sausages t':AMBER,'Imported Offal t':PINK,'Imported Fresh Pork t':GREEN,'Imported Bacon and Ham t':'#7A5C48','Imported Other t':GREY})},'What gets imported (tonnes, product weight)','Donut chart of pork imports by product for the selected year')
text(P,'notes',(860,512,396,192),[("How to read this page",12,True,INK),("Pork output is mostly calculated from herd size, not measured.",10,False,INK),("The sausage category may include sausages made from other meats. It drives the 2024 jump.",10,False,INK),("The donut uses product weight and includes offal, so its total is higher than the import figure above.",10,False,INK)])
# ---- page 4
P='neighbours'
text(P,'title',(24,4,790,84),[("More pigs than most of Africa, but less meat from each",20,True,INK),("Pick a measure and a year. Many figures are estimates, and Ghana's 2024 supply per person is doubtful.",11,False,INK)])
card(P,'showingYear',(826,12,120,72),'Report Year','Showing year',18)
put(P,'yearSlicer','slicer',(960,12,296,72),{"Values":[colm('Year','Year')]},{"data":[{"properties":{"mode":txt('Dropdown')}}],"general":[{"properties":{"filter":{"filter":isin('x','Year','Year',["2023L"])["filter"]}}}],"selection":[{"properties":{"singleSelect":T}}],"header":[{"properties":{"show":F}}]},'Choose a year (2010 or later)','Year picker',
 filters=[isin('yearsShown','Year','Year',[f'{y}L' for y in range(2010,2025)])])
put(P,'measureSlicer','slicer',(24,92,680,84),{"Values":[colm('Compare By','Compare By')]},{"data":[{"properties":{"mode":txt('Basic')}}],"general":[{"properties":{"orientation":num(1),"filter":{"filter":isin('x','Compare By','Compare By',["'Herd size'"])["filter"]}}}],"selection":[{"properties":{"singleSelect":T}}],"header":[{"properties":{"show":F}}]},'Compare countries by','Measure picker')
card(P,'ghanaValue',(720,92,260,84),'Ghana Value','Ghana',22,PINK);card(P,'ghanaRank',(996,92,260,84),'Ghana Rank Text',"Ghana's rank in Africa",22,PINK)
colour=[{"properties":{"fill":{"solid":{"color":{"expr":mexp('Country Colour')}}}},"selector":{"data":[{"dataViewWildcard":{"matchingOption":1}}]}}]
put(P,'map','filledMap',(24,188,400,516),{"Category":[colm('Country','Map Name','Country')],"Tooltips":[meas('Map Value','Value'),meas('Map Rank','Rank in Africa')]},
 {"dataPoint":[{"properties":{"fill":{"solid":{"color":{"expr":{"FillRule":{"Input":mexp('Map Value'),"FillRule":{"linearGradient2":{"min":{"color":{"Literal":{"Value":"'#F0D5CB'"}}},"max":{"color":{"Literal":{"Value":"'#8F2F1F'"}}},"nullColoringStrategy":{"strategy":{"Literal":{"Value":"'asZero'"}}}}}}}}}}},"selector":{"data":[{"dataViewWildcard":{"matchingOption":1}}]}}]},'Across Africa: darker means more','Map of Africa shaded by the chosen measure')
put(P,'ranking','barChart',(440,188,400,516),{"Category":[colm('Country','country')],"Y":[meas('Leading Countries and Ghana')]},
 {"categoryAxis":[{"properties":{**noT}}],"valueAxis":[{"properties":{"show":F,"start":num(0)}}],"labels":[{"properties":{"show":T,"labelDisplayUnits":num(1)}}],"dataPoint":colour},'Top 14 countries, plus Ghana','Bar chart of the leading African countries with Ghana highlighted',sort='Leading Countries and Ghana')
EIGHT=[isin('peers','Country','area_code',[f'{a}L' for a in(81,53,217,195,107,159,32,233)])]
put(P,'growth','barChart',(856,188,400,276),{"Category":[colm('Country','country')],"Y":[meas('Country Growth since 2010')]},
 {"categoryAxis":[{"properties":{**noT}}],"valueAxis":[{"properties":{"show":F,"start":num(0)}}],"labels":[{"properties":{"show":T}}],"dataPoint":colour},'Growth since 2010 (1.0x means no change)','Bar chart of growth since 2010 for Ghana and seven other countries',sort='Country Growth since 2010',filters=EIGHT)
put(P,'thenNow','tableEx',(856,472,400,232),{"Values":[colm('Country','country','Country'),meas('Country Value 2010','2010'),meas('Country Value','Chosen year')]},
 {"total":[{"properties":{"totals":F}}]},'Then and now','Table of 2010 and chosen-year values for Ghana and seven other countries',sort='Country Value',filters=EIGHT)
pj=pages/P/'page.json';d=json.loads(pj.read_text(encoding='utf-8-sig'));d["filterConfig"]={"filters":[isin('africaOnly','Country','is_africa',["'Yes'"])]};pj.write_text(json.dumps(d,indent=2),encoding='utf-8')
j=pages/'pages.json';d=json.loads(j.read_text(encoding='utf-8-sig'));d["activePageName"]=next((a[7:] for a in sys.argv if a.startswith('--open=')),'plate');j.write_text(json.dumps(d,indent=2),encoding='utf-8')
print('visuals',count)
