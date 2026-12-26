"""Retrospective analysis only. No scoring endpoint or individual predictions exported."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score,average_precision_score,brier_score_loss,confusion_matrix
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.inspection import permutation_importance
from sklearn.pipeline import make_pipeline
from sklearn.compose import ColumnTransformer

def prep(year):
    d=pd.read_pickle(f'{year}.pkl')
    assert set(d.action_taken)=={'1','2','3'}
    d['y']=d.action_taken.eq('3').astype(int)
    d['rev']=pd.to_numeric(d.income,errors='coerce')
    d['usd']=pd.to_numeric(d.loan_amount,errors='coerce')
    d['mult']=d.usd/d.rev.where(d.rev.gt(0))/1000
    d['revenu']=pd.cut(d.rev.where(d.rev.gt(0)),[0,50,80,120,200,np.inf],labels=['≤ 50','50–80','80–120','120–200','> 200']).astype('string').fillna('Inconnu ou non positif')
    d['montant']=pd.cut(d.usd/1000,[0,150,250,400,600,np.inf],labels=['≤ 150','150–250','250–400','400–600','> 600'])
    d['ratio']=pd.cut(d.mult,[0,2,3,4,5,np.inf],labels=['≤ 2','2–3','3–4','4–5','> 5'])
    return d

a,b=map(prep,[2024,2025])
r={}
for yr,d in zip(['2024','2025'],[a,b]):
    r[yr]=dict(n=len(d),refus=int(d.y.sum()),bad_income=int((~d.rev.gt(0)).sum()),bad_amount=int((~d.usd.gt(0)).sum()),income=float(d.rev[d.rev>0].median()),amount=float(d.usd.median()))
def groups(col,frame=b):
    g=frame.groupby(col,observed=True).y.agg(['size','sum','mean'])
    return {str(k):[int(n),int(v),round(p,6)] for k,(n,v,p) in g.iterrows() if n>=100}
for col in ['revenu','montant','ratio','applicant_age','loan_type','derived_sex','derived_race','derived_ethnicity','derived_dwelling_category']:
    r[col]=groups(col)
r['motifs']={str(k):int(n) for k,n in b.loc[b.y==1,'denial_reason_1'].value_counts().items()}
r['segments']={str(k):groups('ratio',part) for k,part in b.groupby('revenu',observed=True)}
# No protected attributes, post-decision fields, denial reasons or missingness markers.
def usable(d):return d[d.rev.gt(0)&d.usd.gt(0)].copy()
a,b=map(usable,[a,b])
cols=['rev','usd','mult','loan_type','derived_dwelling_category']
def features(d):
    x=d[cols].copy()
    x[['rev','usd','mult']]=np.log1p(x[['rev','usd','mult']])
    return x
x,z=map(features,[a,b])
y,v=a.y,b.y
r['sample']=[len(x),len(z),int(v.sum())]
def model(m):
    return make_pipeline(ColumnTransformer([('num',StandardScaler(),cols[:3]),('cat',OneHotEncoder(handle_unknown='ignore',sparse_output=False),cols[3:])]),m)
def metrics(p):
    return [float(roc_auc_score(v,p)),float(average_precision_score(v,p)),float(brier_score_loss(v,p))]
r['models']={'Référence':metrics(np.full(len(z),y.mean()))}
lr=model(LogisticRegression(max_iter=400)).fit(x,y)
r['models']['Logistique']=metrics(lr.predict_proba(z)[:,1])
def tree():return model(HistGradientBoostingClassifier(max_iter=120,learning_rate=.08,max_leaf_nodes=20,l2_regularization=2,random_state=42))
xt,xc,yt,yc=train_test_split(x,y,test_size=.2,stratify=y,random_state=42)
threshold=float(np.quantile(tree().fit(xt,yt).predict_proba(xc)[:,1],.90))
m=tree().fit(x,y)
p=m.predict_proba(z)[:,1]
r['models']['Boosting']=metrics(p)
r['threshold']=threshold
r['matrix']=confusion_matrix(v,p>=threshold).tolist()
b['score']=p
b['flag']=p>=threshold
r['cal']=[[len(g),float(g.score.mean()),float(g.y.mean())] for _,g in b.groupby(pd.qcut(p,10,duplicates='drop'),observed=True)]
r['audit']={}
for col in ['derived_sex','derived_ethnicity','derived_race']:
    r['audit'][col]={}
    for k,g in b.groupby(col):
        if len(g)<1000 or g.y.sum()<100 or (1-g.y).sum()<100:continue
        r['audit'][col][k]=[len(g),float(g.y.mean()),float(g.score.mean()),float(g.loc[g.y==0,'flag'].mean()),float((~g.loc[g.y==1,'flag']).mean())]
assert sum(map(sum,r['matrix']))==len(b)
Path('results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False))
print(r['models'])
