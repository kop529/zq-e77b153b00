"""ลองทายความเค็มแม่น้ำบางปะกงล่วงหน้า 6/24/72 ชม. เทรนถึงต้นปี 2566 ทดสอบปี 2568 (ความเค็มคำนวณจากค่าการนำไฟฟ้า สมมติว่าปรับเป็น 25 องศาแล้ว)"""
import pandas as pd,numpy as np
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
h=pd.read_csv('clean/river_hourly.csv',parse_dates=['time']).set_index('time'); h=h.reindex(pd.date_range(h.index.min(),h.index.max(),freq='1h'))
def sal(E):
  r=E/53087;x=np.sqrt(r);S=.008-.1692*x+25.3851*r+14.0941*r*x-7.0261*r**2+2.7081*r**2*x;return S
S=sal(h.EC)
print('exact repeat 24h',(S==S.shift(24)).sum()/S.notna().sum(),'1h',(S==S.shift(1)).sum()/S.notna().sum())
rg=S.groupby(S.index.floor('D')).agg(['min','max','count']);rg=rg[rg['count']>=20];d=rg['max']-rg['min'];print('daily range',d.describe().round(2).to_dict());print('when max>5',d[rg['max']>5].describe().round(2).to_dict())
print(h['2021-03-10':'2021-03-11'].round(1).to_string()); print(h['2025-03-10':'2025-03-10'].round(1).to_string())
print('monthly S',S.groupby([S.index.year,S.index.month]).median().round(1).unstack().to_string())
X=pd.concat({f'S{k}':S.shift(k)-S for k in range(1,26)}|{'S':S},axis=1);yr=h.index.year
for H in (6,24,72):
  y=S.shift(-H);m=X.notna().all(axis=1)&y.notna();a=m&(yr<=2023);b=m&(yr==2025)
  p=S[b]+make_pipeline(StandardScaler(),RidgeCV(np.logspace(-1,4,12))).fit(X[a],(y-S)[a]).predict(X[b])
  yd=S.shift((24-H)%24)[b]
  for n,k in (('all',S[b]>-1),('S>=2',S[b]>=2),('S<2',S[b]<2)): print(H,n,k.sum(),'ML',round((p-y[b]).abs()[k].mean(),2),'persist',round((S[b]-y[b]).abs()[k].mean(),2),'samehour',round((yd-y[b]).abs()[k].mean(),2))
