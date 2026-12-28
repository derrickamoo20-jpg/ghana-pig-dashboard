"""Draw the dashboard's original artwork: animated welcome scene (SVG) and rich page backgrounds (SVG, rendered to PNG with Edge).
Usage: python -I scripts/make_artwork.py <project folder> <empty temp folder>"""
import sys,pathlib,subprocess
root=pathlib.Path(sys.argv[1]).resolve();tmp=pathlib.Path(sys.argv[2]).resolve();out=root/'artwork';out.mkdir(exist_ok=True)
W,H,SB=1456,819,184   # page size and side menu width
INK,PLUM,CLAY,GREEN,AMBER,CREAM='#33261F','#3A1626','#B84A32','#1E5038','#C27C0E','#FBF4E9'
PINK=('#F6BBA4','#E08E78','#BC614F','#F7C9B8');BLACK=('#6B544B','#44332D','#271C18','#94776B');SPOT=('#FBD3BE','#EDA88F','#CB7860','#FBDCCB')
_n=[0]
def lg(i,stops,x2=0,y2=1,x1=0,y1=0):return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'+''.join(f'<stop offset="{o}" stop-color="{c}"'+(f' stop-opacity="{a[0]}"' if a else '')+'/>' for o,c,*a in stops)+'</linearGradient>'
def rg(i,stops):return f'<radialGradient id="{i}">'+''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o,c,a in stops)+'</radialGradient>'
def pig(x,y,s,c,cls='',flip=False):
    """x,y is where the feet touch the ground (left edge); faces left unless flipped"""
    _n[0]+=1;g=f'pg{_n[0]}';hi,mid,dk,sn=c;y-=256*s
    f=f'translate({x+400*s if flip else x},{y}) scale({-s if flip else s},{s})'
    return f'''<g transform="{f}"><defs>{lg(g,[(0,hi),(.55,mid),(1,dk)])}</defs><ellipse cx="205" cy="256" rx="172" ry="12" fill="#1B0F0A" opacity=".3"/><g class="{cls}">
<path class="tail" d="M346 118q28-6 24-26t-20-8q-10 12 8 18t30-10" fill="none" stroke="{dk}" stroke-width="8" stroke-linecap="round"/>
<g fill="{dk}"><rect x="150" y="180" width="32" height="74" rx="11"/><rect x="288" y="180" width="32" height="74" rx="11"/></g>
<path d="M66 130C66 72 130 46 212 46C304 46 352 84 352 142C352 200 300 218 212 218C122 218 66 192 66 130Z" fill="url(#{g})"/>
<path d="M150 62C200 48 290 52 326 96C280 70 210 66 150 62Z" fill="#fff" opacity=".35"/>
<g fill="{mid}"><rect x="112" y="180" width="34" height="76" rx="11"/><rect x="250" y="180" width="34" height="76" rx="11"/></g>
<g fill="#271C18"><path d="M112 242h34v4q0 10-10 10h-14q-10 0-10-10z"/><path d="M250 242h34v4q0 10-10 10h-14q-10 0-10-10z"/><path d="M155 246h27q0 9-9 9h-10q-8 0-8-9z"/><path d="M293 246h27q0 9-9 9h-10q-8 0-8-9z"/></g>
<path d="M30 122C32 82 62 62 98 64C140 66 158 98 154 132C150 168 120 184 88 180C52 176 28 156 30 122Z" fill="url(#{g})"/>
<path d="M130 150q-10 28-40 30q32 4 50-14t18-34q-14 4-28 18z" fill="{dk}" opacity=".45"/><ellipse cx="92" cy="146" rx="15" ry="10" fill="#E8604C" opacity=".35"/>
<ellipse cx="38" cy="136" rx="21" ry="25" fill="{sn}"/><ellipse cx="32" cy="130" rx="4" ry="6.500" fill="#271C18" opacity=".8"/><ellipse cx="44" cy="131" rx="4" ry="6.500" fill="#271C18" opacity=".8"/>
<path d="M52 163q14 10 30 1" fill="none" stroke="#271C18" stroke-width="4" stroke-linecap="round" opacity=".75"/>
<circle cx="78" cy="106" r="8.500" fill="#271C18"/><circle cx="75" cy="103" r="3" fill="#fff"/>
<path class="ear" d="M96 74C112 44 146 40 158 52C156 82 138 108 112 108C100 102 94 90 96 74Z" fill="{dk}"/><path d="M106 76C118 58 138 52 148 57C146 76 132 94 116 97C108 92 104 86 106 76Z" fill="{mid}" opacity=".8"/></g></g>'''
def tree(x,y,s,leafA='#2F7A4F',leafB='#7CBF6A',trunk='#4A2C22'):
    _n[0]+=1;g=f'tr{_n[0]}'
    L=((-100,-152,44,22),(-62,-216,46,24),(-2,-240,52,26),(74,-208,48,24),(108,-146,42,21))
    return f'''<g transform="translate({x},{y}) scale({s})"><defs>{lg(g,[(0,leafB),(1,leafA)])}</defs><path fill="{trunk}" d="M-30 0C-18 -50 -20 -90 -28 -130C-50 -144 -74 -150 -98 -144C-74 -162 -44 -158 -24 -146C-28 -174 -42 -194 -60 -208C-32 -200 -14 -180 -6 -156C0 -180 2 -202 -4 -230C12 -208 16 -180 14 -154C28 -178 48 -194 74 -198C56 -180 42 -162 34 -138C56 -152 82 -152 104 -140C78 -140 54 -132 36 -118C30 -80 34 -40 50 0Z"/><path fill="#F6B65C" opacity=".25" d="M36 -118C30 -80 34 -40 50 0H34C22 -40 20 -80 26 -118Z"/>'''+''.join(f'<ellipse cx="{a}" cy="{b}" rx="{c}" ry="{d}" fill="url(#{g})"/><ellipse cx="{a-6}" cy="{b-9}" rx="{c*.6:.0f}" ry="{d*.38:.0f}" fill="#E9F3B0" opacity=".4"/>' for a,b,c,d in L)+'</g>'
def hut(x,y,s):return f'<g transform="translate({x},{y}) scale({s})"><rect x="-48" y="-66" width="96" height="66" fill="#B9663F"/><rect x="16" y="-66" width="32" height="66" fill="#8E4630"/><path d="M-68 -60L0 -120L68 -60Z" fill="#E0AC4F"/><path d="M0 -120L68 -60H20Z" fill="#B57F2E"/><path d="M-46 -68L0 -110L46 -68M-22 -64L0 -98L22 -64" fill="none" stroke="#8A5A1E" stroke-width="3"/><path d="M-14 0v-34a14 14 0 0 1 28 0v34z" fill="#2A1712"/><path d="M-42 -42l8-6l8 6l-8 6zM26 -42l8-6l8 6l-8 6z" fill="{CREAM}"/></g>'
def grass(x,y,s=1,c='#174A33'):return f'<path transform="translate({x},{y}) scale({s})" d="M-3 0q-3-18-12-26q12 6 14 18q1-20 8-32q0 16-3 32q6-12 15-16q-9 10-12 24z" fill="{c}"/>'
def flower(x,y,c):return f'<g transform="translate({x},{y})"><path d="M0 0v-14" stroke="#174A33" stroke-width="2"/><circle cy="-16" r="4.500" fill="{c}"/><circle cy="-16" r="1.800" fill="#FFF3C4"/></g>'
def birds(x,y,s=1):return f'<path transform="translate({x},{y}) scale({s})" d="M0 0q8-9 15 0q7-9 15 0M44 -16q6-7 12 0q6-7 12 0M50 14q5-6 10 0q5-6 10 0" fill="none" stroke="#3A1626" stroke-width="2.500" stroke-linecap="round" opacity=".7"/>'
def cloud(x,y,s,c,o=.8):return f'<g class="{c}"><path transform="translate({x},{y}) scale({s})" d="M20 50a22 22 0 0 1 6-43a34 34 0 0 1 62-2a24 24 0 0 1 42 12a17 17 0 0 1 4 33z" fill="#FFE9CF" opacity="{o}"/></g>'
def rays(cx,cy,r,n=18,o=.10):
    import math
    return '<g fill="#FFE2A8" opacity="%s">'%o+''.join('<path d="M%d %dL%.0f %.0fL%.0f %.0fZ"/>'%(cx,cy,cx+r*math.cos(a-.07),cy+r*math.sin(a-.07),cx+r*math.cos(a+.07),cy+r*math.sin(a+.07)) for a in[i*2*math.pi/n for i in range(n)])+'</g>'
def kente(x,y,length,h,vertical=False):
    o=[f'<rect width="{length}" height="{h}" fill="#E39A22"/>'];p=80
    for i in range(length//p+1):
        a=i*p;o.append(f'<rect x="{a}" width="24" height="{h}" fill="{GREEN}"/><rect x="{a+8}" width="8" height="{h}" fill="#F2B24D"/><path d="M{a+34} {h/2}l9-{h/2}l9 {h/2}l-9 {h/2}z" fill="{PLUM}"/><rect x="{a+60}" width="12" height="{h}" fill="{CLAY}"/>')
    _n[0]+=1;c=f'k{_n[0]}'
    return f'<g transform="translate({x+(h if vertical else 0)},{y}){" rotate(90)" if vertical else ""}"><clipPath id="{c}"><rect width="{length}" height="{h}"/></clipPath><g clip-path="url(#{c})">{"".join(o)}</g></g>'
SHADOW='<filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="5" stdDeviation="7" flood-color="#5A1F14" flood-opacity=".28"/></filter>'
# ---------- welcome
css='''.sun{animation:rise 2.6s ease-out both}.c1{animation:drift 4.6s ease-out both}.c2{animation:drift2 4.6s ease-out both}
.tail{transform-box:fill-box;transform-origin:0 100%;animation:wag .6s ease-in-out 6 alternate}.ear{transform-box:fill-box;transform-origin:0 20%;animation:flick .5s ease-in-out 1.2s 4 alternate}
.hop{animation:hop .5s ease-in-out .8s 4 alternate}.hop2{animation:hop .45s ease-in-out 1.5s 4 alternate}
@keyframes rise{from{transform:translateY(130px)}to{transform:none}}@keyframes drift{from{transform:translateX(-70px)}to{transform:none}}@keyframes drift2{from{transform:translateX(60px)}to{transform:none}}
@keyframes wag{from{transform:rotate(-10deg)}to{transform:rotate(12deg)}}@keyframes flick{from{transform:none}to{transform:rotate(10deg)}}@keyframes hop{from{transform:none}to{transform:translateY(-22px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}'''
HILLS=lg('h1',[(0,'#E6BDA2'),(1,'#D9A587')])+lg('h2',[(0,'#F1D3A2'),(1,'#E4BD8C')])+lg('h3',[(0,'#D5DFB2'),(1,'#B7CD9B')])+lg('h4',[(0,'#AACBA0'),(1,'#83B188')])
welcome=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><style>{css}</style><defs>
{lg('sky',[(0,'#FBF7F0'),(.45,'#FBF3E4'),(1,'#FBE3BC')],x2=1,y2=.75)}{HILLS}{rg('glow',[(0,'#FFF1B8',.95),(.35,'#FFC65E',.55),(1,'#FF9A3C',0)])}{lg('sun',[(0,'#FFF0B0'),(1,'#FFB43C')])}{lg('bar',[(0,'#F6EFE3'),(1,'#EFE4D2')])}</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/><g class="sun">{rays(1060,290,1900,22,.22)}<circle cx="1060" cy="290" r="250" fill="url(#glow)" opacity=".55"/><circle cx="1060" cy="290" r="98" fill="url(#sun)"/></g>
{cloud(800,92,1.1,'c1',.55)}{cloud(1240,80,.9,'c2',.7)}{cloud(640,210,.6,'c1',.3)}{birds(880,240,1.1)}{birds(1190,190,.8)}
<path d="M380 600C560 470 700 430 860 452C1010 400 1120 420 1240 396C1330 380 1400 396 {W} 384V640H380Z" fill="url(#h1)" opacity=".9"/>
<path d="M200 620C480 520 700 500 900 500C1100 480 1300 470 {W} 452V660H200Z" fill="url(#h2)"/>
<path d="M0 610C240 540 480 560 720 522C960 484 1220 520 {W} 496V{H}H0Z" fill="url(#h3)"/>
{tree(1282,522,1.25)}{hut(846,520,1.05)}{tree(728,528,.36)}
<path d="M0 672C300 604 600 630 860 604C1100 580 1300 594 {W} 578V{H}H0Z" fill="url(#h4)"/>
{grass(90,676,1.1)}{grass(330,650,1.2)}{grass(560,654,.9)}{grass(1408,640,1.2)}{flower(210,668,'#F2B24D')}{flower(236,672,'#E8604C')}{flower(470,652,'#F2B24D')}{flower(640,664,'#E8604C')}{flower(1380,668,'#F2B24D')}
{pig(910,692,1.02,PINK,'sow')}{pig(760,690,.44,BLACK,'hop')}{pig(1268,694,.42,SPOT,'hop2',True)}
<rect y="708" width="{W}" height="{H-708}" fill="url(#bar)"/>{kente(0,698,W,12)}</svg>'''
(out/'welcome.svg').write_text(welcome,encoding='utf-8')
# ---------- page backgrounds
ICON={'welcome':'M3 11L12 3l9 8M6 9v11h12V9','herd':'M3 19h4v-7H3zM10 19h4V8h-4zM17 19h4V4h-4z','plate':'M12 4a8 8 0 1 0 .01 0M12 8a4 4 0 1 0 .01 0','neighbours':'M12 3a9 9 0 1 0 .01 0M3 12h18M12 3c-5 5-5 13 0 18M12 3c5 5 5 13 0 18','scenario':'M4 7h16M4 12h16M4 17h16M8 5v4M15 10v4M10 15v4','about':'M12 3a9 9 0 1 0 .01 0M12 11v6M12 7v.5'}
def frame(page,panels):
    # panels: x,y,w,h in the page's content coordinates, kind
    # calm on purpose: the figures carry the colour contrast, the page stays pale
    G={'clay':CLAY,'green':GREEN,'amber':AMBER,'plum':'#74304A'}
    defs='<filter id="sh" x="-5%" y="-5%" width="110%" height="115%"><feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#5A3A20" flood-opacity=".12"/></filter>'+lg('side',[(0,'#43202F'),(1,'#2A141E')])+f'<clipPath id="sc"><rect width="{SB}" height="{H}"/></clipPath>'
    o=[f'<rect width="{W}" height="{H}" fill="#F8F5F0"/>']
    o.append(f'<path d="M{SB} 772C460 742 760 768 1000 748C1200 734 1340 750 {W} 740V{H}H{SB}Z" fill="#F1EADB"/><path d="M{SB} 796C460 776 800 794 1060 780C1240 772 1360 782 {W} 776V{H}H{SB}Z" fill="#E6E7D3"/><g opacity=".5">')
    gy=808
    if page=='herd':o+=[pig(300+i*118,gy-(i%2)*3,.21+.02*(i%3),(PINK,SPOT,BLACK)[i%3]) for i in range(8)]
    elif page=='plate':
        o+=[pig(330,gy,.24,PINK),pig(470,gy,.2,BLACK)]
        bx=1010;o.append(f'<ellipse cx="{bx}" cy="806" rx="66" ry="6" fill="#1B0F0A" opacity=".3"/><path d="M{bx-52} 764h104q-4 40-40 42h-24q-36-2-40-42z" fill="#8E3322"/><path d="M{bx-52} 764h104l-2 9h-100z" fill="#F2B24D"/><ellipse cx="{bx}" cy="764" rx="52" ry="9" fill="#5A2418"/><g fill="#E08E78"><circle cx="{bx-20}" cy="760" r="8"/><circle cx="{bx+2}" cy="757" r="9"/><circle cx="{bx+23}" cy="760" r="8"/></g><path d="M{bx-16} 746q-6-7 0-13M{bx+2} 744q-6-7 0-13M{bx+20} 746q-6-7 0-13" fill="none" stroke="#FFF3DC" stroke-width="3" stroke-linecap="round" opacity=".9"/>')
        o+=[pig(1130,gy,.23,SPOT,flip=True)]
    elif page=='neighbours':o+=[pig(300,gy,.25,PINK),pig(560,gy,.22,BLACK),pig(800,gy,.24,SPOT),pig(1060,gy,.23,BLACK,flip=True)]
    elif page=='scenario':o+=[pig(x,gy,s,PINK) for x,s in((300,.13),(420,.17),(570,.21),(750,.25),(960,.29))]
    else:o+=[pig(420,gy,.26,PINK),pig(980,gy,.2,SPOT,flip=True),pig(1070,gy,.17,BLACK,flip=True)]
    o.append('</g>')
    # panels: always white, with a slim colour bar on the key ones
    for x,y,w,h,k in panels:
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#FFFFFF" stroke="#E9E1D5" filter="url(#sh)"/>')
        if k!='white':o.append(f'<path d="M{x+5} {y}h-1a4 4 0 0 0-4 4v{h-8}a4 4 0 0 0 4 4h1z" fill="{G[k]}"/>')
    # side menu
    o.append(f'<g clip-path="url(#sc)"><rect width="{SB}" height="{H}" fill="url(#side)"/><path d="M0 772C60 746 120 768 {SB} 746V{H}H0Z" fill="#54303F"/></g>')
    o.append(kente(SB-4,0,H,4,True)+f'<g transform="translate(-4,0)">{pig(22,78,.2,PINK)}</g>')
    o.append(f'<g font-family="Georgia,serif" fill="#FFF3DC" font-weight="700"><text x="100" y="47" font-size="16">The Pig</text><text x="100" y="67" font-size="16">Picture</text></g><rect x="16" y="98" width="144" height="2" rx="1" fill="#F2B24D" opacity=".7"/>')
    for i,(n,d) in enumerate(ICON.items()):
        y=118+i*50
        if n==page:o.append(f'<rect x="10" y="{y}" width="158" height="42" rx="12" fill="#A8432C"/>')
        o.append(f'<path transform="translate(18,{y+11}) scale(.84)" d="{d}" fill="none" stroke="#FFF3DC" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{defs}</defs>{"".join(o)}</svg>'
def P(x,y,w,h,k='white'):return(x+SB-4,y+15,w+8,h+5,k)   # box around a visual, from the original page layout
row=[P(24+312*i,92,296,84,k) for i,k in enumerate(('clay','plum','green','amber'))]
def side(k):return[P(24,188,820,316),P(24,512,820,192),P(860,188,396,316),P(860,512,396,192,k)]
frames={'frame_herd':row+side('plum')+[P(740,4,516,76)],
 'frame_plate':[P(24+312*i,92,296,84,k) for i,k in enumerate(('green','amber','plum','clay'))]+side('plum')+[P(740,4,516,76)],
 'frame_neighbours':[P(826,4,430,76),P(24,92,680,84),P(720,92,260,84,'clay'),P(996,92,260,84,'plum'),P(24,188,400,516),P(440,188,400,516),P(856,188,400,276),P(856,472,400,232)],
 'frame_scenario':[P(24,92,360,328),P(24,428,360,104),P(24,540,360,164,'plum'),P(400,92,280,120,'green'),P(696,92,272,120,'clay'),P(984,92,272,120,'amber'),P(400,224,540,196),P(956,224,300,196),P(400,432,856,272)],
 'frame_about':[P(24,92,400,612),P(440,92,400,612),P(856,92,400,612,'plum')]}
for n,p in frames.items():(out/f'{n}.svg').write_text(frame(n[6:],p),encoding='utf-8')
edge=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe';ps=[]
for n in[*frames,'welcome']:
    ps.append(subprocess.Popen([edge,'--headless=new','--disable-gpu','--no-first-run',f'--user-data-dir={tmp/n}','--hide-scrollbars','--force-device-scale-factor=1.5',f'--window-size={W},{H}','--virtual-time-budget=6000',f'--screenshot={(tmp if n=="welcome" else out)/(n+".png")}',(out/f'{n}.svg').as_uri()],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
    if len(ps)%3==0:[q.wait(30) for q in ps]
[q.wait(30) for q in ps]
for f in sorted(out.glob('*.png')):print(f.name,f.stat().st_size)
