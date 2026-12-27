"""อากาศย้อนหลังรายชั่วโมง/รายวัน จาก Open-Meteo (ERA5) + น้ำท่า GloFAS"""
import requests,json,pandas as pd,numpy as np
from concurrent.futures import ThreadPoolExecutor
def get(u,p):
    r=requests.get(u,params=p,timeout=80); r.raise_for_status(); return r.json()
# หาช่องแม่น้ำหลักของ GloFAS ใกล้ปากแม่น้ำ
def q(a): 
    la,lo=a
    try: j=get('https://flood-api.open-meteo.com/v1/flood',dict(latitude=la,longitude=lo,daily='river_discharge',start_date='2021-09-01',end_date='2021-09-30')); return la,lo,float(np.nanmean([x if x is not None else np.nan for x in j['daily']['river_discharge']]))
    except Exception as e: return la,lo,-1
pts=[(la,lo) for la in np.arange(13.475,13.73,.05).round(3) for lo in np.arange(100.925,101.13,.05).round(3)]+[(la,lo) for la in (13.575,13.675,13.775,13.875,13.975,14.075) for lo in np.arange(100.475,100.63,.05).round(3)]
with ThreadPoolExecutor(6) as ex: R=pd.DataFrame(ex.map(q,pts),columns=['la','lo','q'])
b=R[R.lo>100.9].sort_values('q').tail(3); c=R[R.lo<100.7].sort_values('q').tail(3); print(b,c)
out={}
for k,z in (('bpk',b.iloc[-1]),('cpy',c.iloc[-1])):
    j=get('https://flood-api.open-meteo.com/v1/flood',dict(latitude=z.la,longitude=z.lo,daily='river_discharge',start_date='2015-06-01',end_date='2025-12-31'))['daily']; out[k]=pd.Series(j['river_discharge'],index=j['time'])
pd.DataFrame(out).to_csv('clean/discharge.csv')
j=get('https://archive-api.open-meteo.com/v1/archive',dict(latitude=13.6,longitude=101.0,start_date='2020-01-01',end_date='2025-12-31',hourly='precipitation,wind_speed_10m,shortwave_radiation,temperature_2m,pressure_msl',timezone='Asia/Bangkok'))['hourly']
pd.DataFrame(j).to_csv('clean/wx_bpk_hourly.csv',index=False); print(len(j['time']))
