import requests
H={'User-Agent':'Mozilla/5.0'}
seen=set()
for base in ['https://data.go.th','https://pcd.gdcatalog.go.th','https://catalog.fisheries.go.th','https://dmcr.gdcatalog.go.th','https://catalog.dmcr.go.th']:
  for q in ['คุณภาพน้ำทะเล','คุณภาพน้ำชายฝั่ง','เพาะเลี้ยงสัตว์น้ำชายฝั่ง คุณภาพน้ำ','ความเค็ม','ออกซิเจนละลาย','หอยแมลงภู่','น้ำทะเลเปลี่ยนสี']:
    try:
        r=requests.get(base+'/api/3/action/package_search',params={'q':q,'rows':25},headers=H,timeout=25).json()['result']
    except Exception as e: print(base,q,type(e).__name__); break
    print('##',base,q,r['count'])
    for p in r['results']:
        if (base,p['name']) in seen: continue
        seen.add((base,p['name'])); print('  ',p['name'],'|',p['title'][:90],'|',(p.get('organization')or{}).get('title'),'|',len(p['resources']),sorted({x.get('format') for x in p['resources']}))
