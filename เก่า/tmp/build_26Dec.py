# แก้จาก tmp/backup_26Dec -> output/pdf (รันจากโฟลเดอร์หลัก: python -X utf8 -I tmp/build_26Dec.py)
import re,html
B='tmp/backup_26Dec/'; O='output/pdf/'
rd=lambda f:open(f,encoding='utf-8',newline='').read()
def wr(f,s): open(f,'w',encoding='utf-8',newline='').write(s)
def sub(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:80]); return s.replace(a,b)
FULL='การพัฒนาทุ่นวัดความเค็มและออกซิเจนในน้ำ เพื่อแจ้งเตือนความเสี่ยงแก่ผู้เลี้ยงหอยแมลงภู่'
SHORT='ทุ่นวัดความเค็มและออกซิเจนในน้ำ'
OLD='ทุ่นเฝ้าระวังระดับแพ'
# ---- คำตอบฟอร์ม
t=rd(B+'OEC-Form-Answers-20Dec.txt').replace('\r\n','\n')
T=[
('เราจะทำ “ทุ่นเฝ้าระวังระดับแพ” ให้ผู้เลี้ยงหอยแมลงภู่ใน','เราจะพัฒนาทุ่นวัดความเค็มและออกซิเจนในน้ำ เพื่อแจ้งเตือนความเสี่ยงแก่ผู้เลี้ยงหอยแมลงภู่ใน'),
('แล้วส่ง LINE บอกว่าน้ำชั้นไหนเริ่มมีปัญหาและควรทำอะไร','แล้วส่ง LINE บอกว่าน้ำชั้นไหนแย่และควรทำอะไร'),
('แล้วบอกวิธีรับมือตามแบบที่เลี้ยง','แล้วบอกวิธีรับมือแยกกันสำหรับแบบแขวนเชือกและแบบปักหลัก'),
('แล้วแยกคำแนะนำตามแบบที่เลี้ยง แบบแขวนเชือกให้ดูหอยปลายเชือกก่อน','ต่อด้วยสิ่งที่ควรทำ ถ้าเลี้ยงแบบแขวนเชือก ให้ดูหอยปลายเชือกก่อน'),
('แบบปักหลักย้ายหอยไม่ได้ ให้ดูหอยที่ได้ขนาดและโทรถามประมงอำเภอก่อนเก็บ','ถ้าเลี้ยงแบบปักหลักซึ่งย้ายหอยไม่ได้ ให้ดูหอยที่ได้ขนาดและโทรถามประมงอำเภอก่อนเก็บ คำแนะนำนี้เป็นร่างแรก ผู้เลี้ยงจะช่วยแก้ให้ตรงกับวิธีที่ทำได้จริง'),
('เดือนมีนาคม–พฤษภาคมจะทดสอบในถังแล้วติดทุ่น 1–2 ลูกที่แพจริง','เดือนมีนาคม–พฤษภาคมจะลองทุ่นในถังน้ำทะเลบนฝั่งก่อน ดูว่าน้ำไม่รั่วเข้า วัดค่าตรง และส่ง LINE ได้ แล้วจึงผูกทุ่น 1–2 ลูกที่แพจริง'),
]
for a,b in T: t=sub(t,a,b)
wr(O+'OEC-Form-Answers-20Dec.txt',t)
parts=re.split(r'(?m)^\d\. .*\n',t)[1:]
paras=[[p.strip() for p in x.strip().split('\n\n')] for x in parts]
cnt=[len(re.sub(r'\s','',x)) for x in parts]; print(cnt); assert [len(p) for p in paras]==[5,9,7]
W=['เชือกเส้นเดียวกัน','ปลายเชือก','ผู้เลี้ยง','อ่างศิลา','คลองตำหรุ','ออกซิเจน','แพลงก์ตอนบลูม','มหาวิทยาลัยบูรพา','ประมงอำเภอ','คำเตือน','โลหะหนัก','หัววัด','ห้องแล็บ','สารแขวนลอย','ความเค็ม','ความลึก']
rx=re.compile('('+'|'.join(sorted(map(re.escape,W),key=len,reverse=True))+r'|\d[\d,.–]* (?:mg/L|ppt|เมตร|แปลง|บาท|ลูก|ราย|ฟาร์ม|คน|ครั้ง|แพ|ไร่|นาที|น\.|ชั่วโมง|เดือน)|\d ใน \d+ (?:ครั้ง|คน))')
par=lambda p:'<p>'+rx.sub(r'<span class="keep">\1</span>',html.escape(p,quote=False))+'</p>'
s=rd(B+'OEC-Form-Answers-20Dec.html')
arts=re.findall(r'<article class="body">.*?</article>',s,flags=re.S); assert len(arts)==3
for a,ps in zip(arts,paras): s=sub(s,a,'<article class="body">'+''.join(map(par,ps))+'</article>')
for o,n in zip(('1,357','2,441','2,281'),cnt):
    s=sub(s,o+' ตัวอักษร',f'{n:,} ตัวอักษร')
s=sub(s,'<strong>'+OLD+'</strong>','<strong style="font-size:34px;line-height:1.05">'+FULL.replace(' ','<br>')+'</strong>')
s=sub(s,'--body-size:21.6px;--para:9px;--lead:1.2"','--body-size:21.2px;--para:8px;--lead:1.18"')
s=s.replace(OLD,SHORT); wr(O+'OEC-Form-Answers-20Dec.html',s)
# ---- สไลด์
s=rd(B+'OEC-Raft-Buoy-Sarabun-20Dec.html')
S=[
('<h1>ทุ่นเฝ้าระวัง<br><span>ระดับแพ</span></h1>','<h1>การพัฒนาทุ่นวัด<br>ความเค็มและ<br>ออกซิเจนในน้ำ<br><span>เพื่อแจ้งเตือนความเสี่ยง<br>แก่ผู้เลี้ยงหอยแมลงภู่</span></h1>'),
('วัดออกซิเจนและความเค็มใต้แพ<br>แล้วส่ง LINE บอกผู้เลี้ยงหอยแมลงภู่<br>ว่าน้ำชั้นไหนเริ่มมีปัญหา','ผูกทุ่นไว้ข้างแพ แล้วส่ง LINE บอกว่า<br>น้ำชั้นไหนเริ่มแย่ และควรทำอะไรกับหอย'),
('<br><b>ทุ่นของเราวัดที่แพ</b> บอกว่าน้ำชั้นไหนเริ่มแย่<br>และควรทำอะไรตามแบบที่เลี้ยง</p>','<br><b>ทุ่นของเราวัดที่แพ</b> แล้วบอกว่าน้ำชั้นไหนแย่และควรทำอะไร<br><b>แบบแขวนเชือก</b> ยกหรือหย่อนเชือกหนีน้ำชั้นที่แย่<br><b>แบบปักหลัก</b> ดูหอยที่ได้ขนาด แล้วถามประมงอำเภอก่อนเก็บ<br>ผู้เลี้ยงช่วยแก้คำแนะนำให้ตรงกับที่ทำได้จริง</p>'),
('ทุ่นวัดน้ำทุก 15 นาที แล้วเตือนตามวิธีเลี้ยงหอย','ทุ่นวัดน้ำทุก 15 นาที แล้วบอกว่าควรทำอะไรกับหอย'),
('<h3>ทดสอบในถังแล้วติดทุ่น 1–2 ลูกที่แพจริง</h3>','<h3>ลองในถังน้ำทะเลก่อน แล้วผูก 1–2 ลูกที่แพจริง</h3>\n      <p>ในถังดูว่าน้ำไม่รั่วเข้าทุ่น วัดค่าตรง และส่ง LINE ได้</p>'),
]
for a,b in S: s=sub(s,a,b)
s=s.replace(OLD,SHORT)
i=s.index('</style>')
s=s[:i]+'''/* แก้ชื่อโครงการ 26 ธ.ค. */
h1{font-size:66px;line-height:.98}
h1 span{font-size:50px;line-height:1.02;display:block;margin-top:12px}
.coverText.hasTeam h1{font-size:62px}
.lede,.coverText.hasTeam .lede{font-size:31px;margin-top:24px}
.scaleImpact{margin:20px 0 18px}
.issue .explain{margin-top:16px}
.pilot .route{margin-top:16px}
.plan article{padding-top:11px;margin-top:11px}
.tests td{padding:4.5px 0}
'''+s[i:]
wr(O+'OEC-Raft-Buoy-Sarabun-20Dec.html',s)
# ---- ผังแหล่งข้อมูล
m=rd(B+'ผังแหล่งข้อมูล.html'); print('map',m.count(OLD)); wr(O+'ผังแหล่งข้อมูล.html',m.replace(OLD,SHORT))
for f in('OEC-Raft-Buoy-Sarabun-20Dec.html','OEC-Form-Answers-20Dec.html','OEC-Form-Answers-20Dec.txt','ผังแหล่งข้อมูล.html'):
    x=rd(O+f); assert not re.search('ระดับแพ|ตามแบบที่เลี้ยง|ทดสอบในถัง',x),f
