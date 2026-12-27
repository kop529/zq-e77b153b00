from pathlib import Path
import json,io
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject
out=Path('../../../output/pdf/OEC-Form-Answers.pdf')
doc=PdfReader('typeset.pdf')
layout=json.loads(Path('print-layout.json').read_text())
assert len(doc.pages)==len(layout)==3
writer=PdfWriter()
writer.add_metadata({'/Title':'ทุ่นเฝ้าระวังระดับแพ | คำตอบใบสมัคร 3 ข้อ', '/Subject':'OEC Hackathon Season 3','/Author':'ทุ่นเฝ้าระวังระดับแพ'})
for idx,(p,pos) in enumerate(zip(doc.pages,layout)):
 w,h=float(p.mediabox.width),float(p.mediabox.height)
 target=writer.add_page(p)
 buf=io.BytesIO()
 a=Canvas(buf,pagesize=(w,h),pageCompression=1)
 for key,wt,col,bottom in [('header',1.08,'#006960',False),('tools',.6,'#b5ceca',True),('footer',.6,'#b5ceca',False)]:
  x,y,b,l=pos[key]
  t=h-.75*(y+(l if bottom else 0))
  a.setStrokeColor(HexColor(col));a.setLineWidth(wt);a.line(x*.75,t,(x+b)*.75,t)
 a.showPage();a.save();buf.seek(0)
 layers=PdfWriter(clone_from=PdfReader(buf))
 layer=layers.pages[0]
 graph=layer.get_contents()
 graph.operations=[(params,op) for params,op in graph.operations if op not in (b'BT',b'Tf',b'ET',b'TL')]
 layer.replace_contents(graph)
 layer['/Resources'].pop('/Font',None)
 target.merge_page(layer,over=True)
 writer.add_outline_item(str(idx+1)+'. '+['ปัญหาในชุมชน','แนวคิดและการวัดผล','แผนการนำไปใช้จริง'][idx],idx)
with out.open('wb') as f:writer.write(f)
print(out.resolve(),out.stat().st_size)
