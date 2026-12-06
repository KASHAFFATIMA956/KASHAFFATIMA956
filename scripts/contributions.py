"""Build self-hosted SVGs from GitHub's public contribution calendar."""
import json, os, urllib.request
from pathlib import Path
from datetime import date, timedelta
from html import escape
ROOT=Path(__file__).resolve().parents[1]
USER='KASHAFFATIMA956'
COLORS=['#26322e','#214e3d','#2d7958','#4ca879','#3ddc97']

def fetch():
    query='''query($login:String!){ user(login:$login){ contributionsCollection { totalCommitContributions totalIssueContributions totalPullRequestContributions totalPullRequestReviewContributions totalRepositoriesWithContributedCommits contributionCalendar { totalContributions weeks { contributionDays { date contributionCount contributionLevel weekday } } } } } }'''
    req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':query,'variables':{'login':USER}}).encode(),headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json','User-Agent':'profile-refresh'})
    with urllib.request.urlopen(req,timeout=40) as response: payload=json.load(response)
    if payload.get('errors'): raise RuntimeError(str(payload['errors']))
    return payload['data']['user']['contributionsCollection']

def frame(height,title):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}">',f'<rect x="1" y="1" width="898" height="{height-2}" rx="14" fill="#161b22" stroke="#424a59"/>',f'<g font-family="system-ui,sans-serif"><text x="25" y="33" font-size="18" font-weight="600" fill="#3ddc97">{escape(title)}</text>']
def txt(x,y,s,size=12,color='#f0f6fc',weight='400'):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}">{escape(str(s))}</text>'
def save(name,items):
    (ROOT/'assets'/name).write_text('\n'.join(items+['</g></svg>']))
def render(data):
    cal=data['contributionCalendar']; weeks=cal['weeks']; days=sorted([d for w in weeks for d in w['contributionDays']],key=lambda d:d['date']); counts={date.fromisoformat(d['date']):d['contributionCount'] for d in days}
    current=longest=run=0; prev=None
    for day,n in sorted(counts.items()):
        run=(run+1 if prev and day-prev==timedelta(days=1) else 1) if n else 0; longest=max(longest,run); prev=day
    if counts:
        end=max(counts)
        if not counts[end]: end-=timedelta(days=1)
        while counts.get(end,0)>0: current+=1;end-=timedelta(days=1)
    levels={'NONE':0,'FIRST_QUARTILE':1,'SECOND_QUARTILE':2,'THIRD_QUARTILE':3,'FOURTH_QUARTILE':4}
    def grid(y0):
        out=[]; coords=[]; step=min(15,795/max(1,len(weeks))); lastmonth=''
        for i,w in enumerate(weeks):
            for d in w['contributionDays']:
                x=62+i*step;y=y0+d['weekday']*15
                out.append(f'<rect x="{x:.2f}" y="{y}" width="{step-3:.2f}" height="12" rx="2" fill="{COLORS[levels[d["contributionLevel"]]]}"><title>{escape(d["date"])}: {d["contributionCount"]} contributions</title></rect>')
                coords.append((x+(step-3)/2,y+6))
            if w['contributionDays']:
                m=date.fromisoformat(w['contributionDays'][0]['date']).strftime('%b')
                if m!=lastmonth:out.append(txt(62+i*step,y0-8,m,10,'#a8b3c1'));lastmonth=m
        for y,l in [(1,'Mon'),(3,'Wed'),(5,'Fri')]:out.append(txt(24,y0+y*15+10,l,10,'#a8b3c1'))
        return out,step
    a=frame(365,'Contribution activity · rolling year')
    for i,(l,v) in enumerate([('Contributions',cal['totalContributions']),('Current streak (days)',current),('Longest streak (days)',longest)]):
        x=25+i*289;a+= [f'<rect x="{x}" y="49" width="270" height="66" rx="8" fill="#222936"/>',txt(x+14,78,v,23,'#3ddc97','600'),txt(x+14,101,l)]
    g,step=grid(148);a+=g
    a.append(txt(25,272,'Contribution breakdown · same rolling-year window',13,'#3ddc97','600'))
    for i,(l,k) in enumerate([('Commits','totalCommitContributions'),('Pull requests','totalPullRequestContributions'),('Issues','totalIssueContributions'),('Reviews','totalPullRequestReviewContributions')]):
        x=25+i*216;a += [txt(x,302,data[k],20,'#3ddc97','600'),txt(x,323,l)]
    a.append(txt(25,348,'Publicly visible contribution data · GitHub GraphQL',11,'#a8b3c1'))
    save('contributions.svg',a)
    s=frame(185,'Contribution trail');g,step=grid(58);s+=g
    # A smooth serpentine animation on the real contribution grid, not fabricated activity.
    if weeks:
        points=[]
        for i in range(len(weeks)):
            x=62+i*step+(step-3)/2; ys=range(7) if i%2==0 else range(6,-1,-1)
            points.extend((x,58+y*15+6) for y in ys)
        path='M'+' L'.join(f'{x:.2f},{y:.2f}' for x,y in points)
        for i in range(8):
            s.append(f'<circle r="{4.5-i*.32:.2f}" fill="#a5b4fc" opacity="{1-i*.09:.2f}"><animateMotion path="{path}" dur="45s" begin="-{i*.10:.2f}s" repeatCount="indefinite"/></circle>')
    s.append(txt(25,174,'Animated trail across your actual contribution calendar',10,'#a8b3c1'));save('snake.svg',s)
if __name__=='__main__': render(fetch())
