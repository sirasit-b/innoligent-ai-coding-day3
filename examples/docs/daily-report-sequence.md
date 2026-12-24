# Sequence Diagram

```mermaid
sequenceDiagram
  Manager->>Web: เปิดหน้ารายงาน
  Web->>Sales API: GET /reports/daily?start=..&end=..
  Sales API->>Database: SELECT ... GROUP BY date
  Database-->>Sales API: rows
  Sales API-->>Web: [{date, orders, items, revenue}]
```
