import pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
from sklearn.ensemble import RandomForestRegressor as RF,HistGradientBoostingRegressor as HGB,ExtraTreesRegressor as ET
from sklearn.model_selection import GroupKFold,LeaveOneGroupOut,cross_val_predict
from sklearn.metrics import mean_absolute_error as mae,r2_score,roc_auc_score
from scipy.stats import spearmanr
a=pd.read_csv('clean/sea_geo.csv',parse_dates=['date']); w=pd.read_csv('clean/wx_sea_daily.csv',parse_dates=['time']).rename(columns={'time':'date'}).sort_values(['cla','clo','date'])
n0=len(a); a=a[a.DO.between(.05,13)&a.S.between(0,40)]; a.loc[~a['T'].between(18,36),'T']=np.nan; print('แถว',n0,'->',len(a))
g=w.groupby(['cla','clo'])
for n,k in (('rain3',3),('rain7',7),('rain30',30),('rain60',60)): w[n]=g.precipitation_sum.transform(lambda s:s.rolling(k).sum())
w['wind3']=g.wind_speed_10m_max.transform(lambda s:s.rolling(3).mean()); w['sun7']=g.shortwave_radiation_sum.transform(lambda s:s.rolling(7).mean()); w['airT7']=g.temperature_2m_mean.transform(lambda s:s.rolling(7).mean())
a=a.merge(w.drop(columns=['precipitation_sum','wind_speed_10m_max','shortwave_radiation_sum','temperature_2m_mean']),on=['cla','clo','date'],how='left')
q=pd.read_csv('clean/discharge.csv',index_col=0,parse_dates=True); 
for c in q: 
    for k in (7,30): a[f'{c}_{k}']=a.date.map(q[c].rolling(k).mean())
moon=((a.date-pd.Timestamp('2000-01-06 18:14')).dt.total_seconds()/86400%29.530588)/29.530588; a['spring']=np.cos(4*np.pi*moon)
d=a.date.dt.dayofyear; a['doy_s']=np.sin(2*np.pi*d/365.25);a['doy_c']=np.cos(2*np.pi*d/365.25)
a['camp']=a.date.dt.year.astype(str)+np.where(a.date.dt.month<=4,'A',np.where(a.date.dt.month<=8,'B','C')); print(a.camp.value_counts().sort_index().to_dict())
F=['lat','lon','doy_s','doy_c','rain3','rain7','rain30','rain60','wind3','sun7','airT7','bpk_7','bpk_30','cpy_7','cpy_30','spring']
print('ความสัมพันธ์ Spearman'); print(pd.DataFrame({t:{f:round(spearmanr(a[f],a[t],nan_policy='omit')[0],2) for f in F+['T','S']} for t in ('S','DO')}).T.to_string())
from sklearn.neighbors import KNeighborsRegressor
loc=['lat','lon']
for t in ('S','DO'):
    y=a[t]; out={}
    gkf=LeaveOneGroupOut()
    out['ค่าเฉลี่ยจุดใกล้เคียง']=cross_val_predict(KNeighborsRegressor(15),a[loc],y,groups=a.camp,cv=gkf)
    sets={'ที่ตั้ง+ฤดู':['lat','lon','doy_s','doy_c'],'+ฝน+น้ำท่า':['lat','lon','doy_s','doy_c','rain7','rain30','rain60','bpk_30','cpy_30'],'ทั้งหมด':F}
    if t=='DO': sets['ทั้งหมด+S+T']=F+['S','T']
    for n,c in sets.items():
        Z=a[c].fillna(a[c].median()); out['ET '+n]=cross_val_predict(ET(100,min_samples_leaf=4,max_features=.5,n_jobs=6,random_state=0),Z,y,groups=a.camp,cv=gkf)
    A=a.lat.between(13.25,13.5)&(a.lon>100.85)
    thr={'S':25,'DO':4}[t]
    print('\n',t,'ทดสอบกับรอบสำรวจที่ไม่เคยเห็น n',len(y),'อ่างศิลา-บางปะกง',A.sum(),'ต่ำกว่า',thr,(y<thr).sum()); print(pd.DataFrame({k:dict(MAE=mae(y,v),R2=r2_score(y,v),MAE_CB=mae(y[A],v[A]),R2_CB=r2_score(y[A],v[A]),AUC=roc_auc_score(y<thr,-v)) for k,v in out.items()}).T.round(3).to_string())
a.to_csv('clean/sea_model.csv',index=False)
