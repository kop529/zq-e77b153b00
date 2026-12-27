import json,requests,os,sys
raw=sys.argv[1]
d=json.load(open(raw+'/pkg.json',encoding='utf-8'))['result']['resources']
for r in d:
    f=raw+'/'+r['url'].split('/')[-1]
    b=requests.get(r['url'],timeout=60,headers={'User-Agent':'Mozilla/5.0'}).content
    open(f,'wb').write(b); print(f,len(b))
