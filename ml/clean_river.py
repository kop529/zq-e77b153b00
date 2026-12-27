"""คัดค่าที่เชื่อไม่ได้ออก แล้วเฉลี่ยเป็นรายชั่วโมง -> clean/river_hourly.csv"""
import pandas as pd, numpy as np
r=pd.read_csv('clean/river_raw.csv',parse_dates=['time'])
r=r[r.site=='BPK'].drop_duplicates('time').sort_values('time')
n0=len(r); log=[]
r['bad']=''
def mark(m,why):
    m=m&(r.bad==''); r.loc[m,'bad']=why; log.append((why,int(m.sum())))
mark(r[['DO','Temp']].isna().any(axis=1),'ค่าว่าง')
mark((r.DO<=0)|(r.DO>15)|(r.Temp<18)|(r.Temp>36),'ค่าเป็นไปไม่ได้')
mark(r.EC.isna()|(r.EC<50)|(r.EC>60000),'ความนำไฟฟ้าใกล้ศูนย์ (หัววัดพ้นน้ำ)')
day=r.time.dt.floor('D')
rng=r.groupby(day).Temp.transform(lambda s:s.max()-s.min())
mark(rng>5,'อุณหภูมิแกว่งเกิน 5 องศาใน 1 วัน (หัววัดพ้นน้ำ)')
sd=r.groupby(day).DO.transform('std')
mark(sd<0.03,'ค่าออกซิเจนค้างทั้งวัน')
# สัญญาณสุ่ม: น้ำจริงค่าครึ่งชั่วโมงติดกันต้องใกล้กัน
def noisy(s): 
    v=s.values; return np.nan if len(v)<20 or np.std(v)==0 else np.mean(np.diff(v)**2)/(2*np.var(v))
nz=r.groupby(day).DO.transform(noisy); mark(nz>0.7,'ค่ากระโดดสุ่ม ไม่ต่อเนื่อง')
print('ทั้งหมด',n0); [print(' ',w,k) for w,k in log]; g=r[r.bad==''].copy(); print('เหลือ',len(g),round(len(g)/n0*100,1),'%')
print(g.groupby(g.time.dt.to_period('M')).agg(n=('DO','size'),DO=('DO','median'),lo=('DO',lambda s:(s<3).mean()),EC=('EC','median')).round(2).T.to_string())
h=g.set_index('time')[['DO','EC','Temp']].resample('1h').mean(); h=h.dropna(); h.to_csv('clean/river_hourly.csv'); print('รายชั่วโมง',len(h))
