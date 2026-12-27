import requests,json,os
from concurrent.futures import ThreadPoolExecutor
H={'User-Agent':'Mozilla/5.0'}
jobs=[]
for pid in ['dataset_11_032','dataset_os_002','11_10_red_tide_2559-2561','1331','chaophayariver','_11_09_marinequalityratio']:
    p=requests.get('https://data.go.th/api/3/action/package_show',params={'id':pid},headers=H,timeout=30).json()['result']
    print('##',pid,p['title'],'|',p.get('license_title'),'|',(p.get('notes')or'')[:200].replace('\n',' '))
    os.makedirs(pid,exist_ok=True); json.dump(p,open(pid+'/_pkg.json','w',encoding='utf-8'),ensure_ascii=False)
    for i,r in enumerate(p['resources']):
        if pid!='chaophayariver' or i<130: print('  ',i,r['name'][:100],r['format'],r.get('size'))
        if pid!='chaophayariver': jobs.append((pid,i,r))
def g(j):
    pid,i,r=j; f=f"{pid}/{i:03d}.{r['format'].lower()}"
    try:
        b=requests.get(r['url'],headers=H,timeout=50); open(f,'wb').write(b.content); return f,b.status_code,len(b.content)
    except Exception as e: return f,type(e).__name__,r['url']
with ThreadPoolExecutor(8) as ex:
    for x in ex.map(g,jobs): print(x)
