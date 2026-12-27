import requests,json
from concurrent.futures import ThreadPoolExecutor
H={'User-Agent':'Mozilla/5.0'}
p=json.load(open('chaophayariver/_pkg.json',encoding='utf-8'))['resources']
def g(i):
    b=requests.get(p[i]['url'],headers=H,timeout=90); open(f'chaophayariver/{i:03d}.csv','wb').write(b.content); return i,p[i]['name'],b.status_code,len(b.content)
with ThreadPoolExecutor(8) as ex:
    for x in ex.map(g,list(range(64,72))+[114,123,125,126]): print(x)
