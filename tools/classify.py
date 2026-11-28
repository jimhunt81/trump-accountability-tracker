import json,random,collections,re
from rules import classify,TAG2H,HEADINGS
from typos import fix
e=json.load(open('raw.json'))
def assign(text):
    sc=classify(text)
    if not sc: return 'Government Dysfunction',['Administration drama and dysfunction'],'none',sc
    hs=collections.defaultdict(float)
    for t,s in sc.items(): hs[TAG2H[t]]+=s
    # rank tags by score then heading total
    ranked=sorted(sc,key=lambda t:(-sc[t],-hs[TAG2H[t]]))
    top=ranked[0]; h=TAG2H[top]
    tags=[top]+[t for t in ranked[1:] if sc[t]>=sc[top]-2][:2]
    conf='high'
    hr=sorted(hs.values(),reverse=True)
    second=[t for t in ranked[1:] if TAG2H[t]!=h]
    if sc[top]<5: conf='low'
    elif second and sc[second[0]]>=sc[top]: conf='medium'
    return h,tags,conf,sc
if __name__=='__main__':
    out=[];cnt=collections.Counter();cc=collections.Counter()
    for x in e:
        h,tags,conf,sc=assign(x['text'])
        cnt[h]+=1;cc[conf]+=1
        out.append(dict(x,heading=h,tags=tags,conf=conf))
    print(cnt);print(cc)
    json.dump(out,open('classified.json','w'),ensure_ascii=False)
    random.seed(1)
    for x in random.sample(out,40): print(x['conf'][0],'|',x['heading'][:12],'|',x['tags'],'|',x['text'][:130])
