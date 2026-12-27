import pandas as pd,numpy as np,requests
from concurrent.futures import ThreadPoolExecutor
a=pd.read_csv('clean/sea_all.csv',parse_dates=['date']); a.loc[a.lat<10,['lat','lon']]=[13.18,100.92]
m=a.station.str.startswith('PBCAS'); a.loc[m&a.lat.isna(),['lat','lon']]=[12.78,99.98]
print(a[a.lat<12][['src','date','station','prov','lat','lon']].to_string()); a=a[a.lat>12].dropna(subset=['date','lat']); a['cla']=(a.lat/.25).round()*.25; a['clo']=(a.lon/.25).round()*.25; a.to_csv('clean/sea_geo.csv',index=False)
cells=list(a[['cla','clo']].drop_duplicates().itertuples(index=False,name=None)); print(len(a),cells)
def g(c):
    j=requests.get('https://archive-api.open-meteo.com/v1/archive',params=dict(latitude=c[0],longitude=c[1],start_date='2016-09-01',end_date='2025-07-31',daily='precipitation_sum,wind_speed_10m_max,shortwave_radiation_sum,temperature_2m_mean',timezone='Asia/Bangkok'),timeout=80); j.raise_for_status()
    d=pd.DataFrame(j.json()['daily']); d['cla'],d['clo']=c; return d
import time
W=[]
for c in cells:
    for t in range(5):
        try: W.append(g(c)); break
        except requests.HTTPError: time.sleep(30)
    time.sleep(9)
assert len(W)==len(cells); w=pd.concat(W)
w.to_csv('clean/wx_sea_daily.csv',index=False); print(w.shape,w.isna().sum().sum())
