from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader, PdfWriter
import json,io
root=Path(__file__).resolve().parents[3]
out=root/'output/pdf'
ink,teal,red,rule='#082F39','#006961','#C84718','#B4C9C6'
for mode,title,name in [('table','ตารางสรุปข้อมูลใบสมัคร','OEC-Application-Checklist'),('answers','ร่างคำตอบใบสมัคร','OEC-Application-Answers')]:
 layout=json.loads(Path(mode+'-layout.json').read_text())
 doc=PdfReader(mode+'-type.pdf')
 assert len(layout)==len(doc.pages)
 writer=PdfWriter()
 writer.add_metadata({'/Title': title+' | ทุ่นเฝ้าระวังระดับแพ','/Author':'OEC Hackathon Season 3 | ทุ่นเฝ้าระวังระดับแพ','/Subject':'อ่างศิลาและคลองตำหรุ จังหวัดชลบุรี'})
 for i,(page,L) in enumerate(zip(doc.pages,layout)):
  W,H=float(page.mediabox.width),float(page.mediabox.height)
  buff=io.BytesIO()
  c=Canvas(buff,pagesize=(W,H),pageCompression=1)
  c.scale(0.75,0.75)
  h=H/0.75
  x,t,w,hh=L["header"]
  def line(y,color=rule,weight=1):
   c.setStrokeColor(HexColor(color));c.setLineWidth(weight);c.line(x,h-y,x+w,h-y)
  c.setFillColor(HexColor(red))
  c.circle(x+6,h-t-hh/2+0.7,5.25 if mode=='table' else 4.6,stroke=0,fill=1)
  if L['pic']:
   a,b,d,e=L['pic']
   c.drawImage(str(Path('kit-print.jpg') if Path('kit-print.jpg').exists() else root/'output/imagegen/kit.png'),a,h-b-e,width=d,height=e,mask='auto')
   for j,(_,y,_,ht) in enumerate(L['rows']):
    line(y,teal if j<=1 else rule,2 if j==0 else 1)
   line(y+ht,teal,1.6)
   for a,b,d,e in L['ticks']:
    c.setLineCap(1);c.setLineJoin(1)
    c.setStrokeColor(HexColor(teal));c.setLineWidth(2.9)
    p=c.beginPath()
    p.moveTo(a+1,h-b-11)
    p.lineTo(a+6.5,h-b-16)
    p.lineTo(a+17,h-b-4)
    c.drawPath(p)
  else:
   a,b,d,e=L['topic'];line(b,teal,1.6);line(b+e)
   line(L['footer'][1]-12)
  c.showPage();c.save();buff.seek(0)
  layer=PdfReader(buff).pages[0]
  graphics=layer.get_contents()
  graphics.operations=[(values,op) for values,op in graphics.operations if op not in (b'BT', b'Tf', b'TL',b'ET')]
  layer.replace_contents(graphics)
  layer['/Resources'].pop('/Font',None)
  page.merge_page(layer,over=False)
  writer.add_page(page)
 dest=out/(name+'.pdf')
 with dest.open("wb") as f:writer.write(f)
 print(dest,dest.stat().st_size)
