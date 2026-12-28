"""ทำไมเลือก feature นี้: เทรน 2563-64 วัดด้วยปี 2565 ทายออกซิเจนอีก 6 ชม. ด้วย Ridge (ทุกชุดใช้แถวเดียวกัน)"""
import pandas as pd,numpy as np
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
h=pd.read_csv('clean/river_hourly.csv',parse_dates=['time']).set_index('time'); h=h.reindex(pd.date_range(h.index.min(),h.index.max(),freq='1h'))
w=pd.read_csv('clean/wx_bpk_hourly.csv',parse_dates=['time']).set_index('time').reindex(h.index); D=h.DO; E=np.log10(h.EC)
lag=lambda v,n,K:pd.concat({f'{n}{k}':v.shift(k)-v for k in range(1,K+1)}|{n:v},axis=1)
L=lag(D,'D',25); EC=lag(E,'E',25); T=lag(h.Temp,'T',25)
R=pd.DataFrame({'r1':w.precipitation.rolling(24).sum(),'r3':w.precipitation.rolling(72).sum(),'r7':w.precipitation.rolling(168).sum()})
W=pd.DataFrame({'wind':w.wind_speed_10m.rolling(6).mean()}); SU=pd.DataFrame({'sun':w.shortwave_radiation.rolling(24).mean()}); A=pd.DataFrame({'air':w.temperature_2m})
y=D.shift(-6); m=pd.concat([L,EC,T,R,W,SU,A,y],axis=1).notna().all(axis=1); yr=h.index.year; a=m&(yr<=2021); b=m&(yr==2022)
c=lambda K:L[['D']+[f'D{k}' for k in range(1,K+1)]]
sets={'DO ตอนนี้อย่างเดียว':c(0),'ย้อน 3 ชม.':c(3),'ย้อน 6 ชม.':c(6),'ย้อน 12 ชม.':c(12),'ย้อน 18 ชม.':c(18),'ย้อน 25 ชม.':L}
for n,x in (('ความเค็ม(EC)',EC),('อุณหภูมิน้ำ',T),('ฝน',R),('ลม',W),('แดด',SU),('อุณหภูมิอากาศ',A)): sets['25 ชม. + '+n]=pd.concat([L,x],axis=1)
sets['DO ตอนนี้ + อย่างอื่นทั้งหมด']=pd.concat([EC,T,R,W,SU,A],axis=1)
err={'เดาว่าคงเดิม':(D-y).abs()[b]}
for n,Z in sets.items(): err[n]=(D[b]+make_pipeline(StandardScaler(),RidgeCV(np.logspace(-1,4,12))).fit(Z[a],(y-D)[a]).predict(Z[b])-y[b]).abs()
Z=pd.concat([EC,T,R,W,SU,A],axis=1); err['ไม่ใช้ DO เลย']=(make_pipeline(StandardScaler(),RidgeCV(np.logspace(-1,4,12))).fit(Z[a],y[a]).predict(Z[b])-y[b]).abs()
X=pd.DataFrame(err); wk=X.groupby(pd.Grouper(freq='7D')).agg('sum'); n=X.groupby(pd.Grouper(freq='7D')).size(); k=n>0; wk,n=wk[k],n[k]; g=np.random.default_rng(0); I=g.integers(0,len(n),(2000,len(n)))
print('เทรน',a.sum(),'วัด',b.sum())
for q in X:
    d=(wk[q]-wk['ย้อน 25 ชม.']).values[I].sum(1)/n.values[I].sum(1); print(f'{q:24s} MAE {X[q].mean():.3f}  ต่างจากย้อน 25: {X[q].mean()-X["ย้อน 25 ชม."].mean():+.4f}  95% CI [{np.percentile(d,2.5):+.4f},{np.percentile(d,97.5):+.4f}]')
