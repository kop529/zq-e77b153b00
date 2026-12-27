"""อ่านและทำความสะอาดข้อมูลสถานีอัตโนมัติรายครึ่งชั่วโมง (กรมควบคุมมลพิษ) -> clean/river.csv"""
import pandas as pd, numpy as np, os, re, sys
os.makedirs('clean',exist_ok=True)
TH={'ม.ค.':1,'ก.พ.':2,'มี.ค.':3,'เม.ย.':4,'พ.ค.':5,'มิ.ย.':6,'ก.ค.':7,'ส.ค.':8,'ก.ย.':9,'ต.ค.':10,'พ.ย.':11,'ธ.ค.':12}
def rd(f):
    for e in ('utf-8-sig','cp874'):
        try: d=pd.read_csv(f,encoding=e,dtype=str,low_memory=False); break
        except UnicodeDecodeError: pass
    d.columns=[c.strip() for c in d.columns]; return d.dropna(axis=1,how='all')
def dt(s,order):
    s=s.astype(str).str.strip()
    th=s.str.extract(r'^(\d+)\s*([ก-๙.]+?\.)\s*(\d{4})\s+(\d+):(\d+)')
    if th[1].notna().mean()>.5:
        p=pd.DataFrame({'year':th[2].astype(float)-543,'month':th[1].map(TH),'day':th[0].astype(float),'hour':th[3].astype(float),'minute':th[4].astype(float)})
    else:
        q=s.str.extract(r'^(\d+)/(\d+)/(\d{4})\s+(\d+):(\d+)').astype(float)
        y=q[2].where(q[2]<2400,q[2]-543); a,b=(0,1) if order=='dmy' else (1,0)
        p=pd.DataFrame({'year':y,'month':q[b],'day':q[a],'hour':q[3],'minute':q[4]})
    ok=p.notna().all(axis=1); return pd.to_datetime(p.where(ok),errors='coerce')
B='raw/dataset_11_032/'; C='raw/chaophayariver/'
parts=[]
def add(d,site,col,order,src):
    o=pd.DataFrame({'site':site,'time':dt(d[col],order)})
    for v in ('DO','EC','Temp'): o[v]=pd.to_numeric(d[v].astype(str).str.replace(',','').str.strip(),errors='coerce')
    o['src']=src; print(src,site,len(o),'เวลาอ่านไม่ได้',o.time.isna().sum(),o.time.min(),o.time.max()); parts.append(o)
for i,o in zip(range(4),['dmy','mdy','mdy','x']): add(rd(f'{B}{i:03d}.csv'),'BPK','Date and time',o,f'bpk{2563+i}')
d=rd(B+'004.csv'); d=d[d.iloc[:,0].str.strip()=='ฉะเชิงเทรา']; add(d,'CCO','วันที่ - เวลา','dmy','bpk2567')
add(rd(B+'005.csv'),'BPK','Date_Time','x','bpk2568')
for i in range(64,72): add(rd(f'{C}{i:03d}.csv'),'SPK','วันที่-เวลา','x',f'cpr{i}')
d=rd(C+'114.csv'); d=d[d.iloc[:,0].str.strip()=='สมุทรปราการ']; add(d,'SPK','วันที่เวลา','dmy','cpr2567')
add(rd(C+'123.csv'),'SPK','Date_Time','x','cpr2568')
r=pd.concat(parts).dropna(subset=['time']); r.to_csv('clean/river_raw.csv',index=False)
r['ym']=r.time.dt.to_period('M')
pd.set_option('display.width',200)
print(r.groupby(['site','ym'])[['DO','EC','Temp']].agg(['count','median','min','max']).round(1).to_string())
