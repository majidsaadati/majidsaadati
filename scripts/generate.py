#!/usr/bin/env python3
"""Generate GitHub profile SVGs using only Python's standard library.
No external image services. Only aggregate approved metrics are published.
"""
import argparse
import datetime as dt
import html
import json
import math
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
USER = 'majidsaadati'
PROJECTS = [('AirBattery', 'Rust'), ('borj', 'HTML'), ('dapp', 'HTML'), ('massenger---typescript', 'TypeScript')]
DARK = dict(bg='#0b1423', panel='#111f32', panel2='#152943', line='#29425f', text='#eef5ff', muted='#a5b8cf', accent='#72cbff', accent2='#a7a5ff', low='#1c3049', grid='#263a54')
LIGHT = dict(bg='#f2f7fc', panel='#ffffff', panel2='#e6f0fa', line='#c7d7e8', text='#102842', muted='#4b637d', accent='#075e9b', accent2='#6554ba', low='#dce7f1', grid='#d1dfed')


def esc(s): return html.escape(str(s), quote=True)
def fmt(n): return '—' if n is None else f'{n:,}'
def short(s, n): return s if len(s) <= n else s[:n-1] + '…'
def text(x,y,s,size=18,color='#fff',weight=400,anchor='start',extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}" {extra}>{esc(s)}</text>'
def rect(x,y,w,h,fill,stroke='none',r=14,extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" {extra}/>'
def line(x1,y1,x2,y2,c,extra=''):
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{c}" fill="none" {extra}/>'
def svg(w,h,body,label,defs=''):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}"><title>{esc(label)}</title><defs>{defs}</defs><g font-family="Arial, Helvetica, sans-serif">{body}</g></svg>\n'''
def panel(p,w,h):
    return rect(1,1,w-2,h-2,p['bg'],p['line'],18)
def heading(p,idx,title,sub):
    return text(27,30,idx,12,p['accent'],700,extra='letter-spacing="2"')+text(27,59,title,26,p['text'],700)+text(27,81,sub,14,p['muted'])

def pixel_cat(p, x=735,y=116,active=None):
    # Draw a native SVG sprite; no GIF, script, font or network dependency.
    s=f'<g transform="translate({x} {y})"><g shape-rendering="crispEdges">'
    s+=rect(0,68,108,5,p['line'],r=0)
    palette={'o':'#33485e','b':'#98b5d4','w':'#e5edf7','e':'#14283d','p':'#e697b6','a':p['accent']}
    rows=['..oo....oo..','..obo..obo..','..obboobbo..','..obbbbbbo..','.obbbbbbbbo.','.obebbbebbo.','.obwbpbwbo..','..obbbbbbo..','...obbbbo...','..obbbbbbo..','..obbbbbbo..','..oobbbboo..','..oo....oo..']
    for j,row in enumerate(rows):
        for i,k in enumerate(row):
            if k in palette: s+=rect(i*5,j*5,5,5,palette[k],r=0)
    s+='<g class="tail">'+rect(60,48,15,5,'#33485e',r=0)+rect(70,38,5,15,'#33485e',r=0)+rect(75,33,5,10,'#98b5d4',r=0)+rect(80,28,5,10,'#33485e',r=0)+'</g>'
    s+='</g>'
    # Real daily contribution status only when the calendar is available.
    label='CAT MODE' if active is None else ('ACTIVE TODAY' if active else 'CAT AT REST')
    s+=text(37,89,label,9,p['accent'],700,'middle',extra='letter-spacing="1"')+'</g>'
    return s


def header(p,active=None):
    w,h=900,250
    defs=f'''<linearGradient id="base" x2="1" y2="1"><stop stop-color="{p['bg']}"/><stop offset="1" stop-color="{p['panel2']}"/></linearGradient>
    <radialGradient id="glow"><stop stop-color="{p['accent']}" stop-opacity=".23"/><stop offset="1" stop-color="{p['accent']}" stop-opacity="0"/></radialGradient>
    <pattern id="mesh" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="{p['line']}" stroke-opacity=".35"/></pattern>
    <clipPath id="clip"><rect x="1" y="1" width="898" height="248" rx="18"/></clipPath>
    <style>.orb{{animation: drift 9s ease-in-out infinite alternate}}.tail{{transform-origin:60px 50px;animation:swish 1.8s steps(3) infinite alternate}}.pulse{{animation:pulse 3s ease-in-out infinite}}@keyframes drift{{to{{transform:translate(-110px,22px)}}}}@keyframes swish{{to{{transform:rotate(12deg)}}}}@keyframes pulse{{50%{{opacity:.3}}}}@media(prefers-reduced-motion:reduce){{.orb,.tail,.pulse{{animation:none}}}}</style>'''
    b=rect(1,1,898,248,'url(#base)',p['line'],18)+'<g clip-path="url(#clip)">'+rect(1,1,898,248,'url(#mesh)',r=18)+'<ellipse class="orb" cx="760" cy="90" rx="245" ry="220" fill="url(#glow)"/>'
    # restrained geometric connection motif
    for x,y,xx,yy in [(630,0,700,70),(700,70,850,70),(850,70,900,20),(700,70,670,105),(670,105,670,170),(900,180,850,130),(850,130,850,70)]:
        b+=line(x,y,xx,yy,p['line'], 'stroke-width="1.5"')+f'<circle cx="{xx}" cy="{yy}" r="3" fill="{p["accent"]}" opacity=".55"/>'
    b+='</g>'+rect(28,24,176,26,p['panel2'],p['line'],13)+f'<circle class="pulse" cx="43" cy="37" r="4" fill="{p["accent"]}"/>'+text(55,41,'ENGINEERING PORTFOLIO',10,p['accent'],700,extra='letter-spacing="1"')
    b+=text(32,112,'Majid Saadati.',54,p['text'],700)+text(34,146,'Full-Stack Developer at KIFPOOL.ME',23,p['accent'],500)
    b+=line(34,166,614,166,p['line'])+text(34,191,'BACKEND ENGINEERING   /   BLOCKCHAIN   /   FINTECH',13,p['muted'],700,extra='letter-spacing="1"')+text(34,219,'Mashhad, Iran  •  Reliability by design',15,p['muted'])
    b+=pixel_cat(p,748,121,active)
    return svg(w,h,b,'Majid Saadati — Full-Stack Developer, backend engineering, blockchain and FinTech',defs)


def stack(p):
    b=panel(p,900,290)+heading(p,'01 / STACK','Engineering toolkit','Languages, frameworks, data systems and delivery')
    groups=[('LANGUAGES & FRONTEND',['TypeScript','JavaScript','React','Vue.js','HTML','CSS']),('BACKEND & DATA',['NestJS','Node.js','PostgreSQL','MongoDB','Redis']),('INFRASTRUCTURE',['Docker','Git','GitHub','REST APIs'])]
    for j,(label,items) in enumerate(groups):
        y=105+j*55
        b+=text(27,y+19,label,12,p['muted'],700)
        x=225
        for name in items:
            ww=max(67, len(name)*8.4+24)
            b+=rect(x,y,ww,34,p['panel2'],p['line'],9)+text(x+ww/2,y+22,name,15,p['text'],600,'middle')
            x+=ww+8
    return svg(900,290,b,'Technology stack: TypeScript, JavaScript, React, Vue.js, HTML, CSS, NestJS, Node.js, PostgreSQL, MongoDB, Redis, Docker, Git, GitHub, REST APIs')


def architecture(p):
    b=panel(p,900,330)+heading(p,'02 / SYSTEMS','Engineering focus','Conceptual skill map — not a company infrastructure diagram')
    nodes=[(30,111,250,78,'01  /  EXPERIENCE','React · Vue.js','Dashboards & admin tools'),(325,111,250,78,'02  /  SERVICE LAYER','NestJS · Node.js','REST APIs & automation'),(620,111,250,78,'03  /  INTEGRATIONS','Blockchain · FinTech','Swap & aggregator integrations'),(325,221,250,78,'04  /  DATA LAYER','PostgreSQL · MongoDB','Redis · synchronization'),(620,221,250,78,'05  /  DELIVERY','Docker · Git','Reliability & maintainability')]
    for a in [(280,150,325,150),(575,150,620,150),(450,189,450,221),(745,189,745,221),(575,260,620,260)]:
        b+=line(*a,p['accent'], 'stroke-width="2" stroke-opacity=".55"')
    for x,y,w,h,k,t,s in nodes:
        b+=rect(x,y,w,h,p['panel'],p['line'],12)+text(x+13,y+20,k,10,p['accent'],700,extra='letter-spacing="1"')+text(x+13,y+43,t,18,p['text'],700)+text(x+13,y+63,s,13,p['muted'])
    b+=text(30,246,'DESIGN GOALS',11,p['accent'],700,extra='letter-spacing="1"')+text(30,270,'Reliable. Scalable.',17,p['text'],700)+text(30,291,'Maintainable by design.',13,p['muted'])
    return svg(900,330,b,'Conceptual architecture skill diagram: frontend, backend, blockchain, database and delivery')


def timeline(p):
    b=panel(p,900,242)+heading(p,'03 / JOURNEY','Professional timeline','KIFPOOL.ME  /  Mashhad, Iran')
    b+=line(45,115,45,213,p['line'],'stroke-width="2"')
    for y,k,t,s in [(123,'JAN 2025 — PRESENT','Full-Stack Developer','Production services, blockchain integrations, swap infrastructure'),(190,'APR 2024 — AUG 2025','Support Specialist','Part-time · customer and operational support')]:
        b+=f'<circle cx="45" cy="{y}" r="6" fill="{p["accent"]}"/>'+text(64,y-9,k,12,p['accent'],700)+text(64,y+12,t,19,p['text'],700)+text(64,y+33,s,15,p['muted'])
    return svg(900,242,b,'KIFPOOL.ME professional timeline: Full-Stack Developer since January 2025; Support Specialist April 2024 to August 2025')


def project(p,name,lang,meta):
    b=panel(p,440,108)+rect(15,15,5,78,p['accent'],r=2)
    b+=text(32,33,short(name,31),21,p['text'],700)+text(32,57,lang+'  /  Public repository',14,p['muted'])
    star=meta.get('stars') if meta else None
    if star is not None: b+=text(32,82,'Stars: '+fmt(star),13,p['accent'],700)
    else: b+=text(32,82,'View repository on GitHub',13,p['accent'],700)
    b+=text(409,34,'↗',24,p['accent'],700,'end')
    return svg(440,108,b,f'{name} — {lang} public GitHub repository')


def analytics(p,d):
    b=panel(p,900,300)+heading(p,'05 / TELEMETRY','Developer analytics','GitHub activity and WakaTime — distinct measurement sources')
    cal=d.get('calendar'); scan=d.get('scan'); waka=d.get('waka')
    coverage='Awaiting first scan' if scan is None else (f"{scan['repos']} repositories • {scan['branches']} branches"+(' • partial' if scan['partial'] else ''))
    tiles=[('CONTRIBUTIONS / 1Y',fmt(cal['total'] if cal else None),'GitHub contribution calendar'),('ALL-BRANCH COMMITS',fmt(scan['commits'] if scan else None),coverage),('CODING TIME / 7D',waka['total'] if waka else '—','WakaTime tracked coding activity'),('DAILY CODING AVG / 7D',waka['average'] if waka else '—','WakaTime tracked coding activity')]
    for i,(label,val,note) in enumerate(tiles):
        x=26+(i%2)*429;y=101+(i//2)*80
        b+=rect(x,y,419,72,p['panel'],p['line'],11)+text(x+14,y+16,label,10,p['accent'],700,extra='letter-spacing=".7"')+text(x+14,y+42,val,26,p['text'],700)+text(x+14,y+60,short(note,55),12,p['muted'])
    status='First live update pending' if not d.get('updated') else 'Last run: '+d['updated']+' UTC'
    b+=text(27,282,status,12,p['muted'])
    if scan and scan.get('partial'): b+=text(873,282,'Partial commit coverage',12,p['accent'],700,'end')
    return svg(900,300,b,'Developer analytics: '+ '; '.join(f'{a}: {v}' for a,v,n in tiles))


def landscape(p,d):
    cal=d.get('calendar')
    b=panel(p,900,285)+heading(p,'06 / ACTIVITY','Contribution landscape','GitHub contribution calendar / last 12 months')
    if not cal:
        b+=rect(27,102,846,150,p['panel'],p['line'],12)
        for j in range(7):
            for i in range(53):
                x=38+i*14.5+j*3.2;y=180-j*10+i*.36
                b+=f'<path d="M{x:.1f} {y:.1f}h10l4 -5h-10z" fill="{p["low"]}" stroke="{p["line"]}" stroke-width=".5"/>'
        b+=rect(265,153,370,50,p['bg'],p['line'],9)+text(450,183,'Awaiting authorized calendar data',16,p['text'],600,'middle')
        b+=text(27,272,'No activity values have been fabricated.',12,p['muted'])
        return svg(900,285,b,'Contribution calendar data pending')
    weeks=cal['weeks']; maximum=max([day['contributionCount'] for week in weeks for day in week['contributionDays']]+[1])
    # Each day is a genuine calendar value. Log height preserves readability for large outliers.
    for j in range(6,-1,-1):
        for i,week in enumerate(weeks):
            day=next((v for v in week['contributionDays'] if v['weekday']==j),None)
            if day is None: continue
            n=day['contributionCount']; x=36+i*14.5+j*3.2;y=193-j*7+i*.36
            hh=1 if n==0 else 6+35*math.log1p(n)/math.log1p(maximum)
            c=p['low'] if n==0 else p['accent'] if n>=maximum*.5 else p['accent2'] if n>=maximum*.2 else '#3d84bc'
            b+=f'<g><title>{esc(day["date"])}: {n} contributions</title><path d="M{x:.1f} {y:.1f}l10 0 4 -5 -10 0z" fill="{p["line"]}"/><path d="M{x:.1f} {y:.1f}v{-hh:.1f}h10v{hh:.1f}z" fill="{c}" opacity=".75"/><path d="M{x+10:.1f} {y:.1f}l4 -5v{-hh:.1f}l-4 5z" fill="{c}" opacity=".45"/><path d="M{x:.1f} {y-hh:.1f}h10l4 -5h-10z" fill="{c}"/></g>'
    b+=text(27,247,f'{fmt(cal["total"])} contributions in this calendar',18,p['text'],700)+text(27,270,'Each column = one day • logarithmic height • GitHub calendar rules apply',12,p['muted'])
    return svg(900,285,b,f'3D contribution calendar: {cal["total"]} contributions')


class ApiError(Exception): pass
class GitHub:
    def __init__(self, token): self.token=token; self.requests=0
    def get(self,path,params=None,payload=None):
        self.requests+=1
        if self.requests>3500: raise ApiError('Request budget exhausted')
        url='https://api.github.com'+path
        if params: url+='?'+urllib.parse.urlencode(params)
        headers={'Accept':'application/vnd.github+json','User-Agent':'midnight-glass-profile','X-GitHub-Api-Version':'2022-11-28'}
        if self.token: headers['Authorization']='Bearer '+self.token
        if payload: headers['Content-Type']='application/json'
        req=urllib.request.Request(url,headers=headers,data=json.dumps(payload).encode() if payload else None)
        try:
            with urllib.request.urlopen(req,timeout=40) as res:
                return json.load(res),res.headers
        except urllib.error.HTTPError as ex: raise ApiError(f'GitHub HTTP {ex.code}') from None
        except (OSError,ValueError): raise ApiError('GitHub request failed') from None
    def pages(self,path,**params):
        for page in range(1,10001):
            data,headers=self.get(path,dict(params,per_page=100,page=page))
            if not isinstance(data,list): raise ApiError('Unexpected response')
            yield from data
            if 'rel="next"' not in headers.get('Link',''): return
        raise ApiError('Pagination limit')


def collect():
    d={'calendar':None,'scan':None,'waka':None,'projects':{},'updated':dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M')}
    # GITHUB_TOKEN often cannot access user-level GraphQL. A separate read-only PAT is optional.
    api=GitHub(os.environ.get('PROFILE_READ_TOKEN') or os.environ.get('GITHUB_TOKEN'))
    try:
        query='''query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionCount}}}}}}'''
        response,_=api.get('/graphql',payload={'query':query,'variables':{'login':USER}})
        if response.get('errors'): raise ApiError('Calendar permission unavailable')
        calendar=response['data']['user']['contributionsCollection']['contributionCalendar']
        d['calendar']={'total':calendar['totalContributions'],'weeks':calendar['weeks']}
    except (ApiError,KeyError,TypeError): print('Calendar unavailable; displaying explicit unavailable state.')
    # Default: own public repositories. Opt-in additional repositories through secret list.
    names=set(); partial=False
    try:
        for repo in api.pages('/users/'+USER+'/repos',type='owner',sort='full_name'):
            if not repo['private']: names.add(repo['full_name'])
    except (ApiError,KeyError): partial=True
    extra=os.environ.get('PROFILE_EXTRA_REPOS','')
    for name in re.split(r'[\s,]+',extra.strip()):
        if re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',name): names.add(name)
    # No private repository names, commit messages, branch names, or SHAs are written to output files.
    shas=set(); repos_done=0; branches_done=0
    for name in sorted(names):
        if api.requests>=3400: partial=True; break
        try:
            path='/repos/'+name
            branches=list(api.pages(path+'/branches'))
            tips={}
            for branch in branches: tips.setdefault(branch['commit']['sha'],0); tips[branch['commit']['sha']]+=1
            for tip,n in tips.items():
                for commit in api.pages(path+'/commits',sha=tip,author=USER):
                    # Server filters by GitHub author identity; SHA dedup across all branches/repos.
                    shas.add(commit['sha'])
                branches_done+=n
            repos_done+=1
        except (ApiError,KeyError,TypeError): partial=True
    if repos_done or branches_done or not partial:
        d['scan']={'commits':len(shas),'repos':repos_done,'branches':branches_done,'partial':partial}
    if partial: print('Commit scan incomplete; totals labeled partial.')
    # Public project metadata only. Never fetch or expose private project details.
    for name,lang in PROJECTS:
        try:
            meta,_=api.get('/repos/'+USER+'/'+name)
            if not meta.get('private'): d['projects'][name]={'stars':meta['stargazers_count'],'language':meta.get('language') or lang}
        except (ApiError,KeyError): pass
    key=os.environ.get('WAKATIME_ACCESS_TOKEN','')
    if key:
        req=urllib.request.Request('https://wakatime.com/api/v1/users/current/stats/last_7_days',headers={'Authorization':'Bearer '+key,'User-Agent':'midnight-glass-profile'})
        try:
            with urllib.request.urlopen(req,timeout=40) as res: stats=json.load(res)['data']
            if stats.get('is_up_to_date',True) and isinstance(stats.get('human_readable_total'),str) and isinstance(stats.get('human_readable_daily_average'),str):
                d['waka']={'total':short(stats['human_readable_total'],27),'average':short(stats['human_readable_daily_average'],27)}
            else: print('WakaTime statistics not ready.')
        except (OSError,ValueError,KeyError,TypeError): print('WakaTime unavailable; check read_stats token and tracked activity.')
    return d


def generate(d):
    ASSETS.mkdir(exist_ok=True)
    active=None
    if d.get('calendar'):
        today=dt.datetime.now(dt.timezone.utc).date().isoformat()
        for week in d['calendar']['weeks']:
            for day in week['contributionDays']:
                if day['date']==today: active=bool(day['contributionCount'])
    for mode,p in [('dark',DARK),('light',LIGHT)]:
        files={'header':header(p,active),'stack':stack(p),'architecture':architecture(p),'timeline':timeline(p),'analytics':analytics(p,d),'landscape':landscape(p,d)}
        for name,lang in PROJECTS:
            meta=d.get('projects',{}).get(name,{})
            files['project-'+name]=project(p,name,meta.get('language',lang),meta)
        for name,value in files.items(): (ASSETS/f'{name}-{mode}.svg').write_text(value,encoding='utf-8')

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--offline',action='store_true',help='Render honest pending-data assets without network calls'); args=parser.parse_args()
    generate({} if args.offline else collect())
