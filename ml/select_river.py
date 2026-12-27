"""เลือกตัวแปรและชนิดโมเดลด้วยปี 2565 (เทรน 2563-64) สำหรับ 6 ชม."""
import pandas as pd,numpy as np
from sklearn.linear_model import RidgeCV
from sklearn.ensemble import RandomForestRegressor as RF,HistGradientBoostingRegressor as HGB
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error as mae
h=pd.read_csv('clean/river_hourly.csv',parse_dates=['time']).set_index('time'); h=h.reindex(pd.date_range(h.index.min(),h.index.max(),freq='1h'))
w=pd.read_csv('clean/wx_bpk_hourly.csv',parse_dates=['time']).set_index('time').reindex(h.index); D=h.DO
S=np.log10(h.EC)
G={'DO':pd.concat({f'DO_{k}':D.shift(k)-D for k in range(1,26)}|{'DO_now':D},axis=1),
 'EC':pd.concat({f'EC_{k}':S.shift(k)-S for k in range(1,26)}|{'EC_now':S},axis=1),
 'T':pd.concat({f'T_{k}':h.Temp.shift(k)-h.Temp for k in range(1,26)}|{'T_now':h.Temp},axis=1),
 'WX':pd.DataFrame({'rain24':w.precipitation.rolling(24).sum(),'rain3d':w.precipitation.rolling(72).sum(),'rain7d':w.precipitation.rolling(168).sum(),'wind6':w.wind_speed_10m.rolling(6).mean(),'sun24':w.shortwave_radiation.rolling(24).mean(),'airT':w.temperature_2m}),
 'HR':pd.DataFrame({'s':np.sin(2*np.pi*h.index.hour/24),'c':np.cos(2*np.pi*h.index.hour/24)},index=h.index)}
A=pd.concat(G.values(),axis=1); y=D.shift(-6); m=A.notna().all(axis=1)&y.notna(); yr=h.index.year; a=m&(yr<=2021); b=m&(yr==2022); d=y-D
R=lambda:make_pipeline(StandardScaler(),RidgeCV(np.logspace(-1,4,12)))
for s in (['DO'],['DO','HR'],['DO','T'],['DO','EC'],['DO','WX'],['DO','EC','T','WX','HR'],['EC','T','WX','HR']):
    Z=pd.concat([G[k] for k in s],axis=1); out={'Ridge':R()}
    if s in (['DO'],['DO','EC','T','WX','HR']): out|={'RF':RF(120,min_samples_leaf=20,max_features=.3,n_jobs=4,random_state=0),'HGB':HGB(max_iter=250,learning_rate=.05,max_leaf_nodes=15,min_samples_leaf=80,random_state=0)}
    print('+'.join(s),{k:round(mae(y[b],D[b]+v.fit(Z[a],d[a]).predict(Z[b])),3) for k,v in out.items()},'n',b.sum())
