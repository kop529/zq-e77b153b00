import sys,pymupdf as F
sys.stdout.reconfigure(encoding='utf-8')
bad=[]
for n,want in(('slide',5),('form',3)):
    d=F.open(f'{sys.argv[1]}/{n}.pdf')
    if len(d)!=want: bad.append(f'{n} ได้ {len(d)} หน้า ต้องได้ {want}')
    for i,p in enumerate(d):
        W,H=p.rect.width,p.rect.height
        L=[(l['bbox'],''.join(s['text'] for s in l['spans'])) for k in p.get_text('dict')['blocks'] if k['type']==0 for l in k['lines']]
        lines=sorted((q['rect'].y0 for q in p.get_drawings() if q['rect'].height<2 and q['rect'].width>W*.8))
        foot=lines[-1] if lines else H
        body=[x for x in L if x[0][1]<foot-2]
        print(n,i+1,'right margin',round(W-max(x[0][2] for x in L)),'| last body bottom',round(max(x[0][3] for x in body)),'foot rule',round(foot))
        if max(x[0][3] for x in body)>=foot: bad.append(f'{n} หน้า {i+1} ข้อความล้น')
if bad: sys.exit('ไม่ผ่าน: '+' / '.join(bad))
