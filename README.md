# INNOLIGENT · AI Coding Agents วันที่ 3

โค้ด คำสั่ง และ Prompt ทั้งหมดจากสไลด์ AI Coding Agents with Claude Code วันที่ 3 (INNOLIGENT In-house Training)

| โฟลเดอร์ / ไฟล์ | คืออะไร |
|---|---|
| `sales-api-start/` | Sales API ชุดเริ่มต้น ใช้ทำ Workshop |
| `sales-api-finished/` | ชุดที่ทำเสร็จแล้ว มีรายงานยอดขายรายวัน, Test, Postman, `openapi.json`, `CLAUDE.md`, `AGENTS.md`, `TODO.md` |
| `examples/` | ตัวอย่าง User Story, Sequence Diagram, Subagent ตรวจ security, Hook และ CI review |
| `COMMANDS.md` | ทุกคำสั่งและ Prompt ที่ต้องพิมพ์ เรียงตามลำดับในสไลด์ พร้อมผลลัพธ์ที่ควรเห็น |

## เริ่มต้น (Windows PowerShell)

```powershell
git clone https://github.com/sirasit-b/innoligent-ai-coding-day3.git C:\lab\day3
Copy-Item C:\lab\day3\sales-api-start C:\lab\sales-api -Recurse
cd C:\lab\sales-api
git init -b main; git add -A; git commit -m "Sales API starter"
Copy-Item .env.example .env
pip install -r requirements.txt
python -m pytest -q
claude
```

> ถ้ามีโฟลเดอร์ `C:\lab\sales-api` อยู่แล้ว ให้ใช้ชื่ออื่น เช่น `C:\lab\sales-api-day3`

## ต้องมีอะไรบ้าง

- Python 3.10 ขึ้นไป, Git, VS Code
- Claude Code และบัญชีที่ใช้งานได้
- ถ้าจะลองครบทุกตัวอย่าง: Node.js (Newman), Postman, Codex CLI

## ข้อควรระวัง

- ไฟล์ `.env` ใส่ค่าปลอมเท่านั้นระหว่างเรียน และห้าม commit ขึ้น Git
- ไฟล์ใน `examples/` ยังไม่ทำงานเอง ต้องคัดลอกไปวางในโปรเจกต์ก่อน เช่น นำเนื้อหา `settings.hooks.json` ไปรวมใน `.claude/settings.json`
