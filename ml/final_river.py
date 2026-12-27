"""โมเดลสุดท้าย: Ridge ทำนายออกซิเจนอีก 6 ชม. เทรน 2563-66 ทดสอบ 2568 + ช่วงความเชื่อมั่น + ค่าน้ำหนัก"""
import pandas as pd,numpy as np,json
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error as mae,r2_score
h=pd.read_csv('clean/river_hourly.csv',parse_dates=['time']).set_index('time'); h=h.reindex(pd.date_range(h.index.min(),h.index.max(),freq='1h'))
D=h.DO; X=pd.DataFrame({'DO_now':D})
for k in (1,2,3,6,12,24): X[f'DO_chg{k}h']=D-D.shift(k)
r=D.rolling(24,min_periods=18); X['DO_min24']=r.min();X['DO_max24']=r.max();X['DO_mean24']=r.mean(); C=list(X)
L=pd.concat({f'l{k}':D.shift(k)-D for k in range(1,26)},axis=1); L['DO_now']=D
yr=X.index.year; mk=lambda:make_pipeline(StandardScaler(),RidgeCV(np.logspace(-1,4,12)))
for H in (3,6,12):
    y=D.shift(-H); m=X.notna().all(axis=1)&y.notna()&L.notna().all(axis=1)
    for n,Z in (('สรุป 24 ชม. 10 ตัว',X),('ย้อนทุกชั่วโมง 26 ตัว',L)):
        a=m&(yr<=2021);b=m&(yr==2022); print(H,n,'เลือกด้วยปี 2565 MAE',round(mae(y[b],D[b]+mk().fit(Z[a],(y-D)[a]).predict(Z[b])),3))
H=6; y=D.shift(-H); X=L; C=list(L); chg2=D-D.shift(2); m=X.notna().all(axis=1)&y.notna(); tr=m&(yr<=2023); te=m&(yr==2025)
mo=mk().fit(X[tr],(y-D)[tr]); P=pd.Series(D[te]+mo.predict(X[te]),X.index[te]); lin=(D+chg2/2*H).clip(0,15)[te]; yd=D.shift(24-H)[te].fillna(D[te])
print('เทรน',tr.sum(),X.index[tr].min(),X.index[tr].max(),'ทดสอบ',te.sum(),X.index[te].min(),X.index[te].max())
E=pd.DataFrame({'ML':abs(P-y[te]),'คงเดิม':abs(D[te]-y[te]),'ลากเส้น':abs(lin-y[te]),'เมื่อวาน':abs(yd-y[te])}); print(E.mean().round(3).to_dict(),'R2',round(r2_score(y[te],P),3),'ในระยะ 0.5:',(E<=.5).mean().round(3).to_dict())
wk=E.groupby(pd.Grouper(freq='7D')).agg(['sum','count']); wk=wk[wk[('ML','count')]>0]; rng=np.random.default_rng(0); B=[]
for _ in range(2000):
    s=wk.iloc[rng.integers(0,len(wk),len(wk))].sum(); B.append([s[(c,'sum')]/s[(c,'count')] for c in E])
B=np.array(B); print('95% CI รายสัปดาห์',{c:np.percentile(B[:,i],[2.5,97.5]).round(3).tolist() for i,c in enumerate(E)},'ML ดีกว่าเมื่อวาน',np.percentile(B[:,3]-B[:,0],[2.5,97.5]).round(3))
print(E.groupby(E.index.month).mean().round(3).to_string())
sc,rg=mo[0],mo[-1]; w=rg.coef_/sc.scale_; json.dump({'horizon_h':H,'features':C,'weights':w.tolist(),'intercept':float(rg.intercept_-(w*sc.mean_).sum()),'note':'ผลลัพธ์ = DO_now + intercept + ผลรวม(weights*features); เทรนจากแม่น้ำบางปะกง ยังไม่ใช่น้ำที่แพ'},open('model_do6h.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
pd.DataFrame({'actual':y[te],'ml':P,'linear':lin}).to_csv('clean/test2568_pred.csv')
