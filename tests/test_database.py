"""DB 연결 옵션 — OCR 리뷰 지적(SQLite 전용 옵션이 다른 DB 드라이버로 새던 문제) 재현 테스트."""

import unittest

from sqlalchemy import create_engine

from database import connect_args_for


class _StrictDBAPI:
    """모르는 키워드 인자를 받으면 TypeError — 실제 드라이버(pymysql 등)와 같은 반응."""

    paramstyle = "format"
    apilevel = "2.0"
    threadsafety = 1
    __version__ = "1.4.6"

    class Error(Exception):
        pass

    @staticmethod
    def connect(*, host=None, user=None, password=None, database=None, **unknown):
        if unknown:
            raise TypeError(f"unexpected {sorted(unknown)}")
        raise ConnectionRefusedError("stub — 여기까지 오면 옵션은 통과한 것")


class ConnectArgsTest(unittest.TestCase):
    def test_sqlite_gets_check_same_thread(self):
        self.assertEqual(connect_args_for("sqlite:///x.db"), {"check_same_thread": False})

    def test_other_backends_get_nothing(self):
        url = "mysql+pymysql://u:p@localhost/db"
        self.assertEqual(connect_args_for(url), {})
        engine = create_engine(url, connect_args=connect_args_for(url), module=_StrictDBAPI)
        with self.assertRaises(Exception) as ctx:
            engine.connect()
        self.assertNotIn("check_same_thread", str(ctx.exception))
        self.assertIn("stub", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
