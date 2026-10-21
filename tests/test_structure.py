"""구조·제약 검사 — 서버 없이 파일만 읽어서 과제 제약을 지켰는지 확인한다."""

import ast
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# 핵심 5개 + 인증용(과제 허용 목록: python-jose·passlib·bcrypt·itsdangerous·starlette 중 고른 것)
ALLOWED_PACKAGES = {"fastapi", "uvicorn", "sqlalchemy", "jinja2", "python-multipart",
                    "itsdangerous", "bcrypt"}
# fastapi 가 스스로 끌고 오는 패키지(starlette·pydantic)는 새로 "추가"한 의존성이 아니다.
ALLOWED_IMPORTS = {"fastapi", "starlette", "pydantic", "uvicorn", "sqlalchemy", "jinja2",
                   "itsdangerous", "bcrypt"}
LOCAL = {"database", "models", "schemas", "repositories", "services", "routers", "templating",
         "main", "tests", "auth", "seed"}


def _app_sources() -> list[Path]:
    return [p for p in ROOT.rglob("*.py")
            if ".venv" not in p.parts and "tests" not in p.parts]


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module.split(".")[0])
    return names


class StructureTest(unittest.TestCase):
    def test_required_folders_exist(self):
        for folder in ("auth", "routers", "services", "repositories", "models", "templates"):
            self.assertTrue((ROOT / folder).is_dir(), folder)

    def test_requirements_only_lists_allowed_packages(self):
        names = set()
        for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines():
            line = line.split("#")[0].strip()
            if line:
                names.add(re.split(r"[<>=!~\[ ]", line)[0].lower())
        self.assertEqual(names, ALLOWED_PACKAGES)

    def test_app_code_imports_only_stdlib_allowed_or_local(self):
        for path in _app_sources():
            for name in _imports(path):
                ok = name in sys.stdlib_module_names or name in ALLOWED_IMPORTS or name in LOCAL
                self.assertTrue(ok, f"{path.relative_to(ROOT)} 가 {name} 을 import 한다")

    def test_routers_never_touch_sqlalchemy(self):
        # 라우터는 서비스만 부른다 — DB 코드는 저장소에만 있어야 한다(레이어 분리)
        for path in (ROOT / "routers").glob("*.py"):
            self.assertNotIn("sqlalchemy", _imports(path), path.name)
            self.assertNotIn("repositories", _imports(path), path.name)

    def test_services_do_not_render_html(self):
        for path in (ROOT / "services").glob("*.py"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("TemplateResponse", text, path.name)
            self.assertNotIn("RedirectResponse", text, path.name)
            self.assertNotIn("request.session", text, path.name)  # 세션은 auth/ 와 라우터 몫

    def test_protected_routers_require_login(self):
        # /app 아래 라우터는 전부 라우터 단위로 Depends(require_login) 를 건다
        for name in ("dashboard", "books", "loans", "members", "posts"):
            text = (ROOT / "routers" / f"{name}.py").read_text(encoding="utf-8")
            self.assertRegex(text, r'prefix="/app[^"]*".*dependencies=\[Depends\(require_login\)\]',
                             name)

    def test_password_hash_never_plain(self):
        # 비밀번호는 bcrypt 해시로만 저장한다 — 모델에 password 원문 칸이 없다
        text = (ROOT / "models" / "member.py").read_text(encoding="utf-8")
        self.assertIn("password_hash", text)
        self.assertNotRegex(text, r"\bpassword: Mapped")

    def test_only_repositories_build_queries(self):
        for folder in ("routers", "services"):
            for path in (ROOT / folder).glob("*.py"):
                text = path.read_text(encoding="utf-8")
                self.assertIsNone(re.search(r"\bselect\(|\.query\(|\.commit\(", text), path.name)


if __name__ == "__main__":
    unittest.main()
