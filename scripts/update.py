import json, os, urllib.request, urllib.parse, re, html
from collections import Counter
from pathlib import Path
from datetime import datetime, timezone
root=Path(__file__).resolve().parents[1]
user='KASHAFFATIMA956'
def get(path):
    headers={'Accept':'application/vnd.github+json','User-Agent':'profile-readme-refresh'}
    if os.environ.get('GH_TOKEN'): headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
    with urllib.request.urlopen(urllib.request.Request('https://api.github.com'+path,headers=headers),timeout=30) as res: return json.load(res)
profile=get('/users/'+user)
repos=[]
for page in range(1, 101):
    batch=get(f'/users/{user}/repos?type=owner&per_page=100&sort=updated&page={page}')
    repos.extend(batch)
    if len(batch)<100: break
else: raise RuntimeError('Repository pagination limit exceeded')
public=[r for r in repos if not r['private'] and not r['fork'] and r['name'].lower()!=user.lower()]
selected={'firesi-si-powered-microgravity-fire-research-space-mission-safety','ai-based-silent-tracker-for-chronic-person','fake-ai-news-detection-system','cli-weather-application'}
def clean(s):
    s=' '.join(s.split()); return re.sub(r'([\\`*_{}\[\]()<>#+.!|~])',r'\\\1',s)
cards=[]
for r in public:
    if r['name'].lower() in selected: continue
    name=html.escape(r['name']); desc=html.escape(' '.join((r.get('description') or 'Public project').split())[:160]); lang=html.escape(r.get('language') or 'Repository')
    url='https://github.com/'+user+'/'+urllib.parse.quote(r['name'],safe='')
    cards.append(f'<td width="50%" valign="top"><h4><a href="{url}">{name}</a></h4><p>{desc}</p><sub>{lang}</sub></td>')
lines=['<table>'] if cards else []
for i in range(0,len(cards),2): lines.append('<tr>'+''.join(cards[i:i+2])+('<td></td>' if i+1==len(cards) else '')+'</tr>')
if cards: lines.append('</table>')
lines += ['',f'[Browse all repositories](https://github.com/{user}?tab=repositories)']
readme=root/'README.md'; original=readme.read_text(); new,n=re.subn(r'(?<=<!-- AUTO_PROJECTS_START -->\n).*?(?=\n<!-- AUTO_PROJECTS_END -->)',lambda m:'\n'.join(lines),original,flags=re.S)
if n!=1: raise RuntimeError('Missing or duplicated project markers')
# Language shares are based on actual public, non-fork repo source bytes, not proficiency.
langs=Counter()
for r in public: langs.update(get('/repos/'+user+'/'+urllib.parse.quote(r['name'],safe='')+'/languages'))
esc=html.escape
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="325" viewBox="0 0 900 325">','<rect width="900" height="325" rx="14" fill="#161b22"/>','<g font-family="system-ui,sans-serif">','<text x="28" y="34" fill="#3ddc97" font-size="18" font-weight="600">Public GitHub overview</text>']
for i,(label,value) in enumerate([('Public repositories',profile['public_repos']),('Stars on own projects',sum(r['stargazers_count'] for r in public)),('Followers',profile['followers']),('Following',profile['following'])]):
    x=28+i*216; svg.extend([f'<rect x="{x}" y="51" width="196" height="80" rx="8" fill="#222936"/>',f'<text x="{x+14}" y="86" fill="#e9f3eb" font-size="27" font-weight="600">{value}</text>',f'<text x="{x+14}" y="110" fill="#c9d1d9" font-size="12">{label}</text>'])
svg.append('<text x="28" y="165" fill="#3ddc97" font-size="17" font-weight="600">Repository languages by source bytes</text>')
total=sum(langs.values()); colors=['#3ddc97','#65a8bb','#c6ad79','#a8a2d1','#d69685','#8ca39b']; top=langs.most_common(5); rest=total-sum(v for _,v in top)
if rest: top.append(('Other',rest))
if total:
    x=28
    for i,(label,v) in enumerate(top):
        w=844*v/total; svg.append(f'<rect x="{x:.2f}" y="184" width="{w:.2f}" height="11" fill="{colors[i]}"/>'); x+=w
        lx=28+(i%3)*281; ly=224+(i//3)*27; svg.extend([f'<circle cx="{lx+5}" cy="{ly-4}" r="5" fill="{colors[i]}"/>',f'<text x="{lx+17}" y="{ly}" font-size="13" fill="#f0f6fc">{esc(label)} · {100*v/total:.1f}%</text>'])
else: svg.append('<text x="28" y="210" fill="#f0f6fc" font-size="14">No language data available.</text>')
svg.append(f'<text x="28" y="300" font-size="12" fill="#a8b3c1">Updated {datetime.now(timezone.utc):%Y-%m-%d} UTC · own public non-fork projects for stars and languages</text></g></svg>')
readme.write_text(new); (root/'assets/activity.svg').write_text('\n'.join(svg))
