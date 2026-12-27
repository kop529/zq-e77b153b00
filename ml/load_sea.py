"""รวมข้อมูลตรวจน้ำทะเล: กรมทะเล (2564-68) + กรมควบคุมมลพิษ (2566-68) + น้ำเปลี่ยนสี (2559-61) เฉพาะอ่าวไทยตอนใน -> clean/sea.csv"""
import pandas as pd,numpy as np,re
P=['ชลบุรี','ฉะเชิงเทรา','สมุทรปราการ','กรุงเทพ','กรุงเทพมหานคร','กรุงเทพฯ','สมุทรสาคร','สมุทรสงคราม','เพชรบุรี']
num=lambda s:pd.to_numeric(s.astype(str).str.replace(r'[*,<>\s]','',regex=True).str.replace('..','.',regex=False),errors='coerce')
a=pd.read_excel('raw/dataset_os_002/001.xls',dtype=object); c=pd.read_csv('raw/dataset_os_002/000.csv'); 
# ตรวจวันที่ระหว่างสองไฟล์: มีศูนย์นำ=วัน/เดือน, ไม่มี=เดือน/วัน
x=c.date.str.extract(r'^(\d+)/(\d+)/(\d+)$').astype(int); z=c.date.str.match(r'^\d\d/\d\d/'); 
cd=pd.to_datetime(pd.DataFrame({'year':x[2],'month':x[1].where(z,x[0]),'day':x[0].where(z,x[1])}))
ad=pd.to_datetime(a.date); inn=a.province.isin(P); print('แถวตรงกันสองไฟล์',(a.station.astype(str)==c.station.astype(str)).mean(),'วันที่ตรงกัน (อ่าวใน)',(ad==cd)[inn].mean(),'ทั้งหมด',(ad==cd).mean())
A=pd.DataFrame(dict(src='DMCR',date=cd,station=a.station,name=a.area_name,prov=a.province,lat=num(a.latitude),lon=num(a.longitude),depth=num(a.depth_m),DO=num(a.dissolved_oxygen_mg_l),S=num(a.salinity_ppt),T=num(a.temperature_c),pH=num(a.ph),chl=num(a.chlorophyll_a_ug_l)))[inn.values]
def rd(f):
    for e in('utf-8-sig','cp874'):
        try: d=pd.read_csv(f,encoding=e,dtype=str); break
        except UnicodeDecodeError: pass
    d.columns=[k.strip() for k in d.columns]; return d
TM={'ม.ค.':1,'ก.พ.':2,'มี.ค.':3,'เม.ย.':4,'พ.ค.':5,'มิ.ย.':6,'ก.ค.':7}
def pdt(s,year=None):
    """ปีใช้ตามไฟล์ เพราะต้นฉบับมีปีไล่เลขผิด (67,68,69...)"""
    def f(v):
        v=str(v).strip().replace("'",'').replace('-','/')
        if v=='nan': return pd.NaT
        if v=='3/1/1967': return pd.Timestamp(2024,3,1)      # เดือน/วัน สลับ รอบสำรวจ ก.พ.-มี.ค.
        if re.fullmatch(r'\d{6}',v): t=pd.Timedelta(int(v),'D'); d0=np.datetime64('1899-12-30')+np.timedelta64(int(v),'D'); y,m,d=str(d0).split('-'); return pd.Timestamp(int(y)-543,int(m),int(d))
        q=re.fullmatch(r'(\d+)/(\d+)/(\d+)',v)
        if q: 
            d,m,y=map(int,q.groups()); y=year or (y+2500-543 if y<100 else (y-543 if y>2400 else y)); return pd.Timestamp(y,m,d)
        q=re.fullmatch(r'(\d+) (\S+) (\d\d)',v)
        if q and q[2] in TM: return pd.Timestamp(int(q[3])+1957,TM[q[2]],int(q[1]))
        return pd.to_datetime(v,format='%d %b %y',errors='coerce')
    return pd.to_datetime(s.map(f))
XY=None
L=[]
for f in ['marine-quality-1_66','marine-quality-2_66','marine-quality-1_67','marine-quality-2_67','marine_water_quality_2568']:
    d=rd(f'raw/{f}.csv'); g=lambda *k:next(d[c] for c in d.columns if any(c.startswith(i) for i in k))
    o=pd.DataFrame(dict(src='PCD',date=pdt(g('Date'),{'66':2023,'67':2024}.get(f[-2:])),station=g('Station code','Station ID'),name=g('Address','Station Name'),prov=g('Province').str.strip(),DO=num(g('DO')),S=num(g('Salinity')),T=num(g('Temperature')),pH=num(g('pH')),time=g('Time')))
    print(f,len(o),'วันที่อ่านไม่ได้',o.date.isna().sum()); L.append(o[o.prov.isin(P)])
B=pd.concat(L); B['station']=B.station.str.strip().str.upper()
# พิกัดสถานีมีเฉพาะไฟล์ปี 2566 และของชลบุรีเรียงกลับหัวกับชื่อสถานี -> พลิกกลับ
import math
d=rd('raw/marine-quality-1_66.csv'); d['Province']=d.Province.str.strip(); d=d[d.Province.isin(P)][['Province','Station code','X','Y']]
m=d.Province=='ชลบุรี'; d.loc[m,['X','Y']]=d.loc[m,['X','Y']].values[::-1]
def ll(x,y,z=47):
    a,e2=6378137.0,0.00669438; k=.9996; ep=e2/(1-e2); M=y/k; mu=M/(a*(1-e2/4-3*e2**2/64)); e1=(1-math.sqrt(1-e2))/(1+math.sqrt(1-e2))
    f=mu+(3*e1/2)*math.sin(2*mu)+(21*e1**2/16)*math.sin(4*mu); C1=ep*math.cos(f)**2;T1=math.tan(f)**2;N=a/math.sqrt(1-e2*math.sin(f)**2);R=a*(1-e2)/(1-e2*math.sin(f)**2)**1.5;D=(x-500000)/(N*k)
    return math.degrees(f-(N*math.tan(f)/R)*(D**2/2-(5+3*T1+10*C1)*D**4/24)), z*6-183+math.degrees((D-(1+2*T1+C1)*D**3/6)/math.cos(f))
d['key']=d['Station code'].str.strip().str.upper(); g=[ll(float(x),float(y)) for x,y in zip(d.X,d.Y)]; d['lat']=[i[0] for i in g]; d['lon']=[i[1] for i in g]
print(d.to_string()); q=d.drop_duplicates('key').set_index('key'); B['lat']=B.station.map(q.lat); B['lon']=B.station.map(q.lon)
r=rd('raw/11_10_red_tide_2559-2561/000.csv')
C=pd.DataFrame(dict(src='PCD-red',date=pdt(r['Date na Time'].str.extract(r'^(\S+)')[0]),station=r['Station Name'],name=r['Station Name'],prov=r.Province.str.strip(),DO=num(r['Dissolved Oxygen (DO)']),S=num(r.Salinity),T=num(r.Temperature),X=num(r['X Coordinate (Sampling Location)']),Y=num(r['Y Coordinate (Sampling Location)']))); C=C[C.prov.isin(P)]; g=[ll(x,y) if x==x and y==y else (np.nan,)*2 for x,y in zip(C.X,C.Y)]; C['lat']=[i[0] for i in g]; C['lon']=[i[1] for i in g]
al=pd.concat([A,B,C]); al.to_csv('clean/sea_all.csv',index=False)
print(al.groupby('src').agg(n=('DO','size'),DO=('DO','count'),S=('S','count'),st=('station','nunique'),a=('date','min'),b=('date','max')))
print(al.groupby('src')[['DO','S','T']].describe().T.round(2).to_string())
print(al.isna().sum().to_dict()); print(al.groupby(['src',al.date.dt.strftime('%Y-%m')]).size().to_string())
