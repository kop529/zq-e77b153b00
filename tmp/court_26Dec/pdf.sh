M="$(cygpath -m $TEMP/m1)"; mkdir -p "$M"; cp output/pdf/สรุปศาล_แก้ใบสมัครไหม.html "$M/court.html"; rm -f "$M/court.pdf"
"/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless --disable-gpu --user-data-dir="$M/p_court" --no-pdf-header-footer --virtual-time-budget=5000 --print-to-pdf="$M/court.pdf" "file:///$M/court.html" 2>/dev/null
for i in $(seq 30); do [ -s "$M/court.pdf" ] && break; sleep 1; done; sleep 1
python -X utf8 -c "
import pymupdf as F,sys
d=F.open(sys.argv[1]+'/court.pdf');print(len(d),{f[3] for p in d for f in p.get_fonts()})
for i,p in enumerate(d):p.get_pixmap(dpi=90).save(f'{sys.argv[1]}/z_court{i+1}.png')" "$M"
