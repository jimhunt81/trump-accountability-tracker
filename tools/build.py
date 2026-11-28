import json,re,collections
from urllib.parse import urlparse
from rules import classify,TAG2H,HEADINGS
from classify import assign
from typos import TYPOS,fix
for k in ['loding','posinting','endoring']: TYPOS.pop(k,None)
CODES={}
pre={'C':'Corruption','A':'Abuse of Power','I':'Immigration and ICE','D':'DOGE','B':'Cruelty and Bigotry','E':'Epstein Files and Sexual Predators','W':'War, National Security, and Foreign Policy','T':'Truth and Fitness','G':'Government Dysfunction'}
for h,ts in HEADINGS:
    p=[k for k,v in pre.items() if v==h][0]
    for i,t in enumerate(ts): CODES[f'{p}{i+1}']=t
raw=json.load(open('raw.json'))
ov={}
for l in open('overrides.txt'):
    l=l.strip()
    if not l: continue
    i,c=l.split(':'); ov[int(i)]=c.split(',')
TEXTFIX={
 'a man who was murdered by George Floyd':'the man who murdered George Floyd',
}
OUTLETS={'reuters.com':'Reuters','axios.com':'Axios','npr.org':'NPR','nytimes.com':'NYT','apnews.com':'AP','thehill.com':'The Hill','thedailybeast.com':'Daily Beast','yahoo.com':'Yahoo News','archive.is':'Archive','archive.ph':'Archive','notus.org':'NOTUS','nbcnews.com':'NBC News','azmirror.com':'Arizona Mirror','washingtonpost.com':'WaPo','wsj.com':'WSJ','bbc.com':'BBC','propublica.org':'ProPublica','wired.com':'Wired','economist.com':'The Economist','punchbowl.news':'Punchbowl'}
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
out=[];notes=[];flag=[]
for i,x in enumerate(raw):
    if x['text'].startswith('Welcome to my tracker') or (i in ov and ov[i]==['SKIP']): continue
    t=fix(x['text'])
    for a,b in TEXTFIX.items(): t=t.replace(a,b)
    if t.startswith('Defending Women from Gender Ideology'): t='Executive Order: '+t
    h,tags,conf,sc=assign(x['text'])
    method='auto'
    if i in ov:
        tags=[CODES[c] for c in ov[i]]; h=TAG2H[tags[0]]; method='reviewed'
    else:
        # close-call check
        hs=collections.defaultdict(int)
        for tg,s in sc.items(): hs[TAG2H[tg]]=max(hs[TAG2H[tg]],s)
        others=sorted([v for k,v in hs.items() if k!=h],reverse=True)
        if conf!='high' or (others and others[0]>=hs[h]-1):
            notes.append((i,x['date'],h,tags,t))
    tags=list(dict.fromkeys(tags))[:3]
    srcs=[]
    for u in dict.fromkeys(x['sources']):
        d=urlparse(u).netloc.lower().removeprefix('www.')
        srcs.append({'url':u,'outlet':OUTLETS.get(d,d)})
    out.append({'date':x['date'],'text':t,'heading':h,'tags':tags,'sources':srcs,'_m':method})
out.sort(key=lambda e:(e['date']),reverse=True)
# stable ids: date + index within day (doc order)
byday=collections.defaultdict(list)
for e in sorted(out,key=lambda e:e['date']): pass
cnt=collections.Counter()
final=[]
for e in out:
    cnt[e['date']]+=1
for d in sorted(cnt,reverse=True): pass
seen=collections.Counter()
for e in out:
    seen[e['date']]+=1
    e2={'id':f"{e['date']}-{seen[e['date']]:02d}",**{k:v for k,v in e.items() if k!='_m'}}
    final.append(e2)
meta={'title':'The Trump Accountability Tracker','lastUpdated':'2026-11-27','headings':[{'name':h,'slug':slug(h),'tags':ts} for h,ts in HEADINGS]}
open('../entries.json','w').write('{\n"meta": '+json.dumps(meta,ensure_ascii=False)+',\n"entries": [\n'+',\n'.join(json.dumps(e,ensure_ascii=False) for e in final)+'\n]\n}\n')
hc=collections.Counter(e['heading'] for e in final)
print(len(final),final[-1]['date'],final[0]['date']);print(hc)
print('with sources',sum(1 for e in final if e['sources']))
print('reviewed',sum(1 for e in out if e['_m']=='reviewed'),'lowconf notes',len(notes))
with open('../CLASSIFICATION_NOTES.md','w') as f:
    f.write('# Classification notes\n\nEvery entry has one primary heading and 1-3 topic tags, stored in `entries.json`.\n\n')
    f.write(f'- Total entries: {len(final)}\n- Hand-reviewed (entries the keyword rules could not place confidently): {sum(1 for e in out if e["_m"]=="reviewed")}\n- Auto-classified by keyword rules: {sum(1 for e in out if e["_m"]=="auto")}\n- Low-confidence auto classifications listed below (a different heading scored about as high): {len(notes)}\n\n')
    f.write('Things worth a look by James:\n\n- 2026 January dates in the archive tab were typed as 2025 (e.g. "January 3, 2025" after December 31, 2025); they were moved to 2026.\n- One entry states as fact an unverified personal claim about Natalie Harp; it is kept as written but you may want to soften or remove it.\n- Non-entry notes (the "Welcome to my tracker" notes and short sub-headings like "Farmers / beef", "Public health", "GOP midterms", "Trump\'s 100th Day in Office", "Trump\'s One Year in Office") were skipped.\n- Bare URL lines were attached as sources to the entry right above them.\n\n')
    f.write('## Low-confidence classifications\n\n| Date | Assigned heading | Tags | Entry |\n|---|---|---|---|\n')
    for i,d,h,tags,t in sorted(notes,key=lambda n:n[1],reverse=True):
        f.write(f"| {d} | {h} | {', '.join(tags)} | {t.replace('|','/')[:200]} |\n")
