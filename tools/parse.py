import re, json
from datetime import date, datetime
lines=open('doc.txt',encoding='utf-8-sig').read().splitlines()
M='January|February|March|April|May|June|July|August|September|October|November|December'
MN={m:i+1 for i,m in enumerate(M.split('|'))}
D1=re.compile(r'^(?:(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day,? )?('+M+r') (\d{1,2})(?:st|nd|rd|th)?[,.]? (\d{4})\.?$')
D2=re.compile(r'^(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?$')
MONTHONLY=re.compile(r'^('+M+r') \d{4}$')
URL=re.compile(r'https?://\S+')
# non-bullet lines: classify manually
LABELS={'Farmers / beef','Public health','GOP midterms',"Trump’s 100th Day in Office","Trump’s One Year in Office"}
CONT_PREFIX=('Qatar / UAE:','Palantir:','#1.','#2.','Because of this','Because Norway')
entries=[]; cur=None; last=None; segment=0; prevdate=None; skipped=[]
def clean(s):
    s=s.replace('\u200b','').replace('\u00a0',' ')
    return re.sub(r'\s+',' ',s).strip()
for i,raw in enumerate(lines):
    s=clean(raw)
    if not s: continue
    if s.startswith('Welcome to my tracker'):
        segment=1; prevdate=None; skipped.append(s[:80]); continue
    if s.startswith('*') and (D1.match(clean(s.lstrip('*'))) or D2.match(clean(s.lstrip('*')))): s=clean(s.lstrip('*'))
    if s=='*': continue
    m=D1.match(s); m2=D2.match(s)
    if m or m2:
        if m: d=date(int(m.group(3)),MN[m.group(1)],int(m.group(2)))
        else:
            y=m2.group(3); y=int(y) if y else cur.year
            if y<100: y+=2000
            d=date(y,int(m2.group(1)),int(m2.group(2)))
        if segment==1 and prevdate and (prevdate-d).days>200:
            d2=d.replace(year=d.year+1)
            print('year-fix',s,'->',d2); d=d2
        cur=d; prevdate=d; last=None; continue
    if MONTHONLY.match(s): skipped.append(s); continue
    if s in LABELS: skipped.append(s); continue
    bullet=s.startswith('*')
    text=clean(s.lstrip('*')) if bullet else s
    urls=URL.findall(text)
    rest=clean(URL.sub('',text))
    if urls and not rest:
        if last is not None:
            last['sources']+= [u.rstrip('.,)') for u in urls]
        else: print('orphan url',i,urls)
        continue
    if not bullet and last is not None and (text.startswith(CONT_PREFIX) or last['text'].endswith(':')):
        last['text']+=' '+rest; last['sources']+=[u.rstrip('.,)') for u in urls]; continue
    e={'date':cur.isoformat(),'text':rest,'sources':[u.rstrip('.,)') for u in urls],'line':i+1}
    if not bullet: print('non-bullet entry',i+1,rest[:90])
    entries.append(e); last=e
seen={}
out=[]
for e in entries:
    k=e['text'].lower()
    if k in seen and abs((date.fromisoformat(e['date'])-date.fromisoformat(seen[k]['date'])).days)<=3:
        print('dedupe',e['date'],k[:60]); seen[k]['sources']+=e['sources']; continue
    seen[k]=e; out.append(e)
entries=out
print(len(entries)); print('skipped',skipped)
json.dump(entries,open('raw.json','w'),ensure_ascii=False,indent=0)
