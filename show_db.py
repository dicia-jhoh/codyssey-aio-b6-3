"""database.db 안을 직접 들여다본다 — 서버를 거치지 않고 표준 라이브러리 sqlite3 로.

실행: python3 show_db.py        (Windows 는 python show_db.py)
웹 화면에서 한 일(대여·반납·글)이 정말 파일(DB)에 저장됐는지, 관계(외래키)가 어떻게
들어갔는지 확인하는 용도다.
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
        members = conn.execute("SELECT id, username, name FROM members ORDER BY id").fetchall()
        books = conn.execute("SELECT id, title FROM books ORDER BY id").fetchall()
        # loans 는 회원·책 번호(외래키)만 갖고 있다 — JOIN 으로 이름을 붙여 본다
        loans = conn.execute(
            "SELECT l.id, m.name, b.title, l.status, l.borrowed_at, l.returned_at "
            "FROM loans l JOIN members m ON m.id = l.member_id JOIN books b ON b.id = l.book_id "
            "ORDER BY l.id"
        ).fetchall()
        posts = conn.execute(
            "SELECT p.id, p.title, m.name FROM posts p JOIN members m ON m.id = p.author_id "
            "ORDER BY p.id"
        ).fetchall()
    print(f"[members] {len(members)}명")
    for row in members:
        print(f"  {row[0]:>2} | {row[1]} | {row[2]}")
    print(f"[books] {len(books)}권")
    for row in books:
        print(f"  {row[0]:>2} | {row[1]}")
    print(f"[loans] {len(loans)}건")
    for lid, name, title, status, borrowed, returned in loans:
        back = returned[:16] if returned else "-"
        print(f"  {lid:>2} | {name} | {title} | {status} | 빌림 {borrowed[:16]} | 반납 {back}")
    print(f"[posts] {len(posts)}개")
    for row in posts:
        print(f"  {row[0]:>2} | {row[1]} | {row[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
