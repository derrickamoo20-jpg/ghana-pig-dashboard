"""Step 5: theme, artwork, welcome and about pages, page buttons, presets, pig gauge and accessibility.
Works on the pages as they are: existing visuals keep their content. Safe to rerun. Close Power BI Desktop first.
Usage: python -I scripts/build_design.py <project folder> [--open=page]"""
import re,sys,json,pathlib,shutil
root=pathlib.Path(sys.argv[1]).resolve();rep=root/'dashboard/GhanaPigs.Report';pages=rep/'definition/pages'
SCHEMA='https://developer.microsoft.com/json-schemas/fabric/item/report/definition/'
W,H,SB=1456,819,184;SUN='#F2B24D'
CREAM,INK,CLAY,GREEN,AMBER,AMBERTEXT,GREY,OTHER,BLUE='#FBF4E9','#33261F','#B84A32','#1E5038','#C27C0E','#8F5606','#8A7F74','#988D82','#4F7396'
load=lambda f:json.loads(f.read_text(encoding='utf-8-sig'))
def save(f,d):f.parent.mkdir(parents=True,exist_ok=True);f.write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf-8')
lit=lambda v:{"expr":{"Literal":{"Value":v}}}
txt=lambda t:lit("'"+t.replace("'","''")+"'")
T,F=lit('true'),lit('false');num=lambda n:lit(f'{n}D');col=lambda h:{"solid":{"color":txt(h)}}
mexp=lambda n:{"Measure":{"Expression":{"SourceRef":{"Entity":"Key Measures"}},"Property":n}}
res=lambda n:{"expr":{"ResourcePackageItem":{"PackageName":"RegisteredResources","PackageType":1,"ItemName":n}}}
# ---- measures
f=root/'dashboard/GhanaPigs.SemanticModel/definition/tables/Key Measures.tmdl'
raw=f.read_bytes().decode('utf-8');nl='\r\n' if '\r\n' in raw else '\n';s=raw.replace('\r\n','\n')
for a,b in(('#C8644F',CLAY),('#CFC6BB',OTHER)):s=s.replace(a,b)
body="M66 130C66 72 130 46 212 46C304 46 352 84 352 142C352 200 300 218 212 218C122 218 66 192 66 130Z"
head="M30 122C32 82 62 62 98 64C140 66 158 98 154 132C150 168 120 184 88 180C52 176 28 156 30 122Z"
# one pig drawn twice: a pale one, and a full-colour one revealed from the feet up
a=("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 30 400 236'>"
 "<defs><g id='g'><path d='M346 118q28-6 24-26t-20-8q-10 12 8 18t30-10' fill='none' stroke='#BC614F' stroke-width='8' stroke-linecap='round'/><g fill='#BC614F'><rect x='150' y='180' width='32' height='74' rx='11'/><rect x='288' y='180' width='32' height='74' rx='11'/></g>"
 f"<path d='{body}' fill='#E08E78'/><g fill='#E08E78'><rect x='112' y='180' width='34' height='76' rx='11'/><rect x='250' y='180' width='34' height='76' rx='11'/></g><path d='{head}' fill='#E79C87'/><path d='M96 74C112 44 146 40 158 52C156 82 138 108 112 108C100 102 94 90 96 74Z' fill='#BC614F'/><ellipse cx='38' cy='136' rx='21' ry='25' fill='#F7C9B8'/></g>"
 "<clipPath id='p'><rect width='400' y='").replace('#','%23')
b=("'/></clipPath></defs><use href='#g' opacity='.25'/><use href='#g' clip-path='url(#p)'/><g fill='#271C18'><ellipse cx='32' cy='130' rx='4' ry='6'/><ellipse cx='44' cy='131' rx='4' ry='6'/><circle cx='78' cy='106' r='8'/></g><circle cx='75' cy='103' r='3' fill='#fff'/></svg>").replace('#','%23')
LV="VAR r = MIN(1, MAX(0, [Scenario Imports Replaced])) "
ADD=[('Pig Gauge',LV+f'VAR h = ROUND(211 * r, 0) RETURN "{a}" & (256 - h) & "\' height=\'" & h & "{b}"',"\t\tdataCategory: ImageUrl\n"),
('Pig Gauge Description','"Drawing of a pig filled to " & FORMAT(MIN(1, MAX(0, [Scenario Imports Replaced])), "0%") & ". A full pig means all 2023 pork imports are replaced."','')]
for n,dx,extra in ADD:
    s=re.sub(rf"(?m)^\tmeasure '{n}' = .*$",lambda _:f"\tmeasure '{n}' = {dx}",s)
    if f"measure '{n}'" not in s:
        i=s.index('\tcolumn Blank');s=s[:i]+f"\tmeasure '{n}' = {dx}\n\t\tdisplayFolder: Scenario\n{extra}\n"+s[i:]
f.write_bytes(s.replace('\n',nl).encode('utf-8'))
# ---- theme and resources
RR=rep/'StaticResources/RegisteredResources';RR.mkdir(parents=True,exist_ok=True);THEME='GhanaPigsTheme.json'
img=['welcome.svg']+[f'frame_{p}.png' for p in('herd','plate','neighbours','scenario','about')]
for n in img:shutil.copyfile(root/'artwork'/n,RR/n)
fam,semi="Segoe UI","Segoe UI Semibold"
save(RR/THEME,{"name":"Ghana Pigs","dataColors":[CLAY,GREEN,AMBER,BLUE,GREY,INK],"background":"#FFFFFF","foreground":INK,"tableAccent":CLAY,
 "textClasses":{"label":{"fontFace":fam,"fontSize":10,"color":INK},"title":{"fontFace":semi,"fontSize":11,"color":INK},"callout":{"fontFace":semi,"fontSize":22,"color":INK},"header":{"fontFace":semi,"fontSize":11,"color":INK}},
 "visualStyles":{"*":{"*":{"background":[{"show":False}],"title":[{"fontFamily":semi,"fontColor":{"solid":{"color":INK}}}],"categoryAxis":[{"labelColor":{"solid":{"color":INK}},"fontSize":10}],"valueAxis":[{"labelColor":{"solid":{"color":INK}},"fontSize":10,"gridlineColor":{"solid":{"color":"#E5D6BF"}}}],"labels":[{"color":{"solid":{"color":INK}},"fontSize":10}],"legend":[{"labelColor":{"solid":{"color":INK}},"fontSize":10}]}}}})
r=load(rep/'definition/report.json')
r["themeCollection"]={"customTheme":{"name":THEME,"reportVersionAtImport":{"visual":"2.0.0","report":"3.0.0","page":"2.0.0"},"type":"RegisteredResources"}}
r["resourcePackages"]=[{"name":"RegisteredResources","type":"RegisteredResources","items":[{"name":THEME,"path":THEME,"type":"CustomTheme"}]+[{"name":n,"path":n,"type":"Image"} for n in img]}]
save(rep/'definition/report.json',r)
# ---- existing pages: make room for the menu, stronger colours, fuller alt text
for p in('herd','plate','neighbours','scenario'):
    pj=pages/p/'page.json';d=load(pj);dx,dy=(SB,20) if d["height"]==720 else (SB,-44) if d["width"]==1280 else (0,0)
    for v in(pages/p/'visuals').glob('*/visual.json'):
        if v.parent.name.startswith('nav'):continue
        t=v.read_text(encoding='utf-8-sig');amber=AMBERTEXT if '"visualType": "card"' in t else AMBER
        for x,y in(('#C8644F',CLAY),('#D9962F',amber),('#F0D9B0',GREY),('#3F6B4F',GREEN),('#B8AFA5',GREY),('#7A5C48',BLUE)):t=t.replace(x,y)
        o=json.loads(t);o["position"]["y"]+=dy;o["position"]["x"]+=dx;save(v,o)
    d["height"]=H;d["width"]=W;save(pj,d)
def edit(p,n,fn):
    v=pages/p/'visuals'/n/'visual.json';o=load(v);fn(o);save(v,o)
def alt(t):
    def fn(o):o["visual"].setdefault("visualContainerObjects",{})["general"]=[{"properties":{"altText":t if isinstance(t,dict) else txt(t)}}]
    return fn
ALT={('herd','showingYear'):"The year the headline cards show",('herd','yearSlicer'):"Year range. Changes the cards and the charts by year",
('herd','whichNumber'):"Bar chart of three sources for the 2018 herd, top to bottom: ministry projection 845,000, FAOSTAT 792,000, census 507,259",
('herd','asfTimeline'):"Column chart of African swine fever outbreaks found in our sources: one each in 1999, 2002, 2016, 2018, 2021 and 2024, and two in 2017. Not a complete record",
('plate','yearSlicer'):"Year range. Changes the cards and the charts by year",('plate','showingYear'):"The year the headline cards show",
('plate','supply'):"Stacked column chart, 1961 to 2024. Pork produced in Ghana makes up most of supply in recent decades; imports sit on top. The 2024 import figure is grey because it is doubtful",
('plate','share'):"Line chart of imports as a share of pork supply, 1961 to 2024. It was 13.6% in 2023. The 2024 point is grey because it is doubtful",
('plate','products'):"Donut chart of pork imports by product. In 2023 sausages were 40% and offal 38%",
('neighbours','measureSlicer'):"Choose what to compare: herd size, pork output, meat per pig or pork supply per person",('neighbours','yearSlicer'):"Choose a year from 2010 to 2024",
('neighbours','map'):"Map of Africa shaded by the chosen measure, darker for higher values. The ranking chart beside it gives the leading values as text",
('neighbours','ranking'):"Bar chart of the 14 leading African countries for the chosen measure, plus Ghana, highest first",
('neighbours','growth'):"Bar chart of growth since 2010 for Ghana and seven other countries, highest first. Herd size in 2023: Benin 2.7 times, Ghana 1.7 times",
('neighbours','ghanaValue'):"Ghana's value for the chosen measure and year",
('scenario','sliderMeat'):"Slider: meat per pig in kilograms. Ghana's 2023 value is 44",('scenario','sliderHerd'):"Slider: change in herd size. Zero means the 2023 herd",
('scenario','sliderShare'):"Slider: share of the herd slaughtered each year. The 2023 value is 79%",
('scenario','replaced'):"Share of 2023 pork imports replaced in this scenario",('scenario','output'):"Pork output in this scenario, in tonnes",('scenario','extra'):"Extra pork compared with 2023, in tonnes",
('scenario','compare'):"Bar chart, top to bottom: output in 2023, output in this scenario, and the 36,775 tonnes needed to replace imports"}
for(p,n),t in ALT.items():edit(p,n,alt(t))
def donut(o):
    b=o["visual"]["objects"];b["labels"][0]["properties"]["labelStyle"]=txt('Category, percent of total');b["legend"]=[{"properties":{"show":F}}]
    o["visual"]["visualContainerObjects"]["title"][0]["properties"]["text"]=txt('What gets imported (share of product weight)')
edit('plate','products',donut)
v=pages/'plate/visuals/title/visual.json';v.write_text(v.read_text(encoding='utf-8').replace('so it is faded.','so it is shown in grey.').replace("Most of Ghana's pork is home-grown, but imports fill a gap","Most of Ghana's pork is home-grown"),encoding='utf-8')
def thick(o):o["visual"]["objects"]["categoryAxis"]=[{"properties":{"show":F,"innerPadding":num(0)}}]
edit('scenario','compare',lambda o:(o["position"].update(width=540),thick(o)));edit('herd','whichNumber',thick)
edit('scenario','extra',lambda o:o['visual']['visualContainerObjects']['title'][0]['properties'].update(text=txt('Extra pork vs 2023 (tonnes)')))
edit('scenario','formula',lambda o:o["position"].update(y=560,height=164))
# ---- new visuals
def put(p,name,kind,box,order,objects=None,vc=None,query=None,z=None):
    x,y,w,h=box;v={"visualType":kind}
    if p!='welcome' and not name.startswith(('nav','frame')):x+=SB;y-=44   # boxes are given in the original page layout
    if query:v["query"]={"queryState":query}
    if objects:v["objects"]=objects
    v["visualContainerObjects"]={"title":[{"properties":{"show":F}}],"visualHeader":[{"properties":{"show":F}}],**(vc or {})};v["drillFilterOtherVisuals"]=True
    save(pages/p/'visuals'/name/'visual.json',{"$schema":SCHEMA+"visualContainer/2.0.0/schema.json","name":name,"position":{"x":x,"y":y,"z":z if z is not None else order,"width":w,"height":h,"tabOrder":order},"visual":v})
def text(p,name,box,runs,order):
    put(p,name,'textbox',box,order,{"general":[{"properties":{"paragraphs":[{"textRuns":[{"value":t,"textStyle":{"fontSize":f"{z}pt","color":c,**({"fontWeight":"bold"} if b else {})}}]} for t,z,b,c in runs]}}]})
def button(p,name,box,label,link,order,fill,ink,hover,size=10,altText=None,radius=8,outline=None):
    dfl={"id":"default"};hov={"id":"hover"}
    put(p,name,'actionButton',box,order,{"icon":[{"properties":{"show":F},"selector":dfl}],
     "text":[{"properties":{"show":T}},{"properties":{"text":txt(label),"fontColor":col(ink),"fontSize":num(size),"fontFamily":txt(semi),"horizontalAlignment":txt('center'),"verticalAlignment":txt('middle')},"selector":dfl},{"properties":{"fontColor":col(INK)},"selector":hov}],
     "fill":[{"properties":{"show":T}},{"properties":{"fillColor":col(fill),"transparency":num(0)},"selector":dfl},{"properties":{"fillColor":col(hover),"transparency":num(0)},"selector":hov}],
     "outline":[{"properties":{"show":T if outline else F}}]+([{"properties":{"lineColor":col(outline),"weight":num(1)},"selector":dfl}] if outline else []),
     "shape":[{"properties":{"tileShape":txt('rectangleRounded'),"rectangleRoundedCurve":num(radius)}}]},
     {"visualLink":[{"properties":{"show":T,**link}}],"general":[{"properties":{"altText":txt(altText or label)}}]},z=50000+order)
PAD0={"padding":[{"properties":{k:num(0) for k in('top','bottom','left','right')}}]}
go=lambda p:{"type":txt('PageNavigation'),"navigationSection":txt(p)}
NAV=[('welcome','Welcome',92),('herd',"Ghana's herd",128),('plate','Pork on the plate',148),('neighbours','Ghana and its neighbours',200),('scenario','What would it take?',164),('about','About the data',132)]
def menu(p,name,y,label,link,order,me):
    cream,hov={"id":"default"},{"id":"hover"}
    put(p,name,'actionButton',(10,y,158,42),order,{"icon":[{"properties":{"show":F},"selector":cream}],
     "text":[{"properties":{"show":T}},{"properties":{"text":txt(label),"fontColor":col('#FFFFFF' if me else '#FFF3DC'),"fontSize":num(10),"fontFamily":txt(semi),"horizontalAlignment":txt('left'),"verticalAlignment":txt('middle'),"leftMargin":lit('36L'),"rightMargin":lit('2L')},"selector":cream}],
     "fill":[{"properties":{"show":T}},{"properties":{"fillColor":col('#FFFFFF'),"transparency":num(100)},"selector":cream},{"properties":{"fillColor":col('#FFFFFF'),"transparency":num(82)},"selector":hov}],
     "outline":[{"properties":{"show":F}}],"shape":[{"properties":{"tileShape":txt('rectangleRounded'),"rectangleRoundedCurve":num(12)}}]},
     {**PAD0,"visualLink":[{"properties":{"show":T,**link}}],"general":[{"properties":{"altText":txt(label+(', current page' if me else ', go to page'))}}]},z=50000+order)
for p in('herd','plate','neighbours','scenario','about'):
    for i,(q,l,w) in enumerate(NAV):menu(p,f'nav{i}',118+i*50,{'neighbours':'Neighbours','scenario':'What if?'}.get(q,l),go(q),10+i*10,q==p)
    pj=pages/p/'page.json'
    d=load(pj) if pj.exists() else {"$schema":SCHEMA+"page/1.0.0/schema.json","name":"about","displayName":"About the data","displayOption":"FitToPage","height":H,"width":W}
    d["height"]=H;d["width"]=W
    d["objects"]={"background":[{"properties":{"color":col(CREAM),"transparency":num(0)}}],"outspace":[{"properties":{"color":col(CREAM),"transparency":num(0)}}]}
    save(pj,d)
    # the frame is a picture on the page, not the page background: Power BI Desktop stretches backgrounds slightly
    put(p,'frame','image',(0,0,W,H),60000,{"general":[{"properties":{"imageUrl":res(f'frame_{p}.png')}}],"imageScaling":[{"properties":{"imageScalingType":txt('Fit')}}]},{**PAD0,"general":[{"properties":{"altText":txt('Decorative page frame')}}]},z=0)
# welcome
P='welcome';d=load(pages/P/'page.json');d["height"]=H;d["width"]=W;d["objects"]={"background":[{"properties":{"color":col(CREAM),"transparency":num(0)}}],"outspace":[{"properties":{"color":col(CREAM),"transparency":num(0)}}]};save(pages/P/'page.json',d)
put(P,'scene','image',(0,0,W,H),900,{"general":[{"properties":{"imageUrl":res('welcome.svg')}}],"imageScaling":[{"properties":{"imageScalingType":txt('Fit')}}]},{**PAD0,"general":[{"properties":{"altText":txt("Illustration: a pink sow and two piglets on green hills in front of a thatched house, a baobab tree and a rising sun")}}]},z=0)
text(P,'title',(60,52,640,270),[("The Pig Picture",48,True,INK),("Ghana's pork story, 1961-2024",20,False,CLAY),("",8,False,INK),("Ghana's herd has grown 71% since 2010, yet about 14% of its pork still comes from abroad. Heavier pigs could close that gap.",14,False,INK)],10)
box={"background":[{"properties":{"show":T,"color":col('#FFFFFF'),"transparency":num(0)}}],"border":[{"properties":{"show":T,"color":col('#E5D6BF'),"radius":num(10)}}]}
for i,(m,t,c) in enumerate((('Herd','Pigs in Ghana',CLAY),('Pork Output t','Pork output (tonnes)',GREEN),('Import Share','Imports, share of supply',AMBERTEXT))):
    put(P,f'card{i}','card',(64+i*206,340,194,106),20+i*10,{"labels":[{"properties":{"fontSize":num(30),"color":col(INK),"labelDisplayUnits":num(1)}}],"categoryLabels":[{"properties":{"show":F}}]},
     {**box,"title":[{"properties":{"show":T,"text":txt(t),"fontSize":num(11),"fontColor":col(INK)}}],"general":[{"properties":{"altText":txt(t+', 2023')}}]},{"Values":{"projections":[{"field":mexp(m),"queryRef":f"Key Measures.{m}","nativeQueryRef":m}]}})
text(P,'yearNote',(60,452,620,32),[("All three are for 2023, the last year with officially reported imports.",11,False,INK)],60)
for i,(q,l,_) in enumerate(NAV[1:]):button(P,f'nav{i+1}',(64+i*270,732,248,62),l,go(q),100+i*10,'#FFFFFF',INK,SUN,13,l+', go to page',12)
# page 5: presets and pig gauge
P='scenario'
text(P,'tryThese',(24,492,360,34),[("Quick settings: meat per pig",12,True,INK)],5000)
ENT=(('sliderMeat','Meat per Pig kg'),('sliderHerd','Herd Change'),('sliderShare','Slaughter Share'));bm=rep/'definition/bookmarks'
for i,(n,l,kg) in enumerate((('presetToday','Today 44 kg',44),('presetAfrica','Africa average 50 kg',50),('presetReplace','Replace imports 50.5 kg',50.5))):
    button(P,n,(32+i*116,528,108,56),l,{"type":txt('Bookmark'),"bookmark":txt(n)},5100+i*10,CREAM,INK,SUN,10,f'{l}. Sets meat per pig and resets the other two sliders',8,GREY)
    vcs={}
    for(sl,t),x in zip(ENT,(kg,0,0.79)):
        flt={"filter":{"Version":2,"From":[{"Name":"t","Entity":t,"Type":0}],"Where":[{"Condition":{"Comparison":{"ComparisonKind":0,"Left":{"Column":{"Expression":{"SourceRef":{"Source":"t"}},"Property":t}},"Right":{"Literal":{"Value":f"{x}D"}}}}}]}}
        vcs[sl]={"singleVisual":{"visualType":"slicer","objects":{"merge":{"data":[{"properties":{"mode":txt('Single'),"numericStart":num(x)}}],"general":[{"properties":{"filter":flt}}]}}}}
    save(bm/f'{n}.bookmark.json',{"$schema":SCHEMA+"bookmark/1.0.0/schema.json","displayName":l,"name":n,"options":{"applyOnlyToTargetVisuals":True,"targetVisualNames":[e[0] for e in ENT],"suppressDisplay":True,"suppressActiveSection":True},"explorationState":{"version":"1.3","activeSection":P,"sections":{P:{"visualContainers":vcs}}}})
save(bm/'bookmarks.json',{"$schema":SCHEMA+"bookmarksMetadata/1.0.0/schema.json","items":[{"name":n} for n in('presetToday','presetAfrica','presetReplace')]})
put(P,'pigGauge','image',(956,288,300,196),10500,{"image":[{"properties":{"sourceType":txt('imageData'),"sourceField":{"expr":mexp('Pig Gauge')}}}]},{"title":[{"properties":{"show":T,"text":txt('Fill the pig to replace all imports'),"fontSize":num(11),"fontColor":col(INK)}}],"general":[{"properties":{"altText":{"expr":mexp('Pig Gauge Description')}}}]})
# about
P='about'
text(P,'title',(24,68,1232,84),[("About the data",20,True,INK),("Every figure comes from a published source. Many are estimates, so treat small differences with care.",11,False,INK)],1000)
h=lambda t:(t,14,True,INK);q=lambda t:(t,11,False,INK);gap=("",6,False,INK)
text(P,'sources',(32,164,384,588),[h("Where the numbers come from"),gap,q("FAOSTAT, the statistics service of the UN Food and Agriculture Organization (FAO): herds, slaughter, pork output, trade and food supply."),gap,q("Ghana's Ministry of Food and Agriculture: national livestock figures."),gap,q("Ghana's 2017/18 Census of Agriculture: 507,259 pigs."),gap,q("Published reports: African swine fever outbreaks."),gap,q("No values were invented. Where a figure is missing, it is left blank.")],2000)
text(P,'flags',(448,164,384,588),[h("How sure are we?"),gap,("Official",12,True,CLAY),q("Reported to FAO by the government. It does not mean every animal was counted."),gap,("Estimated",12,True,CLAY),q("Worked out by FAO from other information."),gap,("Imputed",12,True,CLAY),q("Filled in by FAO with a statistical method. Ghana's 2022-2024 herd and pork output are imputed."),gap,("From international organizations",12,True,CLAY),q("Taken from other international bodies. Ghana's 2024 imports have this label.")],3000)
text(P,'warnings',(864,164,384,588),[h("Read before quoting"),gap,q("Herd size is disputed. For 2018, sources range from 507,259 to 845,000."),gap,q("Pork output is mostly a formula based on herd size, not weighed meat."),gap,q("The 2005-06 herd jump of 61% looks like a change of method, not growth."),gap,q("2024 imports jump from about 5,000 to 20,211 tonnes. The sausage category behind it may include other meats."),gap,q("The swine fever list is not complete."),gap,q("The scenario page shows what the numbers imply. It is not a forecast.")],4000)
def recolour(o,c):
    v=o["visual"]
    if v["visualType"]=='textbox':
        for q in v["objects"]["general"][0]["properties"]["paragraphs"]:
            for t in q["textRuns"]:t["textStyle"]["color"]=c
    else:
        v["objects"]["labels"][0]["properties"]["color"]=col(c);v["visualContainerObjects"]["title"][0]["properties"]["fontColor"]=col(c)
for p,ns in {'herd':['notes'],'plate':['notes'],'scenario':['formula'],'about':['warnings']}.items():
    for n in ns:edit(p,n,lambda o:recolour(o,INK))
def figure(o,size,c=INK):
    recolour(o,c);o["visual"]["objects"]["labels"][0]["properties"]["fontSize"]=num(size)
for p,ns in {'herd':{**{f'card{i}':28 for i in range(4)},**{f'change{i}':15 for i in range(4)},'showingYear':20},'plate':{**{f'card{i}':28 for i in range(4)},'showingYear':20},
 'neighbours':{'ghanaValue':28,'ghanaRank':28,'showingYear':20},'scenario':{'replaced':40,'output':32,'extra':32}}.items():
    for n,z in ns.items():edit(p,n,lambda o:figure(o,z))
def serif(o):
    for i,q in enumerate(o["visual"]["objects"]["general"][0]["properties"]["paragraphs"]):
        for t in q["textRuns"]:
            t["textStyle"]["color"]=t["textStyle"]["color"] if P0=='welcome' else INK
            if i==0:
                t["textStyle"]["fontFamily"]="Georgia"
                if P0!='welcome':t["textStyle"]["fontSize"]="17pt"
for P0 in('welcome','herd','plate','neighbours','scenario','about'):edit(P0,'title',serif)
for p in('herd','plate','neighbours'):   # year controls sit inside the header panel
    for n in('showingYear','yearSlicer'):edit(p,n,lambda o:o["position"].update(y=22,height=76))
j=pages/'pages.json';d=load(j);d["pageOrder"]=[n[0] for n in NAV];d["activePageName"]=next((a[7:] for a in sys.argv if a.startswith('--open=')),'welcome');save(j,d)
print({p:len(list((pages/p).glob('visuals/*/visual.json'))) for p in d["pageOrder"]})
