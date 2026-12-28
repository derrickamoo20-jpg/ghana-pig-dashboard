"""Write the plain visuals for pages 2 and 5 and the measures they need.
Close Power BI Desktop first. Refuses to replace existing visuals unless --force is given.
Usage: python -I scripts/build_pages.py <project folder> [--force]"""
import sys,json,pathlib
root=pathlib.Path(sys.argv[1]).resolve();force='--force' in sys.argv
pages=root/'dashboard/GhanaPigs.Report/definition/pages'
for p in('herd','scenario'):
    v=pages/p/'visuals'
    if v.exists() and any(v.iterdir()):
        if not force:sys.exit(f'{p} already has visuals; not overwriting')
        # files are overwritten in place: OneDrive can lock folders that are deleted and recreated
# ---- measures
f=root/'dashboard/GhanaPigs.SemanticModel/definition/tables/Key Measures.tmdl'
raw=f.read_bytes().decode('utf-8');nl='\r\n' if '\r\n' in raw else '\n';s=raw.replace('\r\n','\n')
new="IF(ISFILTERED('Year'[Year]), IF(HASONEVALUE('Year'[Year]), MAX('Year'[Year]), MIN(MAX('Year'[Year]), 2024)), 2023)"
s=s.replace("IF(ISFILTERED('Year'[Year]), MAX('Year'[Year]), 2023)",new);assert new in s
B="'Year'[Year] = 2023"
ADD=[
('Pork Output 2023 t','Scenario','#,0',f"CALCULATE([Pork Output t], {B})"),
('Pork Imports 2023 t','Scenario','#,0',f"CALCULATE([Pork Imports t], {B})"),
('Output Needed to Replace Imports t','Scenario','#,0',"[Pork Output 2023 t] + [Pork Imports 2023 t]"),
('Swine Fever Reports','Ghana','0',"IF(MAX('Year'[Year]) <= 2024, CALCULATE(COUNTROWS('Swine Fever Events'), 'Swine Fever Events'[record_type] = \"Event\") + 0)"),
('Swine Fever Places','Ghana','',"CONCATENATEX(FILTER('Swine Fever Events', 'Swine Fever Events'[record_type] = \"Event\"), 'Swine Fever Events'[region] & \" (\" & 'Swine Fever Events'[place] & \")\", \"; \")")]
for n,fo,fm,dx in ADD:
    if f"measure '{n}'" in s:continue
    block=f"\tmeasure '{n}' = {dx}\n"+(f"\t\tformatString: {fm}\n" if fm else '')+f"\t\tdisplayFolder: {fo}\n\n"
    i=s.index('\tcolumn Blank');s=s[:i]+block+s[i:]
f.write_bytes(s.replace('\n',nl).encode('utf-8'))
# ---- visuals
SCH='https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.0.0/schema.json'
lit=lambda v:{"expr":{"Literal":{"Value":v}}}
txt=lambda t:lit("'"+t.replace("'","''")+"'")
T,F=lit('true'),lit('false');num=lambda n:lit(f'{n}D')
col=lambda h:{"solid":{"color":txt(h)}}
PINK,GREEN,AMBER,GREY,INK='#C8644F','#3F6B4F','#D9962F','#B8AFA5','#3B332D'
def meas(n):return {"field":{"Measure":{"Expression":{"SourceRef":{"Entity":"Key Measures"}},"Property":n}},"queryRef":f"Key Measures.{n}","nativeQueryRef":n}
def colm(t,c):return {"field":{"Column":{"Expression":{"SourceRef":{"Entity":t}},"Property":c}},"queryRef":f"{t}.{c}","nativeQueryRef":c}
named=lambda p,d:{**p,"displayName":d}
count={}
def put(page,name,kind,box,roles=None,objects=None,title=None,alt=None):
    z=count[page]=count.get(page,0)+1;x,y,w,h=box
    v={"visualType":kind}
    if roles:v["query"]={"queryState":{r:{"projections":ps} for r,ps in roles.items()}}
    if objects:v["objects"]=objects
    vc={"title":[{"properties":{"show":T,"text":txt(title),"fontSize":num(11),"fontColor":col(INK)}} if title else {"properties":{"show":F}}]}
    if alt:vc["general"]=[{"properties":{"altText":txt(alt)}}]
    v["visualContainerObjects"]=vc;v["drillFilterOtherVisuals"]=True
    d=pages/page/'visuals'/name;d.mkdir(parents=True,exist_ok=True)
    (d/'visual.json').write_text(json.dumps({"$schema":SCH,"name":name,"position":{"x":x,"y":y,"z":z*1000,"width":w,"height":h,"tabOrder":z*1000},"visual":v},indent=2,ensure_ascii=False),encoding='utf-8')
def text(page,name,box,runs):
    put(page,name,'textbox',box,objects={"general":[{"properties":{"paragraphs":[{"textRuns":[{"value":t,"textStyle":{"fontSize":f"{z}pt","color":c,**({"fontWeight":"bold"} if b else {})}}]} for t,z,b,c in runs]}}]})
def card(page,name,box,m,title,size=24,colour=INK,alt=None):
    put(page,name,'card',box,{"Values":[meas(m)]},{"labels":[{"properties":{"fontSize":num(size),"color":col(colour),"labelDisplayUnits":num(1)}}],"categoryLabels":[{"properties":{"show":F}}]},title,alt)
fills=lambda d:[{"properties":{"fill":col(c)},"selector":{"metadata":f"Key Measures.{m}"}} for m,c in d.items()]
line=lambda i,v,label:{"properties":{"show":T,"value":num(v),"displayName":txt(label),"lineColor":col(INK),"style":txt('dashed'),"dataLabelShow":T,"dataLabelText":txt('Name'),"dataLabelColor":col(INK)},"selector":{"id":str(i)}}
noT={"showAxisTitle":F}
# page 2
P='herd'
text(P,'title',(24,4,700,84),[("Ghana's herd has grown more than sixfold since 1961",20,True,INK),("But the 2022-2024 figures are estimates, and official sources disagree",11,False,INK)])
card(P,'showingYear',(740,12,130,72),'Report Year','Cards show year',18)
put(P,'yearSlicer','slicer',(886,12,370,72),{"Values":[colm('Year','Year')]},{"data":[{"properties":{"mode":txt('Between')}}],"header":[{"properties":{"show":F}}]},'Choose years','Year range slider')
for i,(m,y,t) in enumerate((('Herd','Herd Change on Year','Pigs in Ghana'),('Pigs Slaughtered','Pigs Slaughtered Change on Year','Pigs slaughtered'),('Pork Output t','Pork Output Change on Year','Pork output (tonnes)'),('Meat per Pig','Meat per Pig Change on Year','Meat per pig (kg)'))):
    x=24+i*312
    card(P,f'card{i}',(x,92,180,84),m,t,22,PINK,t);card(P,f'change{i}',(x+180,92,116,84),y,'On year before',13,INK,t+', change on the year before')
put(P,'herdTrend','lineChart',(24,188,820,316),{"Category":[colm('Year','Year')],"Y":[named(meas('Herd'),'All years'),named(meas('Herd Official'),'Official figure')]},
 {"categoryAxis":[{"properties":{"axisType":txt('Scalar'),**noT}}],"valueAxis":[{"properties":dict(noT)}],"legend":[{"properties":{"show":T,"position":txt('Top')}}],"dataPoint":fills({'Herd':GREY,'Herd Official':PINK}),"lineStyles":[{"properties":{"strokeWidth":num(3)},"selector":{"metadata":"Key Measures.Herd"}},{"properties":{"strokeWidth":num(0),"showMarker":T,"markerSize":num(5)},"selector":{"metadata":"Key Measures.Herd Official"}}],"xAxisReferenceLine":[line(1,2005.5,'2005-06: likely change of method')]},'Pigs in Ghana, 1961-2024','Line chart of the pig herd from 145,000 in 1961 to 951,000 in 2024, with a jump in 2006 that is probably a change of method')
put(P,'asfTimeline','clusteredColumnChart',(24,512,820,192),{"Category":[colm('Year','Year')],"Y":[meas('Swine Fever Reports')],"Tooltips":[meas('Swine Fever Places')]},
 {"categoryAxis":[{"properties":{"axisType":txt('Scalar'),**noT}}],"valueAxis":[{"properties":dict(noT)}],"dataPoint":[{"properties":{"defaultColor":col(INK)}}]},'African swine fever outbreaks found in our sources (not a complete record)','Column chart of swine fever reports by year: 1999, 2002, 2016, 2017, 2018, 2021 and 2024')
put(P,'whichNumber','clusteredBarChart',(860,188,396,316),{"Y":[named(meas('Herd 2018 Ministry'),'Ministry projection'),named(meas('Herd 2018 FAOSTAT'),'FAOSTAT'),named(meas('Herd 2018 Census'),'Census 2017/18')]},
 {"labels":[{"properties":{"show":T,"labelDisplayUnits":num(1)}}],"valueAxis":[{"properties":{"show":F,"start":num(0)}}],"legend":[{"properties":{"show":T,"position":txt('Top')}}],"dataPoint":fills({'Herd 2018 Ministry':AMBER,'Herd 2018 FAOSTAT':PINK,'Herd 2018 Census':GREEN})},'Which number is right? Pigs in 2018, by source','Bar chart of the 2018 herd: ministry 845,000, FAOSTAT 792,000, census 507,259')
text(P,'notes',(860,512,396,192),[("How to read this page",12,True,INK),("Dots mark years with an official figure. Years without a dot are estimates.",10,False,INK),("The census left out 4,875 commercial and institutional holdings that kept pigs but gave no count.",10,False,INK),("Pork output is mostly calculated from herd size, not measured.",10,False,INK),("The change on the year before is blank for 2006, when the method probably changed.",10,False,INK)])
# page 5
P='scenario'
text(P,'title',(24,4,1232,84),[("Heavier pigs could replace Ghana's pork imports, with no extra animals",20,True,INK),("Move the sliders. This is a scenario based on estimated 2023 figures, not a forecast.",11,False,INK)])
def slider(name,y,t,title,default):
    c={"Column":{"Expression":{"SourceRef":{"Source":"t"}},"Property":t}}
    flt={"filter":{"Version":2,"From":[{"Name":"t","Entity":t,"Type":0}],"Where":[{"Condition":{"Comparison":{"ComparisonKind":0,"Left":c,"Right":{"Literal":{"Value":f"{default}D"}}}}}]}}
    put(P,name,'slicer',(24,y,360,104),{"Values":[colm(t,t)]},{"data":[{"properties":{"mode":txt('Single'),"numericStart":num(default)}}],"header":[{"properties":{"show":F}}],"general":[{"properties":{"filter":flt}}]},title,title)
slider('sliderMeat',92,'Meat per Pig kg','Meat per pig (kg)',44)
slider('sliderHerd',204,'Herd Change','Change in herd size',0)
slider('sliderShare',316,'Slaughter Share','Share of herd slaughtered each year',0.79)
text(P,'tryThese',(24,428,360,132),[("Try these for meat per pig",12,True,INK),("44 kg: Ghana in 2023",10,False,INK),("50 kg: the average across Africa in 2024",10,False,INK),("50.5 kg: enough to replace 2023 imports",10,False,INK)])
text(P,'formula',(24,568,360,136),[("How it works",12,True,INK),("Pork output = herd x share slaughtered x meat per pig",10,False,INK),("Starting values: 917,783 pigs, 79.3% slaughtered, 43.7 kg per pig",10,False,INK)])
card(P,'replaced',(400,92,280,120),'Scenario Imports Replaced','Share of 2023 imports replaced',36,GREEN)
card(P,'output',(696,92,272,120),'Scenario Pork Output t','Pork output in this scenario (tonnes)',26,PINK)
card(P,'extra',(984,92,272,120),'Scenario Extra Pork t','Extra pork compared with 2023 (tonnes)',26)
put(P,'compare','clusteredBarChart',(400,224,856,196),{"Y":[named(meas('Pork Output 2023 t'),'Output in 2023'),named(meas('Scenario Pork Output t'),'This scenario'),named(meas('Output Needed to Replace Imports t'),'Needed to replace imports')]},
 {"labels":[{"properties":{"show":T,"labelDisplayUnits":num(1)}}],"valueAxis":[{"properties":{"show":F,"start":num(0)}}],"legend":[{"properties":{"show":T,"position":txt('Top')}}],"dataPoint":fills({'Pork Output 2023 t':GREY,'Scenario Pork Output t':PINK,'Output Needed to Replace Imports t':GREEN})},'Is it enough? Pork output (tonnes)','Bar chart comparing 2023 output, the scenario and the output needed to replace imports')
put(P,'curve','lineChart',(400,432,856,272),{"Category":[colm('Meat per Pig kg','Meat per Pig kg')],"Y":[named(meas('Scenario Imports Replaced'),'Imports replaced')]},
 {"categoryAxis":[{"properties":{"axisType":txt('Scalar'),"start":num(44),"end":num(56),**noT}}],"valueAxis":[{"properties":{"start":num(0),"end":num(2),**noT}}],"dataPoint":fills({'Scenario Imports Replaced':GREEN}),"y1AxisReferenceLine":[line(1,1,'All 2023 imports replaced')],"xAxisReferenceLine":[line(2,50,'Africa average')]},'Share of 2023 imports replaced, by meat per pig (kg)','Line chart: imports are fully replaced at about 50.5 kg per pig')
pj=pages/P/'page.json';d=json.loads(pj.read_text(encoding='utf-8-sig'))
d["visualInteractions"]=[{"source":"sliderMeat","target":"curve","type":"NoFilter"}]
pj.write_text(json.dumps(d,indent=2),encoding='utf-8')
j=pages/'pages.json';d=json.loads(j.read_text(encoding='utf-8-sig'));d["activePageName"]=next((a[7:] for a in sys.argv if a.startswith('--open=')),'herd');j.write_text(json.dumps(d,indent=2),encoding='utf-8')
print('visuals',count)
