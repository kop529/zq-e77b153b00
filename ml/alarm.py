"""เลือกระยะเผื่อของการเตือนจากปี 2565 แล้วทดสอบกับปี 2568"""
import pandas as pd,numpy as np
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
h=pd.read_csv('clean/river_hourly.csv',parse_dates=['time']).set_index('time'); h=h.reindex(pd.date_range(h.index.min(),h.index.max(),freq='1h'))
X=pd.concat({f'l{k}':h.DO.shift(k)-h.DO for k in range(1,26)},axis=1); X['DO_now']=h.DO
yr=X.index.year; ok=X.notna().all(axis=1); C=list(X)
fut=pd.concat([h.DO.shift(-k) for k in range(1,7)],axis=1); full=fut.notna().all(axis=1); mn=fut.min(axis=1)
def fit(last):
    P=[]
    for H in range(1,7):
        y=h.DO.shift(-H); m=ok&y.notna()&(yr<=last); mo=make_pipeline(StandardScaler(),RidgeCV(np.logspace(-1,4,12))).fit(X.loc[m,C],(y-X.DO_now)[m]); P.append(pd.Series(X.DO_now[ok]+mo.predict(X.loc[ok,C]),X.index[ok]))
    return pd.concat(P,axis=1).min(axis=1).reindex(X.index)
yes=pd.concat([h.DO.shift(k) for k in range(18,24)],axis=1).min(axis=1)
def sc(p,Y,m): 
    q=ok&full&(yr==Y)&(X.DO_now>=3); t=mn[q]<3; a=p[q]<3+m; tp=(a&t).sum(); return t.sum(),tp/t.sum(),tp/max(a.sum(),1),a.mean()
p1=fit(2021); p2=fit(2023)
for m in np.arange(0,.65,.1): print(round(m,1),'| 2565 ML จับได้/เตือนแล้วจริง/สัดส่วนเวลาที่เตือน',[round(float(v),2) for v in sc(p1,2022,m)],'เมื่อวาน',[round(float(v),2) for v in sc(yes,2022,m)],'| 2568 ML',[round(float(v),2) for v in sc(p2,2025,m)],'เมื่อวาน',[round(float(v),2) for v in sc(yes,2025,m)])
