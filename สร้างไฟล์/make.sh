#!/bin/bash
# bash สร้างไฟล์/make.sh       สร้างฉบับร่างแล้วตรวจ ยังไม่แตะไฟล์ส่ง
# bash สร้างไฟล์/make.sh ส่ง    ทำเหมือนกัน แล้วคัดลอกไปไฟล์ส่ง/ และเอกสาร/ เมื่อตรวจผ่าน
set -e; cd "$(dirname "$0")/.."
D=สร้างไฟล์/ร่าง; S=ไฟล์ส่ง; M="$(cygpath -m "$TEMP/m1")"
python -X utf8 -I สร้างไฟล์/build.py $D/
python -X utf8 ml/make_pdf.py
bash สร้างไฟล์/render.sh & a=$!; bash ml/pdf.sh & b=$!; wait $a; wait $b
echo "ตรวจผ่าน ดูภาพทุกหน้าได้ที่ $M (z_*.png)"
[ "$1" = "ส่ง" ] || exit 0
cp $D/OEC-Form-Answers-20Dec.html $S/OEC-Form-Answers.html; cp "$M/form.pdf" $S/OEC-Form-Answers.pdf
cp $D/OEC-Form-Answers-20Dec.txt $S/คำตอบ_3ช่อง_คัดลอกไปวาง.txt; cp "$M/slide.pdf" $S/ไฟล์แนบ_ทุ่นวัดความเค็มและออกซิเจนที่แพหอย.pdf
cp "$M/court.pdf" เอกสาร/สรุป_ML.pdf; mkdir -p เอกสาร/ภาพสไลด์
for i in 1 2 3 4 5; do cp "$M/z_slide$i.png" เอกสาร/ภาพสไลด์/หน้า$i.png; done
echo "คัดลอกไปไฟล์ส่ง/ แล้ว"
