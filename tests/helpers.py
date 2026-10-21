"""테스트 도우미 — 진짜 uvicorn 서버를 띄우고 표준 라이브러리 urllib 로 요청한다.

FastAPI 의 TestClient 는 httpx 가 있어야 돌아간다. 이 과제는 의존성을 허용 목록
(핵심 5개 + itsdangerous·bcrypt)으로 묶었으므로, 테스트도 그 밖의 패키지 없이
"브라우저가 하듯" 실제 HTTP 요청으로 확인한다. 로그인 쿠키는 http.cookiejar 가 들고 다닌다.
"""

import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from http.cookiejar import CookieJar
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# 8000 은 사람이 띄워 둔 서버와 부딪힐 수 있어 테스트는 다른 포트를 쓴다.
DEFAULT_TEST_PORT = 8014


@dataclass
class Response:
    status: int
    headers: dict[str, str]
    body: str


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """303 을 따라가지 않는다 — 리다이렉트 응답 자체(상태 코드·Location)를 검사하려고."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _port_in_use(port: int) -> bool:
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) == 0


class LiveServer:
    """임시 DB 파일을 가진 서버 하나. start() → 테스트 → stop()(항상)."""

    def __init__(self, port: int | None = None) -> None:
        self.port = port or int(os.environ.get("TEST_PORT", DEFAULT_TEST_PORT))
        self.base = f"http://127.0.0.1:{self.port}"
        self.tmpdir = Path(tempfile.mkdtemp(prefix="board-test-"))
        self.db_path = self.tmpdir / "test.db"
        self.proc: subprocess.Popen | None = None

    def start(self) -> None:
        # 어떤 이유로 실패하든 stop() 으로 정리한다 — setUpModule 이 실패하면
        # tearDownModule 은 불리지 않아 임시 폴더·서버 프로세스가 남기 때문이다.
        try:
            self._start()
        except BaseException:
            self.stop()
            raise

    def _start(self) -> None:
        if _port_in_use(self.port):
            raise RuntimeError(f"{self.port} 포트를 이미 누가 쓰고 있다 — TEST_PORT 로 바꿔서 돌린다")
        env = {**os.environ, "DATABASE_URL": f"sqlite:///{self.db_path}"}
        self.proc = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "main:app", "--port", str(self.port),
             "--log-level", "warning"],
            cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            if self.proc.poll() is not None:
                raise RuntimeError(f"서버가 바로 꺼졌다:\n{self.proc.stdout.read()}")
            if _port_in_use(self.port):
                return
            time.sleep(0.1)
        raise RuntimeError("서버가 20초 안에 뜨지 않았다")

    def stop(self) -> None:
        if self.proc is not None and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()
        if self.proc is not None and self.proc.stdout:
            self.proc.stdout.close()
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def client(self) -> "Client":
        """새 브라우저 하나 — 쿠키 상자가 따로라 로그인 상태가 테스트끼리 섞이지 않는다."""
        return Client(self.base)


class Client:
    """쿠키를 기억하는 작은 브라우저. 303 은 따라가지 않고 응답 그대로 돌려준다."""

    def __init__(self, base: str) -> None:
        self.base = base
        self.cookies = CookieJar()
        self.opener = urllib.request.build_opener(
            _NoRedirect, urllib.request.HTTPCookieProcessor(self.cookies)
        )

    def request(self, method: str, path: str, data: dict | None = None,
                headers: dict | None = None) -> Response:
        body = urllib.parse.urlencode(data).encode() if data is not None else None
        # 한글 검색어 등 ASCII 밖 글자는 브라우저처럼 %XX 로 바꿔 보낸다(이미 바뀐 % 는 그대로)
        url = self.base + urllib.parse.quote(path, safe="/?&=%")
        req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
        try:
            with self.opener.open(req, timeout=10) as resp:
                return Response(resp.status, dict(resp.headers), resp.read().decode())
        except urllib.error.HTTPError as err:  # 3xx(따라가지 않음)·4xx·5xx 도 응답으로 돌려준다
            with err:
                return Response(err.code, dict(err.headers), err.read().decode())

    def get(self, path: str) -> Response:
        return self.request("GET", path)

    def post(self, path: str, data: dict | None = None, headers: dict | None = None) -> Response:
        return self.request("POST", path, data if data is not None else {}, headers)

    def login(self, username: str = "demo", password: str = "demo1234") -> Response:
        res = self.post("/login", {"username": username, "password": password})
        assert res.status == 303, (res.status, res.body[:200])
        return res
