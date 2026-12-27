M="$(cygpath -m $TEMP/m1)"; N=tmp/draft_court2
cp $N/OEC-Raft-Buoy-Sarabun-20Dec.html "$M/slide.html"; cp $N/OEC-Form-Answers-20Dec.html "$M/form.html"; cp $N/ผังแหล่งข้อมูล.html "$M/map.html"
python -X utf8 -c "
import sys;M=sys.argv[1];s=open(M+'/slide.html',encoding='utf-8').read();a='{\"team\":\"\",\"school\":\"\",\"local\":\"\",\"fund\":\"\"}';assert s.count(a)==1
open(M+'/team.html','w',encoding='utf-8').write(s.replace(a,a.replace('\"team\":\"\"','\"team\":\"ทดสอบชื่อทีมยาวพอสมควร\"').replace('\"school\":\"\"','\"school\":\"โรงเรียนทดสอบชื่อยาววิทยาคม อำเภอเมืองชลบุรี\"')))" "$M"
for n in slide form map team; do rm -f "$M/${n:?}.pdf"; "/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless --disable-gpu --user-data-dir="$M/p_${n:?}" --no-pdf-header-footer --virtual-time-budget=5000 --print-to-pdf="$M/${n:?}.pdf" "file:///$M/${n:?}.html" 2>/dev/null & done; wait
for n in slide form map team; do for i in $(seq 25); do [ -s "$M/${n:?}.pdf" ] && break; sleep 1; done; done; sleep 1
D=/c/Users/USER/AppData/Local/Temp/claude/s/058127803180/scratchpad/debate; python -X utf8 $D/shot.py "$M"; python -X utf8 $D/over.py "$M"
python -X utf8 -c "
import pymupdf as F,sys
for n in('map','team'):
    d=F.open(sys.argv[1]+f'/{n}.pdf');print(n,len(d));d[0].get_pixmap(dpi=80).save(sys.argv[1]+f'/z_{n}.png')" "$M"
