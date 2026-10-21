"""database.db 안을 직접 들여다본다 — 서버를 거치지 않고 표준 라이브러리 sqlite3 로.

실행: python3 show_db.py        (Windows 는 python show_db.py)
웹 화면에서 쓴 글이 정말 파일(DB)에 저장됐는지 확인하는 용도다.
"""

import sqlite3
import sys
from contextlib import closing
from pathlib import Path

DB = Path(__file__).resolve().parent / "database.db"


def main() -> int:
    if not DB.exists():
        print("database.db 가 아직 없다 — 서버(uvicorn main:app)를 한 번 켜면 생긴다.")
        return 1
    with closing(sqlite3.connect(DB)) as conn:  # sqlite3 의 with 는 커밋만 하고 닫지 않는다
        rows = conn.execute(
            "SELECT id, title, author, created_at FROM posts ORDER BY id"
        ).fetchall()
    print(f"{DB.name} · posts 테이블 {len(rows)}줄")
    for post_id, title, author, created_at in rows:
        print(f"{post_id:>3} | {title} | {author} | {created_at[:19]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
