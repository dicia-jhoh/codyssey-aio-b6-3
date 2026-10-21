"""테스트 도우미 자체 검사 — OCR 리뷰 지적(시작 실패 시 임시 폴더가 남던 문제) 재현 테스트."""

import socket
import unittest

from tests.helpers import LiveServer


class LiveServerCleanupTest(unittest.TestCase):
    def test_failed_start_removes_temp_dir(self):
        with socket.socket() as blocker:  # 아무 빈 포트를 먼저 차지해 둔다
            blocker.bind(("127.0.0.1", 0))
            blocker.listen()
            server = LiveServer(port=blocker.getsockname()[1])
            with self.assertRaises(RuntimeError):
                server.start()
        self.assertFalse(server.tmpdir.exists())


if __name__ == "__main__":
    unittest.main()
