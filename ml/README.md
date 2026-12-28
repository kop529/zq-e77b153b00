# ML คาดการณ์ออกซิเจนล่วงหน้า 6 ชั่วโมง (27 ธ.ค. 2569)
รันจากโฟลเดอร์ ml ด้วย `python -X utf8 -I ชื่อไฟล์` (fetch_pcd.py และ peek.py รันจาก ml/raw)
1. ckan.py, fetch_pcd.py, fetch2.py, fetch3.py  ค้นและดาวน์โหลดจาก data.go.th ลง raw/
2. load_river.py -> clean_river.py  รวมและคัดข้อมูลแม่น้ำบางปะกง | weather.py  อากาศและน้ำท่า
3. select_river.py  เลือกตัวแปรด้วยปี 2565 | final_river.py  โมเดลสุดท้ายและผลปี 2568 (model_do6h.json) | alarm.py  ผลถ้าใช้เตือน
4. load_sea.py -> wx_sea.py -> model_sea.py  ข้อมูลทะเล 927 ครั้ง ความเค็มและออกซิเจน
5. fig.py, make_pdf.py  รูปและ PDF สรุป (รันจากโฟลเดอร์หลัก)
ข้อจำกัด: เทรนจากแม่น้ำ ไม่ใช่แพหอย ต้องเทรนซ้ำด้วยข้อมูลทุ่น

compare_algo.py  เทียบ Ridge / Random Forest / XGBoost / CatBoost (ต้อง pip install xgboost catboost)
feature_why.py  หลักฐานว่าทำไมเลือก feature นี้ | salinity_river.py  ลองทายความเค็มแม่น้ำ (ยังไม่อยู่ในใบสมัคร)
