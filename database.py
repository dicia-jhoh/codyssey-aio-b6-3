"""DB 연결 한 곳 — 엔진·세션 공장·모델의 부모 클래스·요청마다 세션을 빌려주는 의존성.

모델·저장소·라우터가 전부 여기서 가져다 쓴다. DB 주소를 바꾸려면 이 파일(또는
환경변수 DATABASE_URL)만 고치면 된다.
"""

import os
from collections.abc import Iterator
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

BASE_DIR = Path(__file__).resolve().parent

# 기본값 = 프로젝트 폴더의 database.db. 어느 폴더에서 서버를 켜도 같은 파일을 쓰도록
# 절대경로로 만든다. 테스트는 DATABASE_URL 로 임시 파일을 줘서 내 데이터를 건드리지 않는다.
DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{BASE_DIR / 'database.db'}")


def connect_args_for(url: str) -> dict:
    """SQLite 전용 연결 옵션 — 다른 DB 드라이버에 넘기면 모르는 인자라 연결이 실패한다.

    SQLite 는 기본적으로 "만든 스레드에서만 써라"고 막는다. FastAPI 는 def 라우터를
    스레드풀에서 돌리므로 이 검사를 끈다(세션은 요청마다 새로 만들어 공유하지 않는다).
    """
    return {"check_same_thread": False} if url.startswith("sqlite") else {}


engine = create_engine(DATABASE_URL, connect_args=connect_args_for(DATABASE_URL))


@event.listens_for(Engine, "connect")
def _sqlite_foreign_keys_on(dbapi_conn, _record) -> None:
    """SQLite 는 외래키 검사가 기본으로 꺼져 있다 — 켜야 ondelete=RESTRICT/CASCADE 가 실제로 지켜진다."""
    if type(dbapi_conn).__module__.startswith("sqlite3"):
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """모든 ORM 모델의 부모. Base.metadata 가 테이블 목록을 모은다."""


def get_db() -> Iterator[Session]:
    """요청 하나에 세션 하나 — Depends(get_db) 로 주입하고, 응답이 끝나면 반드시 닫는다."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
