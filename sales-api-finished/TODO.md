# TODO: API รายงานยอดขายรายวัน (`GET /reports/daily`)

ข้อตกลง: `GET /reports/daily?start=YYYY-MM-DD&end=YYYY-MM-DD` → `[{date, orders, items, revenue}]`
นับทุกรายการ (ไม่กรอง `paid`) ตัดวันตามเวลาไทย UTC+7 วันที่ไม่มียอดขายไม่แสดง

## เฟส 0 — เตรียมงาน
- [x] สร้าง branch `feat/daily-sales-report`
- [x] สร้าง `TODO.md`
- [x] ⏸ ผู้ใช้ตรวจเฟส 0

## เฟส 1 — Endpoint หลัก
- [x] แก้ `pytest.ini` เพิ่ม `pythonpath = .` ให้ `pytest -q` หา package `app` เจอ
- [x] เพิ่ม `GET /reports/daily` ใน `app/main.py`
- [x] เทส: ไม่มีข้อมูล → `[]`
- [x] เทส: ขาย 2 รายการวันนี้ → 1 แถว ตัวเลขถูก
- [x] `pytest -q` ผ่าน
- [x] ⏸ ผู้ใช้ตรวจเฟส 1

## เฟส 2 — Validation และ edge cases
- [x] `start > end` → 400
- [x] เทส: หลายวัน แยกแถว เรียงวันที่
- [x] เทส: ขอบเขตเวลาไทย (17:30 UTC → วันถัดไป)
- [x] เทส: ข้อมูลนอกช่วงไม่ถูกนับ ขอบ start/end นับรวม
- [x] เทส: `start > end` → 400, วันที่ผิดรูปแบบ/ไม่ส่ง → 422
- [x] `pytest -q` ผ่าน
- [x] ⏸ ผู้ใช้ตรวจเฟส 2

## เฟส 3 — เอกสารและปิดงาน
- [x] อัปเดต `README.md`
- [x] อัปเดต `CLAUDE.md` (Architecture)
- [x] `pytest -q` รอบสุดท้าย + ลองดูที่ `/docs`
- [ ] ⏸ ผู้ใช้ตรวจเฟส 3 (push/PR เมื่อผู้ใช้สั่งเท่านั้น)
