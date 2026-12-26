"""Download national public LAR snapshots, filter and sample without using the target."""
import pandas as pd,numpy as np,zipfile,hashlib,subprocess,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
cols='activity_year action_taken loan_purpose occupancy_type lien_status loan_type income loan_amount loan_term derived_dwelling_category derived_race derived_ethnicity derived_sex applicant_age debt_to_income_ratio denial_reason_1'.split()
def run(y):
    name=f'{y}.zip'
    url=f'https://files.ffiec.cfpb.gov/static-data/snapshot/{y}/{y}_public_lar_csv.zip'
    subprocess.run(['curl','-fsSL','--retry','3','-o',name,url],check=True)
    with open(name,'rb') as src: digest=hashlib.file_digest(src,'sha256').hexdigest()
    print(y,digest,flush=True)
    total=0
    counts=pd.Series(dtype=int)
    keep=[]
    rng=np.random.default_rng(y)
    with zipfile.ZipFile(name) as z:
        with z.open(max(z.infolist(),key=lambda i:i.file_size)) as src:
            for d in pd.read_csv(src,dtype=str,usecols=cols,chunksize=150000,keep_default_na=False):
                assert d.activity_year.eq(str(y)).all()
                total+=len(d)
                b=d[(d.loan_purpose=='1')&(d.occupancy_type=='1')&(d.lien_status=='1')]
                counts=counts.add(b.action_taken.value_counts(),fill_value=0)
                c=b[b.action_taken.isin(['1','2','3'])]
                keep.append(c[rng.random(len(c))<.08])
                if total%1500000==0:print(y,total,flush=True)
    t=pd.concat(keep,ignore_index=True)
    assert len(t)>10000
    t.to_pickle(f'{y}.pkl')
    Path(f'{y}.json').write_text(json.dumps(dict(url=url,sha256=digest,total=total,actions=counts.astype(int).to_dict(),sample=len(t)),indent=2))
    print(y,total,len(t),flush=True)
with ThreadPoolExecutor(2) as pool:list(pool.map(run,[2024,2025]))
