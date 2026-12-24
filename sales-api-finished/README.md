# Sales API (training)

บันทึกยอดขายและดูรายการขาย ใช้ในวันที่ 3 ของหลักสูตร AI Coding Agents

```
pip install -r requirements.txt
uvicorn app.main:app --reload
pytest -q
```

## รายงานยอดขายรายวัน

```
GET /reports/daily?start=2026-12-01&end=2026-12-03
```

```json
[
  {"date": "2026-12-01", "orders": 3, "items": 7, "revenue": 10500.0},
  {"date": "2026-12-02", "orders": 1, "items": 2, "revenue": 3000.0}
]
```

- `start` และ `end` ต้องส่งทั้งคู่ รูปแบบ `YYYY-MM-DD` นับรวมวันแรกและวันสุดท้าย
- ตัดวันตามเวลาไทย (UTC+7) เช่น ขายตอน 00:30 น. วันที่ 2 นับเป็นวันที่ 2
- นับทุกรายการ ไม่สนว่าจ่ายเงินแล้วหรือยัง (`paid`)
- `orders` = จำนวนรายการ, `items` = จำนวนชิ้นรวม, `revenue` = ผลรวม `qty * price`
- วันที่ไม่มียอดขายจะไม่แสดง
- `start` มากกว่า `end` ได้ 400, วันที่ผิดรูปแบบหรือไม่ส่งได้ 422
