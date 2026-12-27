"""เทียบอัลกอริทึม ใช้ตัวแปรชุดเดียวกัน (ออกซิเจนตอนนี้+ย้อนหลัง 25 ชม.) ทายล่วงหน้า 6 ชม.
แต่ละตัวลองค่าตั้ง 3-4 แบบ เทรน 2563-64 เลือกด้วยปี 2565 แล้วเทรนใหม่ถึงต้นปี 2566 สอบปี 2568 ครั้งเดียว
ต้องมี: pip install xgboost catboost"""
import pandas as pd,numpy as np,time
from sklearn.linear_model import RidgeCV
from sklearn.ensemble import RandomForestRegressor as RF
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error as mae,r2_score
from xgboost import XGBRegressor as XG
from catboost import CatBoostRegressor as CB
h=pd.read_csv('clean/river_hourly.csv',parse_dates=['time']).set_index('time'); h=h.reindex(pd.date_range(h.index.min(),h.index.max(),freq='1h'))
D=h.DO; X=pd.concat({f'l{k}':D.shift(k)-D for k in range(1,26)},axis=1); X['DO_now']=D
y=D.shift(-6); d=y-D; yr=X.index.year; m=X.notna().all(axis=1)&y.notna(); a=m&(yr<=2021); b=m&(yr==2022); tr=m&(yr<=2023); te=m&(yr==2025)
G={'Ridge':[lambda:make_pipeline(StandardScaler(),RidgeCV(np.logspace(-1,4,12)))],
 'Random Forest':[lambda l=l,f=f:RF(300,min_samples_leaf=l,max_features=f,n_jobs=4,random_state=0) for l,f in((5,.3),(20,.3),(50,.3),(20,.6))],
 'XGBoost':[lambda p=p,n=n,r=r:XG(n_estimators=n,learning_rate=r,max_depth=p,min_child_weight=20,subsample=.8,colsample_bytree=.8,n_jobs=4,random_state=0) for p,n,r in((3,300,.05),(5,300,.05),(4,800,.02),(6,500,.02))],
 'CatBoost':[lambda p=p,n=n,r=r:CB(iterations=n,learning_rate=r,depth=p,random_seed=0,verbose=0,thread_count=4,allow_writing_files=False) for p,n,r in((4,500,.05),(6,500,.05),(6,1000,.03),(8,500,.03))]}
print('n',a.sum(),b.sum(),tr.sum(),te.sum()); E={'คงเดิม':abs(D-y)[te]}
print('คงเดิม 2565',round(abs(D-y)[b].mean(),4))
for n,L in G.items():
    t=time.time(); v=[mae(d[b],f().fit(X[a],d[a]).predict(X[b])) for f in L]; i=int(np.argmin(v))
    p=L[i]().fit(X[tr],d[tr]).predict(X[te]); E[n]=abs(p-d[te])
    print(f'{n:14s} 2565 {[round(x,4) for x in v]} เลือก {i} | 2568 MAE {E[n].mean():.4f} R2 {r2_score(y[te],D[te]+p):.3f} | {time.time()-t:.0f}s',flush=True)
E=pd.DataFrame(E); w=E.groupby(pd.Grouper(freq='7D')).agg(['sum','count']); w=w[w[('Ridge','count')]>0]; rng=np.random.default_rng(0); B=[]
for _ in range(2000):
    s=w.iloc[rng.integers(0,len(w),len(w))].sum(); B.append([(s[(c,'sum')]-s[('Ridge','sum')])/s[('Ridge','count')] for c in E])
print('ต่างจาก Ridge 95% CI',{c:np.percentile(np.array(B)[:,i],[2.5,97.5]).round(4).tolist() for i,c in enumerate(E)})
E.to_csv('clean/algo_abs_err_2568.csv')
