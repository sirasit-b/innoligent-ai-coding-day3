"""Write the API's OpenAPI spec to openapi.json in the repo root.

Run from the repo root:  python scripts/export_openapi.py
"""
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "openapi.json"


def render(app) -> str:
    return json.dumps(app.openapi(), indent=2, ensure_ascii=False) + "\n"


def main():
    # app.main creates its database at import time; point it at a temp file
    # so exporting the spec does not create or touch sales.db.
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["DB_PATH"] = os.path.join(tmp, "export.db")
        sys.path.insert(0, str(ROOT))
        from app.main import app
        OUT.write_text(render(app), encoding="utf-8")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
