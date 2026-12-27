import re, json, hashlib
from pathlib import Path
from collections import Counter
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score,accuracy_score
from sklearn.pipeline import make_pipeline
from threadpoolctl import threadpool_limits
from fetch import download

def clean(text):
    text=re.sub(r'https?://\S+|www\.\S+|\S+@\S+|\w*xx\w*|\w*\d\w*',' ',text.lower())
    return ' '.join(re.findall('[a-z]{2,}',text))

def split(rows):
    seen=set()
    parts=[[],[],[]]
    for date,label,text in sorted(rows,key=lambda r:r[0]):
        t=clean(text)
        if len(t.split())<10 or t in seen:
            continue
        seen.add(t)
        parts[int(date>'2023-04-30')+int(date>'2023-05-31')].append((t,label))
    return parts

def wilson(k,n):
    if not n:
        return None
    p=k/n
    a=1.96**2
    h=1.96*np.sqrt(n*p*(1-p)+a/4)
    return [(k+a/2+s*h)/(n+a) for s in (-1,1)]

def stats(y,p,mask):
    n=int(mask.sum())
    k=int(((y==p)&mask).sum())
    return dict(n=n,wrong=n-k,coverage=n/len(y),precision=k/n if n else None,interval=wilson(k,n))

def curve(y,p,s):
    return [dict(t=i/100,**stats(y,p,s>=i/100)) for i in [0,*range(35,100,5)]]

def choose(points):
    return max((r for r in points if r['n']>=100 and r['precision']>=.90),key=lambda r:r['n'],default={'t':1.01})['t']

def run():
    rows=download()
    train,val,test=split(rows)
    raw=len(rows)
    del rows
    print("Splits",len(train),len(val),len(test),flush=True)
    x,y=zip(*train)
    model=make_pipeline(TfidfVectorizer(min_df=5,max_features=40000,sublinear_tf=True,ngram_range=(1,2)),
                        LogisticRegression(C=4,max_iter=500,class_weight='balanced',tol=1e-5))
    with threadpool_limits(1):
        model.fit(x,y)
    def predict(part):
        texts,truth=zip(*part)
        probs=model.predict_proba(texts)
        return np.array(truth),model.classes_[probs.argmax(1)],probs.max(1)
    validation=curve(*predict(val))
    t=choose(validation)
    truth,p,s=predict(test)
    labels=sorted(set(y)|set(truth)|{v for _,v in val})
    def score(pred):
        return dict(macro=f1_score(truth,pred,labels=labels,average='macro',zero_division=0),
                    accuracy=accuracy_score(truth,pred))
    groups={}
    for c in labels:
        actual=truth==c
        groups[c]=dict(total=int(actual.sum()),hits=int((actual&(p==c)).sum()),
                       auto=stats(truth,p,(p==c)&(s>=t)),sent=int((actual&(s>=t)).sum()))
    errors=Counter((a,b) for a,b in zip(truth,p) if a!=b)
    result=dict(raw=raw,sizes=list(map(len,[train,val,test])),labels=labels,
        digest=hashlib.sha256(json.dumps([train,val,test]).encode()).hexdigest(),
        baseline=score([Counter(y).most_common(1)[0][0]]*len(test)),model=score(p),
        validation=validation,threshold=t,test=curve(truth,p,s),selected=stats(truth,p,s>=t),
        groups=groups,errors=[[a,b,n] for (a,b),n in errors.most_common()])
    Path('metrics.json').write_text(json.dumps(result,indent=2))
    from report import render
    render(result)
    return result
if __name__=='__main__':
    r=run()
    print(r['sizes'],r['baseline'],r['model'],r['threshold'],r['selected'])
