"""Write the Power BI project (model + five blank pages) into dashboard/.
Refuses to run if the project exists, so work done in Power BI Desktop is never overwritten.
Usage: python -I scripts/build_powerbi.py <project folder>"""
import sys,json,csv,pathlib
root=pathlib.Path(sys.argv[1]).resolve();dash=root/'dashboard';N='GhanaPigs'
if dash.exists():sys.exit('dashboard/ already exists; not overwriting')
sm=dash/f'{N}.SemanticModel';rp=dash/f'{N}.Report'
def w(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s if isinstance(s,str) else json.dumps(s,indent=2),encoding='utf-8',newline='\n')
q=lambda n:"'"+n.replace("'","''")+"'"
INT={'area_code','item_code','year','element_code','ministry_herd_head'}
NUM={'value','pigs_dead','pigs_destroyed','pigs_eaten_by_owners','pigs_affected'}
FILES={'Ghana Annual':'ghana_annual.csv','Production':'fact_production.csv','Trade Africa':'fact_trade_africa.csv','Food Supply Africa':'fact_food_supply_africa.csv','Prices Africa':'fact_prices_africa.csv','Ghana Official':'fact_ghana_official.csv','Swine Fever Events':'fact_asf_events.csv','Country':'dim_country.csv','Item':'dim_item.csv','Source':'dim_source.csv'}
def kind(t,c):
    if c in INT:return 'int64'
    if c in NUM or (t=='Ghana Annual' and not c.endswith('_flag')):return 'double'
    if c=='accessed':return 'dateTime'
    return 'string'
M={'int64':'Int64.Type','double':'type number','string':'type text','dateTime':'type date'}
KEYS={'area_code','item_code','element_code','year','source_id'}
for t,f in FILES.items():
    cols=next(csv.reader(open(root/'data'/f,encoding='utf-8-sig')))
    L=[f'table {q(t)}','']
    for c in cols:
        k=kind(t,c);L+=[f'\tcolumn {c}',f'\t\tdataType: {k}']
        if c in KEYS and not(t in('Country','Item','Source')and c!='area_code' and c!='item_code' and c!='source_id'):L.append('\t\tisHidden')
        if (t,c) in {('Country','area_code'),('Item','item_code'),('Source','source_id')}:L.append('\t\tisKey')
        if c=='country':L.append('\t\tdataCategory: Country')
        if c=='url':L.append('\t\tdataCategory: WebUrl')
        L+=['\t\tsummarizeBy: none',f'\t\tsourceColumn: {c}','']
    types=', '.join('{"%s", %s}'%(c,M[kind(t,c)]) for c in cols)
    L+=[f'\tpartition {q(t)} = m','\t\tmode: import','\t\tsource =','\t\t\t\tlet',
        f'\t\t\t\t    Raw = Csv.Document(File.Contents(DataFolder & "\\{f}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        '\t\t\t\t    Headers = Table.PromoteHeaders(Raw, [PromoteAllScalars=true]),',
        '\t\t\t\t    Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),',
        f'\t\t\t\t    Typed = Table.TransformColumnTypes(Blanks, {{{types}}}, "en-US")','\t\t\t\tin','\t\t\t\t    Typed','']
    w(sm/f'definition/tables/{t}.tmdl','\n'.join(L))
w(sm/'definition/tables/Year.tmdl','''table Year

	column Year
		dataType: int64
		isKey
		formatString: 0
		summarizeBy: none
		sourceColumn: Year

	partition Year = m
		mode: import
		source =
				Table.FromColumns({{1961..2025}}, type table [Year = Int64.Type])
''')
for t,dax,fmt in (('Herd Change','GENERATESERIES(-0.2, 1, 0.05)','0%'),('Slaughter Share','GENERATESERIES(0.6, 0.95, 0.01)','0%'),('Meat per Pig kg','GENERATESERIES(30, 90, 0.5)','0.0')):
    w(sm/f'definition/tables/{t}.tmdl',f'''table {q(t)}

	column {q(t)}
		dataType: double
		formatString: {fmt}
		summarizeBy: none
		sourceColumn: [{t}]

		extendedProperty ParameterMetadata =
				{{
				  "version": 0
				}}

	partition {q(t)} = calculated
		mode: import
		source = SELECTCOLUMNS({dax}, "{t}", ROUND([Value], 2))
''')
w(sm/'definition/tables/Compare By.tmdl','''table 'Compare By'

	column 'Compare By'
		dataType: string
		summarizeBy: none
		sourceColumn: [Compare By]
		sortByColumn: Order

	column Order
		dataType: int64
		isHidden
		summarizeBy: none
		sourceColumn: [Order]

	partition 'Compare By' = calculated
		mode: import
		source = DATATABLE("Compare By", STRING, "Order", INTEGER, {{"Herd size", 1}, {"Pork output (t)", 2}, {"Meat per pig (kg)", 3}, {"Pork supply per person (kg)", 4}})
''')
at=lambda e:f"VAR y = [Report Year]\nRETURN CALCULATE({e}, 'Year'[Year] = y)"
ga=lambda c:at(f"SUM('Ghana Annual'[{c}])")
yoy=lambda m,extra='':f"VAR y = [Report Year]\nVAR prev = CALCULATE([{m}], 'Year'[Year] = y - 1)\nRETURN {extra}DIVIDE([{m}] - prev, prev)"
B="'Year'[Year] = 2023"
E=[ # name, folder, format, description, dax
('Report Year','Settings','0','Latest selected year; 2023 when no year is selected.',"IF(ISFILTERED('Year'[Year]), IF(HASONEVALUE('Year'[Year]), MAX('Year'[Year]), MIN(MAX('Year'[Year]), 2024)), 2023)"),
('Herd','Ghana','#,0','Pigs in Ghana (FAOSTAT).',ga('pig_herd_head')),
('Herd Change on Year','Ghana','+0.0%;-0.0%;0.0%','Blank for 2006, when the method probably changed.',yoy('Herd','IF(y <> 2006, ')+')'),
('Herd Official','Ghana','#,0','Herd in years with an official figure.',"VAR y = [Report Year]\nRETURN IF(CALCULATE(MAX('Ghana Annual'[herd_flag]), 'Year'[Year] = y) = \"A\", [Herd])"),
('Herd Estimated','Ghana','#,0','Herd in years that are estimated or imputed.',"IF(ISBLANK([Herd Official]), [Herd])"),
('Pigs Slaughtered','Ghana','#,0','Estimated pigs slaughtered.',ga('pigs_slaughtered_head')),
('Pigs Slaughtered Change on Year','Ghana','+0.0%;-0.0%;0.0%','',yoy('Pigs Slaughtered')),
('Pork Output t','Ghana','#,0','Pork produced in Ghana, tonnes.',ga('pork_production_t')),
('Pork Output Change on Year','Ghana','+0.0%;-0.0%;0.0%','',yoy('Pork Output t')),
('Meat per Pig','Ghana','0','Carcass weight, kg per pig (estimate).',ga('carcass_kg_per_animal')),
('Meat per Pig Change on Year','Ghana','+0.0%;-0.0%;0.0%','',yoy('Meat per Pig')),
('Herd 2018 FAOSTAT','Which number is right','#,0','',"CALCULATE([Herd], 'Year'[Year] = 2018)"),
('Herd 2018 Ministry','Which number is right','#,0','Ministry projection.',"CALCULATE(SUM('Ghana Official'[value]), 'Ghana Official'[measure] = \"Pig population\", 'Ghana Official'[source_id] = \"S05\", 'Year'[Year] = 2018)"),
('Herd 2018 Census','Which number is right','#,0','Excludes 4,875 juridical holdings that gave no count.',"CALCULATE(SUM('Ghana Official'[value]), 'Ghana Official'[measure] = \"Pig population\", 'Ghana Official'[source_id] = \"S07\", 'Year'[Year] = 2018)"),
('Pork Imports t','Trade','#,0','Pigmeat imports, tonnes of meat equivalent.',ga('pork_imports_t_meat_equiv')),
('Pork Imports Reliable t','Trade','#,0','Imports without the doubtful 2024 value.',"IF([Report Year] <> 2024, [Pork Imports t])"),
('Pork Imports Doubtful t','Trade','#,0','The 2024 value only; show faded.',"IF([Report Year] = 2024, [Pork Imports t])"),
('Pork Exports t','Trade','#,0','',ga('pork_exports_t_meat_equiv')),
('Import Share','Trade','0.0%','Imports / (production + imports - exports).',"DIVIDE([Pork Imports t], [Pork Output t] + [Pork Imports t] - [Pork Exports t])"),
('Pork Supply per Person kg','Trade','0.00','',ga('pork_supply_kg_per_person')),
('Imports by Product t','Trade','#,0','Ghana imports in product weight; use with Item[item].',at("SUM('Trade Africa'[value]), KEEPFILTERS('Country'[area_code] = 81), 'Trade Africa'[element_code] = 5610, KEEPFILTERS('Item'[item_code] IN {1035, 1036, 1037, 1038, 1039, 1041, 1042})")),
('Import Warning','Trade','','Text for a tooltip or note.',"IF([Report Year] = 2024, \"2024 imports are doubtful: the jump comes from a sausage category that may include other meats.\")"),
('Country Value','Neighbours','#,0.##','Value for one country, chosen with Compare By.',"""VAR y = [Report Year]
VAR k = SELECTEDVALUE('Compare By'[Order], 1)
RETURN
IF(
    HASONEVALUE('Country'[country]),
    SWITCH(
        k,
        1, CALCULATE(SUM('Production'[value]), 'Year'[Year] = y, 'Item'[item_code] = 1034, 'Production'[element_code] = 5111),
        2, CALCULATE(SUM('Production'[value]), 'Year'[Year] = y, 'Item'[item_code] = 1035, 'Production'[element_code] = 5510),
        3, CALCULATE(SUM('Production'[value]), 'Year'[Year] = y, 'Item'[item_code] = 1035, 'Production'[element_code] = 5417),
        4, CALCULATE(SUM('Food Supply Africa'[value]), 'Year'[Year] = y, 'Food Supply Africa'[element_code] = 645)
    )
)"""),
('Africa Rank','Neighbours','0','Rank among African countries.',"""VAR v = [Country Value]
RETURN
IF(
    NOT ISBLANK(v) && SELECTEDVALUE('Country'[is_africa]) = "Yes",
    COUNTROWS(FILTER(CALCULATETABLE(ADDCOLUMNS(VALUES('Country'[country]), "@v", [Country Value]), REMOVEFILTERS('Country'), 'Country'[is_africa] = "Yes"), [@v] > v)) + 1
)"""),
('Ghana Africa Rank','Neighbours','0','',"CALCULATE([Africa Rank], REMOVEFILTERS('Country'), 'Country'[area_code] = 81)"),
('Country Growth since 2010','Neighbours','0.0x','Selected year divided by 2010.',"DIVIDE([Country Value], CALCULATE([Country Value], 'Year'[Year] = 2010))"),
('Country Colour','Neighbours','','Use for conditional formatting.',"IF(SELECTEDVALUE('Country'[area_code]) = 81, \"#C8644F\", \"#CFC6BB\")"),
('Scenario Herd','Scenario','#,0','2023 herd changed by the slider.',f"CALCULATE([Herd], {B}) * (1 + SELECTEDVALUE('Herd Change'[Herd Change], 0))"),
('Scenario Slaughter Share','Scenario','0.0%','79% on the slider means the exact 2023 share.',f"VAR s = SELECTEDVALUE('Slaughter Share'[Slaughter Share], 0.79)\nRETURN IF(ROUND(s, 2) = 0.79, CALCULATE(DIVIDE([Pigs Slaughtered], [Herd]), {B}), s)"),
('Scenario Meat per Pig','Scenario','0.0','44 on the slider means the exact 2023 average (43.7), so the starting point equals 2023 output.',f"VAR m = SELECTEDVALUE('Meat per Pig kg'[Meat per Pig kg], 44)\nRETURN IF(ROUND(m, 1) = 44, CALCULATE(DIVIDE([Pork Output t] * 1000, [Pigs Slaughtered]), {B}), m)"),
('Scenario Pork Output t','Scenario','#,0','Herd x share slaughtered x meat per pig.',"[Scenario Herd] * [Scenario Slaughter Share] * [Scenario Meat per Pig] / 1000"),
('Scenario Extra Pork t','Scenario','+#,0;-#,0;0','Compared with 2023.',f"[Scenario Pork Output t] - CALCULATE([Pork Output t], {B})"),
('Scenario Imports Replaced','Scenario','0%','Extra pork as a share of 2023 imports.',f"DIVIDE([Scenario Extra Pork t], CALCULATE([Pork Imports t], {B}))"),
]
L=["table 'Key Measures'",'']
for n,fo,fm,de,dx in E:
    if de:L.append(f'\t/// {de}')
    L.append(f'\tmeasure {q(n)} =');L+=['\t\t\t'+x for x in dx.split('\n')]
    if fm:L.append(f'\t\tformatString: {fm}')
    L+=[f'\t\tdisplayFolder: {fo}','']
L+=['\tcolumn Blank','\t\tdataType: string','\t\tisHidden','\t\tsummarizeBy: none','\t\tsourceColumn: [Blank]','',"\tpartition 'Key Measures' = calculated",'\t\tmode: import','\t\tsource = ROW("Blank", "")','']
w(sm/'definition/tables/Key Measures.tmdl','\n'.join(L))
R=[]
def rel(a,ac,b,bc):R.append(f"relationship {a.replace(' ','')}_{b}\n\tfromColumn: {q(a)}.{ac}\n\ttoColumn: {q(b)}.{bc}\n")
FA=['Production','Trade Africa','Food Supply Africa','Prices Africa']
for t in FA:rel(t,'area_code','Country','area_code');rel(t,'item_code','Item','item_code')
for t in FA+['Ghana Official','Swine Fever Events']:rel(t,'source_id','Source','source_id')
for t in FA+['Ghana Official','Swine Fever Events','Ghana Annual']:rel(t,'year','Year','Year')
w(sm/'definition/relationships.tmdl','\n'.join(R))
w(sm/'definition/expressions.tmdl',f'/// Folder holding the CSV files. Change this if the project moves.\nexpression DataFolder = "{root/"data"}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n')
w(sm/'definition/database.tmdl','database\n\tcompatibilityLevel: 1567\n')
tabs=list(FILES)+['Year','Herd Change','Slaughter Share','Meat per Pig kg','Compare By','Key Measures']
w(sm/'definition/model.tmdl','model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: en-US\n\nannotation __PBI_TimeIntelligenceEnabled = 0\n\n'+''.join(f'ref table {q(t)}\n' for t in tabs))
w(sm/'definition.pbism',{"version":"4.2","settings":{}})
S='https://developer.microsoft.com/json-schemas/fabric/item/report/'
w(rp/'definition.pbir',{"$schema":S+"definitionProperties/2.0.0/schema.json","version":"4.0","datasetReference":{"byPath":{"path":f"../{N}.SemanticModel"}}})
w(rp/'definition/version.json',{"$schema":S+"definition/versionMetadata/1.0.0/schema.json","version":"2.0.0"})
w(rp/'definition/report.json',{"$schema":S+"definition/report/1.0.0/schema.json","layoutOptimization":"None","themeCollection":{}})
P=[('welcome','Welcome'),('herd',"Ghana's herd"),('plate','Pork on the plate'),('neighbours','Ghana and its neighbours'),('scenario','What would it take?')]
w(rp/'definition/pages/pages.json',{"$schema":S+"definition/pagesMetadata/1.0.0/schema.json","pageOrder":[p for p,_ in P],"activePageName":"welcome"})
for p,d in P:w(rp/f'definition/pages/{p}/page.json',{"$schema":S+"definition/page/1.0.0/schema.json","name":p,"displayName":d,"displayOption":"FitToPage","height":720,"width":1280})
w(dash/f'{N}.pbip',{"version":"1.0","artifacts":[{"report":{"path":f"{N}.Report"}}],"settings":{"enableAutoRecovery":True}})
print('written',len(tabs),'tables',len(E),'measures',len(R),'relationships')
