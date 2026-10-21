"""처음 켤 때 넣는 예시 데이터 — 회원이 한 명도 없을 때만 들어간다(다시 켜도 중복되지 않는다).

테스트 계정(README 에도 적었다):
    demo   / demo1234    — 김코디 (반납완료 기록 1건, 게시글 1건)
    friend / friend1234  — 이세이 (대여중 1건 — 「SQL 은 표로 생각한다」, 기한 지남)
"""

from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from auth.security import hash_password
from models import Book, Loan, LoanStatus, Member, Post

DEMO_ACCOUNTS = [("demo", "김코디", "demo1234"), ("friend", "이세이", "friend1234")]
BOOKS = [
    ("처음 만나는 FastAPI", "한동아"),
    ("SQL 은 표로 생각한다", "박테이블"),
    ("그림으로 보는 네트워크", "최패킷"),
    ("알고리즘 산책", "정순서"),
]


def seed_if_empty(db: Session) -> bool:
    if db.query(Member).first() is not None:
        return False
    demo, friend = (Member(username=u, name=n, password_hash=hash_password(p))
                    for u, n, p in DEMO_ACCOUNTS)
    books = [Book(title=t, author=a) for t, a in BOOKS]
    db.add_all([demo, friend, *books])
    now = datetime.now()
    db.add_all([
        # 이세이가 20일 전에 빌려 아직 안 돌려준 책 — "대여중(남이 빌림)"·"연체" 화면용
        Loan(member=friend, book=books[1], status=LoanStatus.BORROWED,
             borrowed_at=now - timedelta(days=20), due_at=now - timedelta(days=6)),
        # 김코디가 빌렸다가 돌려준 책 — "반납완료" 이력 화면용
        Loan(member=demo, book=books[3], status=LoanStatus.RETURNED,
             borrowed_at=now - timedelta(days=10), due_at=now + timedelta(days=4),
             returned_at=now - timedelta(days=3)),
        Post(author=demo, title="동아리 책장 이용 안내",
             content="책은 한 사람이 3권까지, 14일 동안 빌릴 수 있어요.\n다 읽으면 [반납] 을 눌러 주세요.",
             created_at=now, updated_at=now),
    ])
    db.commit()
    return True
