<div align="center">

# 📚 동아리 책장

### 로그인한 회원끼리 책을 빌리고 돌려주는 웹 서비스 — FastAPI · 세션 로그인 · SQLAlchemy 연관관계

![Mission](https://img.shields.io/badge/Mission-B6--3%20%C2%B7%20185014-222222)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.156-009688?logo=fastapi&logoColor=white)
![Auth](https://img.shields.io/badge/Auth-Session%20cookie%20%C2%B7%20bcrypt-6A1B9A)
![Models](https://img.shields.io/badge/Models-4%20%C2%B7%201%3AN%20%C3%973-D71F00)
![Tests](https://img.shields.io/badge/Tests-57%20passed-2E7D32)
![Bonus](https://img.shields.io/badge/Bonus-3%2F5-FF385C)

경남 AI/SW 기초 · 데이터베이스와 백엔드 · [B6-2 동네 게시판](#-b6-2-에서-무엇이-바뀌었나)에서 출발

| 로그인 전 | 로그인 후 |
|:---:|:---:|
| <img src="docs/screenshots/home_logged_out.png" alt="로그인 전 홈 — 로그인·회원가입 버튼만 보인다" width="400"> | <img src="docs/screenshots/home_logged_in.png" alt="로그인 후 홈 — 환영 문구와 로그아웃 버튼, 핵심 메뉴" width="400"> |

| 대여중 (상태 변경 전) | 반납완료 (상태 변경 후) |
|:---:|:---:|
| <img src="docs/screenshots/book_borrowed.png" alt="책을 빌린 직후 — 대여중 배지와 반납하기 버튼" width="400"> | <img src="docs/screenshots/book_returned.png" alt="반납 직후 — 대여 가능 배지와 이력의 반납완료" width="400"> |

</div>

---

## 🧒 쉽게 말하면

> 동아리방 책장에 책이 꽂혀 있고, 옆에 **대여 장부**가 놓여 있다. 책을 가져가려면 먼저 **회원증(로그인)** 을 보여 줘야 한다.
> 빌리면 장부에 「김코디 — 처음 만나는 FastAPI — 대여중」이라고 적고, 돌려주면 그 줄을 「반납완료」로 고친다.
> 이 서비스는 그 **회원증 검사 · 장부 쓰기 · 상태 고치기** 를 웹으로 옮긴 것이다.

| 동아리방 | 이 프로젝트 | 코드 |
|---|---|---|
| 🪪 회원증 보여 주기 | 로그인 → 세션 쿠키 발급 | `auth/session.py` `login()` |
| 🚪 회원만 들어가는 방 | `/app/...` 경로 — 회원증 없으면 로그인 화면으로 | `auth/dependencies.py` `require_login` |
| 👥 회원 명부 · 📘 책 목록 · 📒 대여 장부 · 📝 게시판 | 모델 4개 `Member` · `Book` · `Loan` · `Post` | `models/` |
| ✍️ 「대여중」→「반납완료」 고치기 | 상태 변경(핵심 비즈니스 기능) | `services/loan_service.py` |
| 🔐 비밀번호는 금고에 암호로 | bcrypt 해시만 저장 | `auth/security.py` |

> [!TIP]
> **처음이면 [준비물](#-준비물) → [따라 하기](#-따라-하기) 두 절만 보면 된다.** 테스트 계정은 `demo` / `demo1234` 다. 그 아래 1~9절은 과제 채점용 기록이다.

## 📚 목차
- 처음 하는 사람: [쉽게 말하면](#-쉽게-말하면) · [준비물](#-준비물) · [따라 하기](#-따라-하기) · [용어 사전](#-용어-사전)
- 제출 필수 항목: [버전](#️-버전) · [테스트 계정](#-테스트-계정) · [공개/보호 경로 표](#-공개보호-경로-정책) · [주요 기능 경로](#️-주요-기능-경로) · [세션을 고른 이유](#-인증-방식-세션을-고른-이유)
- 과제 기록: [1. 인증](#1-인증) · [2. 인가](#2-접근-제어인가) · [3. UI 변화](#3-인증-상태에-따른-ui-변화) · [4. 모델·연관관계](#4-도메인-모델-및-연관관계) · [5. 상태 변경](#5-핵심-비즈니스-기능--대여중--반납완료) · [6. 저장](#6-데이터-저장) · [7. 화면 흐름](#7-화면-흐름-통합) · [8. 코드 구조](#8-코드-구조) · [9. 제출물](#9-제출물-구성)
- 더 보기: [보너스](#-보너스) · [설명](#-설명) · [테스트](#-테스트) · [B6-2 에서 바뀐 것](#-b6-2-에서-무엇이-바뀌었나) · [이렇게 해석했다](#-이렇게-해석했다) · [코드 리뷰 기록](#-코드-리뷰ocr-기록)

## 🧰 준비물
아무것도 몰라도 된다. 아래만 있으면 된다.

| 필요한 것 | 어떻게 확인하나 | 없으면 |
|---|---|---|
| 💻 컴퓨터 1대 | Windows · macOS · Linux 아무거나 | — |
| ⌨️ 터미널(글자로 명령을 치는 창) | Windows: 시작 메뉴에서 `PowerShell` 검색 · macOS: `⌘ + Space` → `터미널` · Linux: `Ctrl + Alt + T` | 모든 컴퓨터에 이미 들어 있다 |
| 🐍 Python 3.10 이상 | 터미널에 `python3 --version`(Windows 는 `python --version`) → `Python 3.12.4` 처럼 3.10 이상이면 OK | [python.org](https://www.python.org/downloads/) 에서 받아 설치. Windows 는 설치 첫 화면의 **「Add python.exe to PATH」를 꼭 체크** |
| 🌐 웹 브라우저 | 크롬·엣지·사파리·파이어폭스 아무거나 | — |
| 📶 인터넷(설치할 때 한 번) | 4단계에서 패키지 7개를 내려받는다 | 설치가 끝나면 인터넷 없이도 돈다 |

- 이 문서의 명령은 macOS·Linux 기준으로 `python3` 라고 썼다. **Windows 에서는 `python3` 대신 `python` 이라고 친다.**

## 🚶 따라 하기
천천히 해도 15분이면 끝난다. 각 단계마다 **칠 것 → 👀 나와야 하는 화면 → 💬 무슨 뜻 → 🆘 안 되면** 순서로 적었다.

1. **파일을 받는다.**
   GitHub 저장소 페이지에서 초록색 **[Code]** 버튼 → **[Download ZIP]** 을 누르고, 받은 ZIP 파일의 압축을 푼다.
   Git 을 쓸 줄 알면 `git clone <저장소 주소>` 도 된다. (지금은 GitHub 에 올리기 전 초안이라, 올린 뒤 이 자리에 주소가 들어간다.)

2. **터미널에서 그 폴더로 들어간다.** `cd ` 까지 치고(뒤에 빈칸 하나), 압축을 푼 폴더를 터미널 창으로 **끌어다 놓으면** 경로가 자동으로 써진다. 그다음 Enter.
   들어왔는지 확인하려고 파일 목록을 본다.
   ```bash
   # 파일 목록 보기 (Windows PowerShell 에서도 ls 가 된다)
   ls
   ```
   👀 아래 이름들이 보이면 성공이다(순서·모양은 운영체제마다 조금 다르다).
   ```text
   auth  database.py  docs  main.py  models  README.md  repositories  requirements.txt
   routers  schemas  seed.py  services  show_db.py  templates  templating.py  tests
   ```
   🆘 `main.py` 가 안 보이면 다른 폴더에 있는 것이다. 1단계에서 압축 푼 폴더를 다시 끌어다 놓는다.

3. **가상환경(이 프로젝트 전용 파이썬 방)을 만들고 켠다.** 두 줄을 차례로 친다.
   ```bash
   # 1) .venv 라는 폴더에 전용 방을 만든다 (Windows 는 python -m venv .venv)
   python3 -m venv .venv
   # 2) 그 방에 들어간다 — macOS·Linux
   source .venv/bin/activate
   ```
   Windows PowerShell 은 2번 줄 대신 아래를 친다.
   ```powershell
   # Windows PowerShell 에서 가상환경 켜기
   .venv\Scripts\Activate.ps1
   ```
   👀 줄 맨 앞에 `(.venv)` 가 붙으면 성공이다.
   ```text
   (.venv) $
   ```
   🆘 Windows 에서 `스크립트를 실행할 수 없으므로` 오류가 나면 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` 를 한 번 치고 `Y` 를 누른 뒤 다시 켠다.

4. **필요한 패키지 7개를 설치한다.**
   ```bash
   # requirements.txt 에 적힌 패키지를 한 번에 설치
   pip install -r requirements.txt
   ```
   👀 마지막 줄에 `Successfully installed` 가 나오면 성공이다(7개가 스스로 필요로 하는 작은 패키지들도 같이 깔린다).
   ```text
   Successfully installed MarkupSafe-3.0.4 annotated-doc-0.0.5 annotated-types-0.8.0 anyio-4.15.1 bcrypt-5.0.0 click-8.5.0 fastapi-0.156.8 h11-0.16.0 idna-3.20 itsdangerous-2.2.0 jinja2-3.1.6 opentelemetry-api-1.45.1 pydantic-2.14.1 pydantic-core-2.50.1 python-multipart-0.0.32 sqlalchemy-2.1.5 starlette-1.9.0 typing-extensions-4.16.0 typing-inspection-0.4.4 uvicorn-0.54.0
   ```
   🆘 `pip: command not found` 이면 3단계의 `(.venv)` 가 안 붙은 것이다. 가상환경을 다시 켠다.

5. **서버를 켠다.**
   ```bash
   # main.py 안의 app 을 8000 번 포트로 띄운다
   uvicorn main:app
   ```
   👀 `Application startup complete.` 와 `Uvicorn running on http://127.0.0.1:8000` 이 보이면 정상이다.
   ```text
   INFO:     Started server process [1115217]
   INFO:     Waiting for application startup.
   INFO:     SECRET_KEY 없음 — 이번 실행 전용 무작위 열쇠로 세션을 서명합니다
   INFO:     Application startup complete.
   INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
   ```
   💬 무슨 뜻? 켜지는 순간 폴더에 `database.db` 가 생기고, 회원이 한 명도 없으면 **테스트 계정 2개와 책 4권**이 자동으로 들어간다([테스트 계정](#-테스트-계정)). 「SECRET_KEY 없음」 줄은 오류가 아니라 안내다 — 로그인 쿠키에 찍을 도장 열쇠를 이번 실행용으로 새로 만들었다는 뜻이다([세션을 고른 이유](#-인증-방식-세션을-고른-이유)). 이 터미널은 켜 둔 채로 다음 단계로 간다.
   🆘 `address already in use` 가 나오면 8000 번을 다른 프로그램이 쓰고 있다. `uvicorn main:app --port 8001` 로 켜고 아래 주소의 8000 을 8001 로 바꿔 읽는다.

6. **로그인 전 화면을 본다.** 브라우저 주소창에 `http://localhost:8000` 을 친다.
   👀 오른쪽 위에 **[회원가입] [로그인]** 만 있고, 「🔒 도서 대여·게시판은 회원만 쓸 수 있습니다」가 보인다(맨 위 왼쪽 그림).
   이번엔 주소창에 `http://localhost:8000/app/books` 를 직접 쳐 본다 → **로그인 화면으로 튕기고** 주소가 `/login?next=/app/books` 가 된다.
   💬 무슨 뜻? `/app` 으로 시작하는 주소는 **회원 전용**이다. 회원증(로그인) 없이 들어오면 문 앞(`require_login`)에서 로그인 화면으로 돌려보낸다.

7. **일부러 틀린 비밀번호로 로그인해 본다.** 아이디 `demo`, 비밀번호 `wrong` → **[로그인]**.
   👀 빨간 상자 「❌ 로그인 실패 — 아이디 또는 비밀번호가 올바르지 않습니다.」가 보이고, 아이디 칸에 `demo` 가 남아 있다.

   <img src="docs/screenshots/login_failed.png" alt="로그인 실패 안내" width="460">

8. **제대로 로그인한다.** 비밀번호 칸에 `demo1234` → **[로그인]**.
   👀 6단계에서 가려던 **도서 목록**으로 바로 들어가고, 초록 상자 「✅ 로그인했습니다. 김코디님 환영합니다!」, 오른쪽 위에 **「김코디님 환영합니다」 + [로그아웃]**, 위쪽에 메뉴(내 책장·도서·게시판·내 정보)가 생긴다.

   <img src="docs/screenshots/books.png" alt="로그인 후 도서 목록 — 대여 가능·대여중·연체 배지" width="620">

   💬 「SQL 은 표로 생각한다」는 다른 회원(이세이)이 빌려 가서 **대여중 · 연체** 이고 [빌리기] 버튼이 없다.

9. **책을 빌린다(상태 변경 ①).** 「처음 만나는 FastAPI」 줄의 **[빌리기]**.
   👀 책 상세 화면으로 가서 「✅ …을(를) 빌렸습니다. 반납 기한은 …」, 지금 상태 **대여중 — 김코디님이 빌림**, 대여 이력 1건(반납 일시 `—`)이 보인다(맨 위 아래 왼쪽 그림).
   **F5** 를 눌러도 두 번 빌려지지 않는다(대여 이력은 그대로 1건).

10. **반납한다(상태 변경 ②).** 같은 화면의 **[📤 반납하기]**.
    👀 「✅ …을(를) 반납했습니다. 상태: 대여중 → 반납완료」, 지금 상태 **대여 가능**, 대여 이력의 같은 줄이 **반납완료** + 반납 일시로 바뀐다(맨 위 아래 오른쪽 그림).
    💬 무슨 뜻? 대여 장부의 한 줄(`Loan`)이 `BORROWED` → `RETURNED` 로 바뀌었다. 이게 이 서비스의 **핵심 비즈니스 기능**이다.

11. **남이 빌린 책을 빌려 본다(규칙 위반).** 「SQL 은 표로 생각한다」 상세에는 [빌리기] 대신 「다른 회원이 빌려 간 책이라 지금은 빌릴 수 없습니다」가 보인다.

    <img src="docs/screenshots/book_other.png" alt="다른 회원이 빌린 책 — 빌리기 버튼 대신 안내" width="620">

12. **내 정보에서 관계 데이터를 본다.** 위 메뉴 **[내 정보]**.
    👀 김코디의 **대여 기록**(방금 반납한 책 + 예전에 반납한 「알고리즘 산책」)과 **쓴 글**(「동아리 책장 이용 안내」)이 한 화면에 나온다.

    <img src="docs/screenshots/member_detail.png" alt="회원 상세 — 대여 기록과 쓴 글" width="620">

    💬 무슨 뜻? 회원 한 명(`Member`)에 딸린 대여 기록(`member.loans`)과 글(`member.posts`)을 **연관관계**로 DB 에서 같이 읽어 온 것이다.

13. **로그아웃한다.** 오른쪽 위 **[로그아웃]**.
    👀 홈으로 돌아가 「✅ 로그아웃했습니다.」와 다시 **[로그인]** 버튼이 보인다. 주소창에 `http://localhost:8000/app` 을 치면 또 로그인 화면으로 간다.

14. **DB 파일 안을 직접 본다.** 서버 터미널은 그대로 두고 **터미널을 하나 더** 열어, 같은 폴더로 들어가 3단계 2번 줄(가상환경 켜기)을 한 번 더 친 뒤 아래를 친다.
    ```bash
    # database.db 의 표 4개를 서버 없이 바로 읽는다 (Windows 는 python show_db.py)
    python3 show_db.py
    ```
    👀 9·10단계에서 한 대여·반납이 `loans` 에 남아 있으면 성공이다(아래는 실제 출력, 시각은 실행할 때마다 다르다).
    ```text
    [members] 2명
       1 | demo | 김코디
       2 | friend | 이세이
    [books] 4권
       1 | 처음 만나는 FastAPI
       2 | SQL 은 표로 생각한다
       3 | 그림으로 보는 네트워크
       4 | 알고리즘 산책
    [loans] 3건
       1 | 이세이 | SQL 은 표로 생각한다 | BORROWED | 빌림 2026-10-01 21:37 | 반납 -
       2 | 김코디 | 알고리즘 산책 | RETURNED | 빌림 2026-10-11 21:37 | 반납 2026-10-18 21:37
       3 | 김코디 | 처음 만나는 FastAPI | RETURNED | 빌림 2026-10-21 21:37 | 반납 2026-10-21 21:37
    [posts] 1개
       1 | 동아리 책장 이용 안내 | 김코디
    ```

15. **자동 테스트를 돌린다.** 같은 두 번째 터미널에서 친다.
    ```bash
    # tests 폴더의 테스트 실행 (Windows 는 python -m unittest discover -s tests)
    python3 -m unittest discover -s tests
    ```
    👀 마지막에 `OK` 가 나오면 전부 통과다(걸린 시간 숫자는 컴퓨터마다 다르다).
    ```text
    .........................................................
    ----------------------------------------------------------------------
    Ran 57 tests in 7.865s

    OK
    ```
    💬 테스트는 내 `database.db` 를 건드리지 않는다. 임시 DB 로 **8014 번 포트에 서버를 따로** 켰다가 끝나면 끈다. 그래서 5단계 서버(8000)를 켜 둔 채로 돌려도 된다.

16. **끝낸다.** 서버 터미널에서 `Ctrl + C` 를 누르면 꺼진다. 가상환경에서 나오려면 `deactivate` 를 친다.

## 🏷️ 버전
> 🧒 「어느 버전에서 만들고 확인했나」. 아래보다 새 버전이면 대개 그대로 돈다.

| 항목 | 이 저장소에서 확인한 버전 | `requirements.txt` 하한 | 왜 필요한가 |
|---|---|---|---|
| Python | 3.14.8 | 3.10 이상 | `str \| None` 문법, `str + Enum` |
| fastapi | 0.156.8 | `>=0.115` | 웹 프레임워크 — 라우터·Depends·Form |
| uvicorn | 0.54.0 | `>=0.30` | 서버 엔진 |
| sqlalchemy | 2.1.5 | `>=2.0` | ORM — `Mapped`·`relationship`·부분 인덱스 |
| jinja2 | 3.1.6 | `>=3.1` | 템플릿(SSR) |
| python-multipart | 0.0.32 | `>=0.0.9` | `<form>` POST 본문 풀기(`Form()`) |
| itsdangerous | 2.2.0 | `>=2.1` | 세션 쿠키 서명(SessionMiddleware 가 씀) |
| bcrypt | 5.0.0 | `>=4.0` | 비밀번호 해시 |
| (자동) starlette · pydantic | 1.9.0 · 2.14.1 | fastapi 가 깔아 줌 | 세션 미들웨어 · 스키마 검증 |

- `pydantic`·`starlette` 는 fastapi 가 스스로 깔고 오는 패키지라 `requirements.txt` 에 따로 적지 않았다(위 4단계 출력에 같이 깔린 것이 보인다).

## 🪪 테스트 계정
> 🧒 서버를 처음 켜면 `seed.py` 가 **DB 에** 넣어 둔다(하드코딩이 아니라 DB 저장 방식). 비밀번호도 bcrypt 해시로만 저장된다.

| 아이디 | 비밀번호 | 이름 | 처음 상태 |
|---|---|---|---|
| `demo` | `demo1234` | 김코디 | 「알고리즘 산책」 반납완료 기록 1건 · 게시글 「동아리 책장 이용 안내」 |
| `friend` | `friend1234` | 이세이 | 「SQL 은 표로 생각한다」 **대여중**(기한 지남 → 연체 표시) |

- 회원이 한 명도 없을 때만 넣으므로 서버를 다시 켜도 중복되지 않는다. 처음 상태로 돌리려면 서버를 끄고 `database.db` 를 지운 뒤 다시 켠다.
- [회원가입](http://localhost:8000/signup)으로 새 계정을 만들어도 된다(보너스 4).

## 🚦 공개/보호 경로 정책
> 🧒 「아무나 들어오는 곳」과 「회원증이 있어야 들어오는 곳」을 **주소 앞부분**으로 나눴다. `/app` 으로 시작하면 회원 전용이다.

| 구분 | 경로 | 비로그인 접근 시 | 지키는 코드 |
|---|---|---|---|
| 🌐 공개 | `GET /` | 그대로 보임(로그인 버튼) | — |
| 🌐 공개 | `GET·POST /login` | 그대로 보임 | 이미 로그인했으면 `/app` 으로 보냄 |
| 🌐 공개 | `GET·POST /signup` | 그대로 보임 | — |
| 🌐 공개 | `POST /logout` | 세션 비우고 `/` 로 | — |
| 🔒 보호 | `GET /app/**` (내 책장·도서·게시판·회원) | **303 → `/login?next=원래 주소`**, 로그인하면 원래 주소로 | 라우터마다 `dependencies=[Depends(require_login)]` |
| 🔒 보호 | `POST /app/**` (빌리기·반납·등록·수정·삭제) | **303 → `/login`**, 아무것도 바뀌지 않음 | 같은 가드 — 핸들러 본문이 실행되기 전에 막힌다 |

- 로그인 상태에서도 **남의 것**은 막는다: 남이 빌린 책 반납 → 403, 남의 글 수정·삭제 → 403. (과제는 로그인/비로그인 구분만 요구하지만, 장부·글이 「회원끼리 연결」되면 주인 확인이 꼭 필요해서 서비스 층에 두었다.)

## 🗺️ 주요 기능 경로
> 🧒 주소 하나 = 기능 하나. GET 은 「보여 줘」, POST 는 「바꿔 줘」(끝나면 303 으로 다른 화면에 보냄).

| 메서드 · 경로 | 기능 | 결과 | 라우터 |
|---|---|---|---|
| `GET /` | 홈(로그인 상태별 화면) | `home.html` | `routers/home.py` |
| `GET /login` · `POST /login` | 로그인 폼 · 로그인 | 성공 303 → `next` 또는 `/app` · 실패 401 폼 | `routers/auth.py` |
| `GET /signup` · `POST /signup` | 회원가입 폼 · 가입(+자동 로그인) | 303 → `/app` · 실패 422 폼 | `routers/auth.py` |
| `POST /logout` | 로그아웃 | 303 → `/` | `routers/auth.py` |
| `GET /app` | 내 책장(환영 문구·내가 빌린 책·최근 글) | `app/dashboard.html` | `routers/dashboard.py` |
| `GET /app/books?q=&status=` | 도서 목록·검색·상태 필터 | `books/list.html` | `routers/books.py` |
| `GET /app/books/new` · `POST /app/books` | 책 등록 | 303 → `/app/books/{id}` | `routers/books.py` |
| `GET /app/books/{id}` | 책 상세 + 지금 상태 + 대여 이력 | `books/detail.html` | `routers/books.py` |
| `POST /app/books/{id}/borrow` | **빌리기** (→ 대여중) | 303 → 책 상세 · 규칙 위반 409 | `routers/books.py` |
| `POST /app/loans/{id}/return` | **반납** (대여중 → 반납완료) | 303 → 책 상세 · 남의 것 403 · 이미 반납 409 | `routers/loans.py` |
| `POST /app/books/{id}/delete` | 책 삭제(대여중이면 거부) | 303 → 목록 · 대여중 409 | `routers/books.py` |
| `GET /app/me` | 내 정보로 이동 | 303 → `/app/members/{내 번호}` | `routers/members.py` |
| `GET /app/members/{id}` | 회원 상세 + 대여 기록 + 쓴 글 | `members/detail.html` | `routers/members.py` |
| `GET /app/posts?q=` · `/new` · `/{id}` · `/{id}/edit` | 게시판 목록·쓰기·상세·수정 폼 (B6-2) | 각 화면 | `routers/posts.py` |
| `POST /app/posts` · `/{id}/edit` · `/{id}/delete` | 글 저장·수정·삭제(작성자만) | 303 · 남의 글 403 | `routers/posts.py` |

## 🍪 인증 방식: 세션을 고른 이유
> 🧒 **방식 A(세션 쿠키)** 를 골랐다. 로그인하면 서버가 서명한 「회원증 쿠키」를 브라우저에 주고, 브라우저는 다음 요청마다 그 쿠키를 알아서 보여 준다.

| 비교 | 세션 쿠키 (선택) | JWT |
|---|---|---|
| 이 앱의 화면 | 서버가 HTML 을 완성해 보내는 **SSR + 폼** — 브라우저가 쿠키를 자동으로 실어 보낸다 | 매 요청 `Authorization` 헤더에 토큰을 넣어야 하는데, 평범한 `<form>` 과 링크는 헤더를 못 넣는다 → 결국 쿠키에 담게 된다 |
| 토큰 보관 | 브라우저 쿠키(자바스크립트 0줄) | 앱/JS 가 어디 둘지 직접 정해야 한다 |
| 로그아웃 | `session.clear()` 한 줄 — 쿠키가 비워진다 | 만료 전 토큰은 서버가 회수하기 어렵다(블랙리스트가 따로 필요) |
| 어울리는 곳 | 브라우저 하나로 쓰는 웹 서비스(이 과제) | 모바일 앱·다른 서버가 부르는 API |
| 필요한 패키지 | `itsdangerous`(서명) | `python-jose` + 키 관리 |

- 구현은 `starlette.middleware.sessions.SessionMiddleware` 다. **세션 내용은 서버 메모리가 아니라 쿠키 안**에 들어 있고, `itsdangerous` 로 **서명**돼 있어 사용자가 고치면 바로 무효가 된다(테스트 `test_tampered_cookie_is_not_trusted`).
  서명은 위조 방지일 뿐 암호화가 아니라서 누구나 내용을 풀어 볼 수 있다 — 그래서 쿠키에는 **회원 번호와 이름만** 넣고 비밀번호·해시는 절대 넣지 않는다.
- 서명 열쇠는 환경변수 `SECRET_KEY` 로 준다. **없으면 서버를 켤 때마다 무작위 열쇠를 새로 만든다**(5단계 로그의 「SECRET_KEY 없음 — 이번 실행 전용 무작위 열쇠…」 줄). 코드에 고정 기본값을 두면 코드를 본 누구나 「1번 회원」 쿠키를 위조할 수 있기 때문이다(OCR 리뷰에서 실제로 재현). 대신 서버를 다시 켜면 모두 다시 로그인해야 한다 — 배포할 때는 `SECRET_KEY` 를 준다.
- 쿠키 설정: `same_site="lax"`(다른 사이트에서 보낸 POST 에 쿠키가 안 실림) · `max_age` 8시간 · `httponly`(자바스크립트가 못 읽음) · 기본 http, 환경변수 `HTTPS_ONLY=1` 이면 `secure`.
- **CSRF**: Lax 만으로는 「공격자 계정으로 로그인시키기」(로그인 CSRF)를 못 막아서, 모든 POST 에 `auth/csrf.py` `same_origin_only` 가 브라우저의 `Origin`(없으면 `Referer`) 머리글이 우리 주소와 같은지 본다. 다르면 403.

## 1. 인증
> 🧒 로그인 = 「아이디·비밀번호가 맞으면 회원증 쿠키를 준다」, 로그아웃 = 「쿠키를 비운다」. 성공·실패는 화면에 바로 보인다.

- **Depends 기반**: 인증 상태 확인은 `auth/dependencies.py` 의 `require_login(request, db = Depends(get_db))` 하나다. 보호 라우터는 `APIRouter(prefix="/app/…", dependencies=[Depends(require_login)])` 로 걸고,
  현재 회원이 필요한 핸들러는 `member: CurrentMember`(= `Annotated[MemberOut, Depends(require_login)]`) 인자로 받는다. FastAPI 는 같은 요청 안에서 의존성 결과를 재사용하므로 DB 조회는 한 번이다.
- **로그인** `POST /login` → `AuthService.authenticate()` 가 아이디로 회원을 찾고 `verify_password()`(bcrypt)로 비교 → 맞으면 `auth.session.login()` 이 세션을 **비운 뒤**(세션 고정 방지) `member_id`·`member_name` 을 적는다 → 303.
- **실패 표시**: 401 상태로 폼을 다시 그리고 「❌ 로그인 실패 — 아이디 또는 비밀번호가 올바르지 않습니다.」(따라 하기 7단계). 아이디가 틀렸는지 비밀번호가 틀렸는지는 일부러 구분하지 않는다(아이디 존재 여부를 흘리지 않게).
- **성공 표시**: 다음 화면에 한 번만 「✅ 로그인했습니다. 김코디님 환영합니다!」(세션 flash) + 머리글이 로그인 상태로 바뀐다.
- **로그아웃** `POST /logout` → `session.clear()` → 303 `/`. GET 으로는 안 된다(405) — 링크 미리보기가 로그아웃시키지 않게.
- **테스트 계정 저장 방식**: DB 저장(`seed.py`). [테스트 계정](#-테스트-계정) 절에 ID/PW.
- 모듈 분리: 인증·인가 코드는 전부 `auth/` 에 있다 — `security.py`(해시) · `session.py`(세션 읽고 쓰기, `safe_next`) · `dependencies.py`(가드) · `csrf.py`(다른 출처 POST 거절).

## 2. 접근 제어(인가)
> 🧒 `/app` 으로 시작하는 주소는 문 앞에 경비(`require_login`)가 서 있다. 회원증이 없으면 들어가기 **전에** 로그인 화면으로 돌려보낸다.

```mermaid
sequenceDiagram
    participant B as 🌐 브라우저(비로그인)
    participant G as require_login (Depends)
    participant H as main.py 예외 처리기
    participant L as /login
    B->>G: GET /app/books
    G->>G: 세션에 member_id 없음
    G-->>H: raise LoginRequired("/app/books")
    H-->>B: 303 Location: /login?next=/app/books
    B->>L: GET /login?next=/app/books
    B->>L: POST /login (demo, demo1234, next)
    L-->>B: 303 Location: /app/books (+ 세션 쿠키)
    B->>G: GET /app/books (쿠키)
    G->>G: member_id → DB 에 회원 있음
    G-->>B: 200 도서 목록
```

- **어디서 막나**: 라우터에 건 `dependencies=[Depends(require_login)]` 은 경로 함수 본문보다 **먼저** 실행된다. 그래서 비로그인 `POST /app/books/1/borrow` 는 대여 코드에 닿지도 못한다(테스트 `test_protected_post_is_blocked_and_changes_nothing` 이 DB 에 대여 기록이 0건인지 확인).
- **왜 막히나**: `require_login` 이 세션의 `member_id` 를 DB 와 대조한다. 없거나(로그인 안 함) DB 에 그 회원이 없으면(낡은 쿠키) 세션을 비우고 `LoginRequired` 를 던진다.
- **어디로 가나**: `main.py` 의 `@app.exception_handler(LoginRequired)` 가 `/login?next=원래 주소` 로 303. 로그인하면 `next` 로 돌아간다.
  `next` 는 `safe_next()` 가 우리 사이트 안 경로(`/…`)만 허용한다 — `//evil.example`·`https://…` 는 무시하고 `/app` 으로(열린 리다이렉트 방지, `test_next_to_other_site_is_ignored`).
  POST 요청은 `next` 를 붙이지 않는다(로그인 뒤 POST 주소를 GET 으로 열면 405 라서).
- 공개/보호 구분 표: [공개/보호 경로 정책](#-공개보호-경로-정책). 위반 시 실제 응답은 [실행 로그](#7-화면-흐름-통합)에서 `GET /app/books … 303` 줄로 볼 수 있다.

## 3. 인증 상태에 따른 UI 변화
> 🧒 같은 홈 화면인데, 로그인 전에는 [로그인] 버튼만, 로그인 후에는 「OOO님 환영합니다」 + [로그아웃] + 메뉴가 보인다.

| 화면 요소 | 로그인 전 | 로그인 후 |
|---|---|---|
| 머리글 오른쪽 | **[회원가입] [로그인]** | **「김코디님 환영합니다」 [로그아웃]** |
| 머리글 메뉴 | 없음 | 내 책장 · 도서 · 게시판 · 내 정보 |
| 홈 본문 | 「🔒 회원만 쓸 수 있습니다」 + [로그인] [회원가입] | 환영 문구 + 메뉴 타일 4개 |
| `/app/...` 주소를 직접 치면 | 로그인 화면으로 이동 | 그 화면이 열림 |

- 구현: `templating.py` 의 context processor `_session_context()` 가 **모든** `TemplateResponse` 에 `current_user` 를 넣는다. `templates/base.html` 이 `{% if current_user %}` 로 머리글을 바꾸고, `templates/home.html` 이 본문을 바꾼다.
  라우터가 일일이 넘기지 않아도 되고, 전역 예외 처리기가 그리는 오류 화면에서도 머리글이 로그인 상태를 따른다(`test_unknown_path_is_404_page_with_login_state`).
- 맨 위 첫 번째 표의 두 그림이 실제 화면이다.

## 4. 도메인 모델 및 연관관계
> 🧒 표 4개가 서로 번호(외래키)로 이어져 있다. 「회원 1명 — 대여 기록 여러 줄」, 「책 1권 — 대여 기록 여러 줄」, 「회원 1명 — 글 여러 개」.

```mermaid
erDiagram
    MEMBER ||--o{ LOAN : "빌린다 (member.loans ↔ loan.member)"
    BOOK ||--o{ LOAN : "빌려진다 (book.loans ↔ loan.book)"
    MEMBER ||--o{ POST : "쓴다 (member.posts ↔ post.author)"
    MEMBER {
        int id PK
        string username UK
        string name
        string password_hash "bcrypt"
        datetime created_at
    }
    BOOK {
        int id PK
        string title
        string author
        datetime created_at
    }
    LOAN {
        int id PK
        int member_id FK "RESTRICT"
        int book_id FK "CASCADE"
        string status "BORROWED / RETURNED"
        datetime borrowed_at
        datetime due_at
        datetime returned_at "NULL 이면 아직 안 돌려줌"
    }
    POST {
        int id PK
        string title
        text content
        int author_id FK "CASCADE"
        datetime created_at
        datetime updated_at
    }
```

| 요구 | 이 코드 |
|---|---|
| 모델 3개 이상 | **4개** — `models/member.py` `Member` · `models/book.py` `Book` · `models/loan.py` `Loan` · `models/post.py` `Post` |
| 1:N 2개 이상 | **3개** — Member 1:N Loan · Book 1:N Loan · Member 1:N Post |
| 양방향 `relationship` + `back_populates` 1개 이상 | **3개 전부 양방향** — `Member.loans ↔ Loan.member`, `Book.loans ↔ Loan.book`, `Member.posts ↔ Post.author` |
| N:M 금지 | 회원 ↔ 책은 원래 N:M 이지만 **중간 모델 `Loan`** 으로 풀었다. 그래서 「언제 빌렸나·반납했나·상태」를 그 줄에 담을 수 있다 |
| 관계 데이터 화면 출력 | 회원 상세(대여 기록·쓴 글) · 책 상세(대여 이력의 회원 이름) · 도서 목록(빌린 사람) · 게시글(작성자 링크) |

**삭제 정책 — 부모가 지워질 때 자식은?** 이유는 각 `relationship()` 바로 위 **코드 주석**에 적었다.

| 부모 → 자식 | 정책 | 코드 | 이유(요약) |
|---|---|---|---|
| 회원 → 대여 기록 | **막는다** | `passive_deletes="all"` + FK `ondelete="RESTRICT"` | 대여 장부는 「누가 책을 갖고 있나」의 근거다. 회원이 지워졌다고 장부가 사라지면 책을 찾을 길이 없다 |
| 회원 → 게시글 | **함께 지운다** | `cascade="all, delete-orphan"` + FK `CASCADE` | 글은 그 회원의 개인 기록이라 작성자가 없으면 남길 이유가 없다 |
| 책 → 대여 기록 | **함께 지운다**, 단 대여중이면 거부 | `cascade="all, delete-orphan"` + 서비스 검사 | 폐기한 책의 이력은 쓸모가 없다. 하지만 누가 갖고 있는 책을 지우면 「돌려받아야 한다」는 사실까지 사라지므로 `BookService.delete_book` 이 409 로 막는다 |

- 이 정책이 말뿐이 아닌지는 `tests/test_models.py` 가 실제 SQLite 로 확인한다(대여 기록 있는 회원 삭제 → `IntegrityError`, 회원 삭제 → 글 0개, 책 삭제 → 기록 0건).
- SQLite 는 외래키 검사가 기본으로 꺼져 있어 `database.py` 가 연결마다 `PRAGMA foreign_keys=ON` 을 켠다. 이게 없으면 `RESTRICT` 가 아무것도 막지 못한다.

## 5. 핵심 비즈니스 기능 — 대여중 → 반납완료
> 🧒 책 한 권은 「대여 가능 → 대여중 → (반납) → 대여 가능」을 돈다. 장부 한 줄은 「대여중 → 반납완료」로 한 번만 바뀐다.

```mermaid
stateDiagram-v2
    [*] --> 대여가능: 책 등록
    대여가능 --> 대여중: POST /app/books/{id}/borrow<br/>Loan(status=BORROWED) 생성
    대여중 --> 대여가능: POST /app/loans/{id}/return<br/>Loan.status = RETURNED, returned_at = 지금
    대여중 --> 대여중: 다른 회원이 빌리기 → 409<br/>남이 반납 → 403
    대여가능 --> [*]: 책 삭제(대여중이면 409)
```

- **어디에 두었나**: 규칙은 전부 `services/loan_service.py` 의 `LoanService` 에 있다. 라우터(`borrow_book`, `return_loan`)는 서비스를 한 번 부르고 303 으로 돌려보낼 뿐이고, 템플릿은 결과를 그릴 뿐이다.

| 규칙 | 어기면 | 테스트 |
|---|---|---|
| 대여중인 책은 또 못 빌린다 | 409 「…은(는) 이미 대여중입니다.」 | `test_cannot_borrow_book_already_on_loan` |
| 한 사람 동시에 3권까지 | 409 「…3권까지입니다. 먼저 반납하세요.」 | `test_borrow_limit_three` |
| 반납은 빌린 본인만 | 403 「빌린 본인만 반납할 수 있습니다.」 | `test_only_borrower_can_return_and_only_once` |
| 이미 반납한 건 또 반납 못 한다 | 409 「…은(는) 이미 반납했습니다.」 | 같은 테스트 |
| 대여중인 책은 삭제 못 한다 | 409 「…대여중이라 삭제할 수 없습니다.」 | `test_book_on_loan_cannot_be_deleted_but_returned_one_can` |

- **동시에 두 명이 빌리면?** 서비스의 「대여중인가」 확인과 저장 사이에 틈이 있다. 그래서 DB 에도 「책마다 `status='BORROWED'` 줄은 1개」라는 **부분 유일 인덱스**(`models/loan.py` `uq_loans_one_active_per_book`)를 걸었다.
  둘째 저장은 DB 가 거부하고, 저장소가 롤백한 뒤 「방금 다른 회원이 빌렸습니다」(409)로 바꾼다(`test_repository_turns_race_into_domain_error`).
- **전/후 구분**: 화면 배지(대여 가능 🟢 → 대여중 🟠 → 반납완료 ⚪), 처리 직후 안내 「상태: 대여중 → 반납완료」, 이력 표의 반납 일시(`—` → 시각), DB 의 `status` 값. 반납 기한이 지난 대여중에는 🔴 연체 배지가 붙는다.

## 6. 데이터 저장
> 🧒 회원·책·대여 기록·글 전부 `database.db`(SQLite) 파일에 있다. 관계도 DB 에서 읽어 온다.

- 연결·세션 주입은 B6-2 와 같다: `database.py` 의 `engine`·`SessionLocal`·`get_db()`(요청마다 세션 1개, `Depends`).
- 관계 데이터도 DB 기준이다 — `member.loans`·`book.loans`·`post.author` 는 접근할 때 SQLAlchemy 가 SELECT 를 보내 읽어 온다. 도서 목록은 `selectinload(Book.loans).selectinload(Loan.member)` 로 한 번에 모아 읽어 책마다 쿼리가 늘지 않게 했다.
- 확인: [따라 하기](#-따라-하기) 14단계 `python3 show_db.py` — `loans` 를 `members`·`books` 와 JOIN 해서 이름까지 보여 준다.
- `database.db` 는 `.gitignore` — 실행하면 저절로 생기는 각자의 데이터라서 올리지 않는다.

## 7. 화면 흐름 통합
> 🧒 로그인 → 내 책장 → 책 빌리기 → 반납 → 결과 확인까지 한 번도 끊기지 않고 이어진다. 아래는 그 흐름을 브라우저로 한 동안 서버 터미널에 찍힌 실제 로그다.

| 흐름 | 화면 | 다음으로 가는 버튼 |
|---|---|---|
| ① 로그인 | `/login` | [로그인] → 가려던 곳 또는 내 책장 |
| ② 핵심 기능 진입 | `/app` 내 책장 / `/app/books` 도서 목록 | 메뉴 · [빌리기] |
| ③ 데이터 생성·조회 | 빌리기 = `Loan` 생성 → 책 상세에서 조회 | [반납하기] |
| ④ 상태 변경 | 반납 = `BORROWED → RETURNED` | (자동으로 책 상세로) |
| ⑤ 결과 확인 | 책 상세 대여 이력 · 내 정보 대여 기록 | 메뉴 |

<details>
<summary><b>서버 터미널 로그 펼치기</b> — 비로그인 차단 → 로그인 실패 → 성공 → 빌리기 → F5 → 반납 → 내 정보 → 로그아웃</summary>

로그 한 줄이 브라우저 요청 하나다. POST 다음에는 늘 `303 See Other` 와 GET 이 짝으로 붙는다(PRG).
```text
INFO:     Started server process [1115217]
INFO:     Waiting for application startup.
INFO:     SECRET_KEY 없음 — 이번 실행 전용 무작위 열쇠로 세션을 서명합니다
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     127.0.0.1:55188 - "GET / HTTP/1.1" 200 OK
INFO:     127.0.0.1:55188 - "GET /app/books HTTP/1.1" 303 See Other
INFO:     127.0.0.1:55194 - "GET /login?next=/app/books HTTP/1.1" 200 OK
INFO:     127.0.0.1:55194 - "GET /favicon.ico HTTP/1.1" 404 Not Found
INFO:     127.0.0.1:55198 - "GET /favicon.ico HTTP/1.1" 404 Not Found
INFO:     127.0.0.1:55198 - "POST /login HTTP/1.1" 401 Unauthorized
INFO:     127.0.0.1:55198 - "POST /login HTTP/1.1" 303 See Other
INFO:     127.0.0.1:55198 - "GET /app/books HTTP/1.1" 200 OK
INFO:     127.0.0.1:55198 - "POST /app/books/1/borrow HTTP/1.1" 303 See Other
INFO:     127.0.0.1:55198 - "GET /app/books/1 HTTP/1.1" 200 OK
INFO:     127.0.0.1:55198 - "GET /app/books/1 HTTP/1.1" 200 OK
INFO:     127.0.0.1:55198 - "POST /app/loans/3/return HTTP/1.1" 303 See Other
INFO:     127.0.0.1:55198 - "GET /app/books/1 HTTP/1.1" 200 OK
INFO:     127.0.0.1:55198 - "GET /app/me HTTP/1.1" 303 See Other
INFO:     127.0.0.1:55198 - "GET /app/members/1 HTTP/1.1" 200 OK
INFO:     127.0.0.1:55198 - "POST /logout HTTP/1.1" 303 See Other
INFO:     127.0.0.1:55198 - "GET / HTTP/1.1" 200 OK
INFO:     127.0.0.1:55198 - "GET /app HTTP/1.1" 303 See Other
INFO:     127.0.0.1:55198 - "GET /login?next=/app HTTP/1.1" 200 OK
INFO:     Shutting down
INFO:     Waiting for application shutdown.
INFO:     Application shutdown complete.
INFO:     Finished server process [1115217]
```
- `GET /app/books … 303` → `GET /login?next=/app/books` — 비로그인 차단(2절). `POST /login … 401` 이 실패, 바로 다음 `303` 이 성공이다.
- `GET /app/books/1` 이 연달아 **두 번**인 것은 F5 를 눌렀기 때문이다. `POST …/borrow` 는 한 번뿐이라 대여도 한 건이다.
- `favicon.ico 404` 는 브라우저가 탭 아이콘을 찾는 자동 요청이다. 아이콘을 두지 않아서 404 이고, 동작과 무관하다.

</details>

## 8. 코드 구조
> 🧒 「인증」「규칙」「DB」「화면」을 폴더로 나눴다. 한 파일이 다 하지 않는다.

```text
.
├── main.py              # 조립: 테이블·예시 데이터(lifespan) · SessionMiddleware · 라우터 · 전역 예외 처리기
├── database.py          # 엔진 · 세션 · get_db · SQLite 외래키 ON
├── templating.py        # Jinja2 + 모든 화면에 current_user·flash 넣는 context processor
├── seed.py              # 테스트 계정 2개 · 책 4권 · 예시 대여 2건 · 글 1개
├── auth/                # 인증·인가: security(bcrypt) · session(세션·safe_next) · dependencies(require_login) · csrf(출처 검사)
├── models/              # ORM: member · book · loan · post (관계·삭제 정책 주석)
├── schemas/             # Pydantic: 입력 검증(SignupIn·BookIn·PostIn) · 출력 DTO(MemberOut·BookOut·LoanOut·PostOut…)
├── repositories/        # DB 접근: member · book · loan · post
├── services/            # 규칙: auth · book · loan(상태 변경) · member · post · errors(전역 예외 종류)
├── routers/             # 요청/응답: home · auth · dashboard · books · loans · members · posts
├── templates/           # base · home · error · auth/ · app/ · books/ · members/ · posts/
├── show_db.py           # database.db 직접 보기
├── tests/               # 실서버+urllib+cookiejar 흐름 테스트 · 모델 정책 · 구조 제약
└── requirements.txt     # 핵심 5개 + itsdangerous · bcrypt
```

```mermaid
flowchart LR
    B["🌐 브라우저<br/>(세션 쿠키)"] --> MW["SessionMiddleware<br/>쿠키 서명 확인 → request.session"]
    MW --> R["routers/<br/>요청·응답·303"]
    R -->|"Depends(require_login)"| A["auth/<br/>로그인 확인"]
    R -->|"Depends(get_*_service)"| S["services/<br/>규칙·상태 변경·권한"]
    S --> P["repositories/<br/>select·add·commit"]
    P --> M["models/"] --> D[("database.db")]
    S -.->|"DTO"| R
    R -->|"TemplateResponse"| T["templates/"]
    A -.->|"LoginRequired"| E["main.py<br/>예외 처리기"]
    S -.->|"AppError 404·403·409"| E
    E -->|"303 /login · error.html"| B
```

- 층 경계는 `tests/test_structure.py` 가 매번 확인한다: 라우터는 `sqlalchemy`·저장소를 import 하지 않는다 · 서비스는 화면 응답·세션을 만지지 않는다 · 쿼리는 저장소에만 · `/app` 라우터 5개는 모두 `Depends(require_login)` 을 건다.

## 9. 제출물 구성
> 🧒 소스 전체 + 이 README(필수 6항목) + 화면 캡처.

- [x] 전체 프로젝트 소스코드 — 이 저장소
- [x] Python 버전 및 주요 패키지 버전 — [버전](#️-버전)
- [x] 가상환경 생성·패키지 설치·서버 실행 — [따라 하기](#-따라-하기) 3·4·5단계
- [x] 테스트 계정(ID/PW) — [테스트 계정](#-테스트-계정)
- [x] 공개/보호 경로 정책 표 — [공개/보호 경로 정책](#-공개보호-경로-정책)
- [x] 주요 기능 경로 목록 — [주요 기능 경로](#️-주요-기능-경로)
- [x] 인증 방식 선택 사유 — [세션을 고른 이유](#-인증-방식-세션을-고른-이유)
- [x] (선택) 주요 화면 스크린샷 — `docs/screenshots/` 11장

## 🎁 보너스
> 🧒 다섯 개 중 세 개를 했다. 외부 계정·클라우드가 필요한 둘은 하지 않았다.

| 보너스 | 했나 | 어디서 | 증거 |
|---|:---:|---|---|
| 1. 전역 예외 처리 | ✅ | `services/errors.py` 커스텀 예외(`NotFoundError` 404 · `ForbiddenError` 403 · `BusinessRuleError` 409) + `main.py` `@app.exception_handler` 3개(`LoginRequired` · `AppError` · 404) → `templates/error.html` 한 모양 | `test_missing_book_and_loan`, `test_unknown_path_is_404_page_with_login_state` |
| 2. 검색/필터 | ✅ | `GET /app/books?q=&status=available\|borrowed` → `BookRepository.list` 가 조건이 있을 때만 `where` 를 붙이는 동적 쿼리(`contains` LIKE + 「대여중 기록이 있나」 `EXISTS`). 게시판 `?q=` 도 유지 | `SearchFilterTest`, 아래 그림 |
| 3. OAuth2 소셜 로그인 | ❌ 안 함 | Google·GitHub 앱 등록(외부 계정)이 필요해 로컬 초안에서는 하지 않았다 | — |
| 4. 회원가입 + 비밀번호 해싱 | ✅ | `/signup` → `SignupIn` 검증(아이디 형식·8자 이상·72바이트 이하·확인 일치·중복) → `bcrypt.hashpw` → 자동 로그인 | `SignupTest`(DB 에 `$2b$` 해시만 있는지 확인) |
| 5. 외부 배포 | ❌ 안 함 | 클라우드 계정이 필요해 하지 않았다. 배포한다면 `SECRET_KEY` 환경변수·`https_only=True` 가 먼저다([세션을 고른 이유](#-인증-방식-세션을-고른-이유)) | — |

<img src="docs/screenshots/books_filter.png" alt="상태 필터 — 대여 가능한 책만" width="620">

## 📝 설명
과제 목표 5가지를 이 코드로 답한다.

| 설명할 것 | 답 (이 코드 기준) |
|---|---|
| FastAPI 에서 인증/인가를 Depends 로 처리하는 흐름 | ① 요청이 오면 `SessionMiddleware` 가 쿠키 서명을 확인해 `request.session` 을 만든다. ② `/app` 라우터에 건 `Depends(require_login)` 이 경로 함수보다 먼저 돈다 — 세션의 `member_id` 로 DB 에서 회원을 찾는다(인증: 누구냐). ③ 없으면 `LoginRequired` → 전역 처리기 → `/login?next=…`(인가: 들어와도 되냐). ④ 있으면 `MemberOut` 을 돌려주고, 핸들러는 `member: CurrentMember` 로 받아 서비스에 넘긴다. ⑤ 서비스가 「빌린 본인인가」「작성자인가」를 따로 확인한다(2차 인가). |
| 비로그인 요청이 왜·어디서 차단되나 | 세션에 `member_id` 가 없거나 그 회원이 DB 에 없기 때문이다. 차단 지점은 `auth/dependencies.py` `require_login` 한 곳이고, 라우터 단위 `dependencies=[…]` 로 걸려 있어 새 경로를 추가해도 빠뜨릴 수 없다. 응답(303)은 `main.py` 의 `login_required` 처리기가 만든다. |
| SQLAlchemy 연관관계를 객체 관점에서·왜 그렇게 매핑했나 | 회원과 책은 「여러 회원이 여러 책을」 빌리는 N:M 이지만, 빌린 날·반납일·상태라는 **관계 자체의 정보**가 있어 `Loan` 을 독립 모델로 두고 1:N 두 개로 풀었다. `relationship(back_populates=…)` 를 양쪽에 두면 `member.loans`(회원이 빌린 기록들)와 `loan.member`(이 기록의 회원)를 둘 다 객체 속성으로 쓸 수 있다 — 회원 상세는 앞쪽, 책 상세의 「누가 빌렸나」는 뒤쪽을 쓴다. 삭제 정책은 「장부는 지키고(RESTRICT) 개인 글은 같이 지운다(CASCADE)」로 비즈니스 의미에 맞췄다. |
| 상태 변경 로직이 왜 중요하고 어디에 두었나 | CRUD 는 「값을 바꾼다」지만 대여·반납은 「지금 상태에서 해도 되는 일인가」를 먼저 판단해야 한다(이미 대여중? 본인? 이미 반납?). 이 판단이 라우터·템플릿에 흩어지면 버튼만 숨기고 주소로 직접 POST 하는 요청은 못 막는다. 그래서 `services/loan_service.py` 한 곳에 두고, 동시 요청은 DB 부분 유일 인덱스로 한 번 더 막았다. |
| 전체 구조(인증 → 도메인 → 화면)를 사용자·개발자 관점에서 | **사용자**: 로그인 → 내 책장 → 도서 목록에서 [빌리기] → 책 상세에서 대여중 확인 → [반납하기] → 반납완료 확인 → 내 정보에서 기록 확인 → 로그아웃. **개발자**: 쿠키(SessionMiddleware) → `require_login`(auth/) → 라우터(routers/) → 서비스 규칙(services/) → 저장소(repositories/) → 모델·SQLite → DTO → 템플릿(templates/) → 303 또는 HTML. 실패는 어디서 나든 `AppError` → `error.html` 로 모인다. |

## 🧪 테스트
> 🧒 사람이 브라우저로 하던 확인(로그인·빌리기·반납·남의 것 건드리기…)을 프로그램이 대신 한다.

- 실행: `python3 -m unittest discover -s tests -v` (가상환경을 켠 상태로, 프로젝트 폴더에서) → **57개 통과**.
- B6-2 와 같은 방식이다: `tests/helpers.py` 의 `LiveServer` 가 **진짜 uvicorn 서버**를 임시 DB·8014 포트로 띄우고, 표준 라이브러리 `urllib` 로 요청한다. `TestClient` 는 `httpx` 가 필요해 허용 목록을 벗어나므로 쓰지 않았다.
- `Client` 하나 = 브라우저 하나. `http.cookiejar.CookieJar` 가 로그인 쿠키를 들고 다니므로 `demo`·`friend` 두 사람이 동시에 움직이는 상황(남의 책 반납 등)을 그대로 재현한다. 303 은 따라가지 않고 `Location` 을 직접 단언한다.

| 묶음 | 개수 | 확인하는 것 |
|---|---:|---|
| `PublicAndGuardTest` | 4 | 공개 3경로 200 · 보호 7경로 → 303 `/login?next=` · 비로그인 POST 는 아무것도 안 바뀜 · 고친 쿠키 무효 |
| `LoginTest` | 8 | 로그인 전 UI · 틀린 비밀번호/없는 아이디 401 + 문구 · 72바이트 넘는 비밀번호도 401 · 성공 시 UI 변화와 flash 1회 · `next` 복귀 · 외부 `next` 무시 · 로그아웃(POST만) |
| `SignupTest` | 2 | 가입 → 자동 로그인 · DB 에 `$2b$` 해시만 · 검증 문구 5종 |
| `LoanStateTest` | 6 | 대여 가능 → 대여중 → 반납완료 전후 화면·DB · 남의 대여 409 · 남이 반납 403 · 두 번 반납 409 · 3권 한도 · 대여중 삭제 409 · 없는 번호 404 |
| `RelationTest` | 3 | 회원 상세의 대여 기록·글 · 책 상세의 빌린 회원·연체 · 게시글 작성자 링크 |
| `PostOwnershipTest` | 2 | 남의 글 수정·삭제 403 · 빈칸 422 |
| `SearchFilterTest` | 2 | 제목·저자 검색 · 상태 필터(대여 가능/대여중/모르는 값) |
| `ErrorPageTest` | 1 | 없는 주소 404 화면에도 로그인 상태 머리글 |
| `OcrSecurityTest` | 4 | 옛 고정 열쇠로 위조한 쿠키 거부 · 다른 출처 로그인/가입 POST 403 · 같은 호스트 다른 스킴 403 · 같은 출처 POST 는 통과 |
| `RelationshipPolicyTest` | 6 | 양방향 관계 · 회원 삭제 RESTRICT · 글 CASCADE · 책 → 기록 CASCADE · 책마다 대여중 1건 · 동시 대여 → 도메인 오류 |
| `OcrFindingTest` | 8 | 사전 확인 없이도 3권 한도 · 외래키 실패 오분류 없음 · 대여중 책 삭제 원자적 거부 · 먼저 지워진 책은 404 · 중복 가입 → 폼 오류 · PostgreSQL 부분 인덱스 · 목록이 이력 안 읽음 · 상세 쿼리 수 일정 |
| `StructureTest` | 8 | 필수 폴더(auth 포함) · 허용 패키지만 · import 화이트리스트 · 레이어 경계 · `/app` 라우터 5개 가드 · 비밀번호 원문 칸 없음 |
| `ConnectArgsTest` · `LiveServerCleanupTest` | 2 · 1 | B6-2 에서 가져온 OCR 회귀 테스트 |

## 🔁 B6-2 에서 무엇이 바뀌었나
> 🧒 B6-2 「동네 게시판」의 뼈대(레이어·PRG·Depends 세션·검증)를 그대로 두고 그 위에 쌓았다. git 이력의 두 번째 커밋이 B6-2 코드 그대로다.

| B6-2 | B6-3 |
|---|---|
| 모델 1개(`Post`, 작성자 = 글자) | 모델 4개, `Post.author` = 회원(외래키 + 관계) |
| 누구나 모든 화면 | 공개(`/`·`/login`·`/signup`) / 보호(`/app/**`) |
| `?done=created` 로 안내 | 세션 flash 로 안내(주소가 깔끔해짐) |
| 없는 글만 전역 처리 | 404·403·409·로그인 필요를 전역 처리 |
| 의존성 5개 | 5개 + `itsdangerous`·`bcrypt` |
| 테스트 포트 8013 | 테스트 포트 8014 |

## 🤔 이렇게 해석했다
원문이 정하지 않은 부분은 이렇게 정했다.

- **주제**: 원문 예시의 「도서 대여 서비스」를 동아리 책장으로 — 회원·도서·대여기록(대여중 → 반납완료). B6-2 게시판은 「동아리 게시판」으로 남겨 회원과 연결했다.
- **세션 = 서명 쿠키**: 원문의 「서버 세션(쿠키)」을 Starlette `SessionMiddleware` 로 구현했다. 세션 내용이 서버 저장소가 아니라 서명된 쿠키에 있다는 차이는 [세션을 고른 이유](#-인증-방식-세션을-고른-이유)에 적었다.
- **권한**: 다단계 역할은 요구하지 않으므로 「로그인 여부」 + 「내 것인가(빌린 사람·작성자)」만 본다. 책 등록·삭제는 동아리 공용이라 회원 누구나(대여중이면 삭제 거부).
- **회원 탈퇴 화면은 없다**: 원문 기능 목록에 없다. 회원 삭제 시 정책(대여 기록 RESTRICT, 글 CASCADE)은 모델·주석·`tests/test_models.py` 로만 보였다.
- **포트**: 원문(B6-2)대로 앱은 8000, 자동 테스트만 8014(`TEST_PORT` 로 바꿀 수 있다).
- **동시 요청 보장은 SQLite 기준**: 「넣고 다시 세기」(3권 한도)와 「조건 붙인 DELETE 한 문장」(대여중 책 삭제 거부)은 SQLite 의 DB 전체 쓰기 잠금 위에서 맞다. PostgreSQL 로 옮기면 대여·삭제 전에 회원·책 행을 `SELECT … FOR UPDATE` 로 잠가야 한다(OCR 2회차 반려 사유).
- **로그인 실패 상태 코드**: 화면을 다시 그리되 401 로 응답한다(사람은 화면 문구로, 프로그램은 코드로 실패를 안다).
- **HTML `required` 생략**: 서버 검증 문구가 화면에서 보이도록 브라우저 검사를 일부러 걸지 않았다.

## 🔎 코드 리뷰(OCR) 기록
> 🧒 다른 AI 에게 코드를 보여 주고 「문제 없나」 물었다. 지적은 그대로 믿지 않고 **재현해 본 뒤** 맞는 것만 고쳤다.

| 회차 | 범위 | 지적 | 반영 | 반려 |
|---|---|---:|---:|---:|
| 1 | 뼈대 커밋 → 라우터·화면 커밋(로그인·대여·반납 동작) | 13 | 13 | 0 |
| 2 | 1회 이후 → README 커밋(OCR 1 수정·테스트) | 6 | 2 | 4 |

**1회차 — 13건 전부 재현해 보고 반영**(같은 원인 2쌍은 한 번에 고쳤다).

| # | 지적 | 재현 | 고친 것 · 고정한 테스트 |
|---:|---|---|---|
| 1 | 🔴 고정 기본 `SECRET_KEY` 로 세션 쿠키 위조 가능 | 옛 열쇠로 `{"member_id": 1}` 를 서명해 보내자 비밀번호 없이 `/app` 에 김코디로 들어가짐 | 열쇠가 없으면 실행마다 무작위(`main.py`) · `test_cookie_signed_with_old_public_key_is_rejected`. 지적은 「없으면 서버를 켜지 마라」였지만, 초보자가 따라 하기 그대로 켤 수 있어야 해서 무작위 열쇠로 바꿨다 |
| 2·3 | 🟠 로그인·가입 POST 에 CSRF 방어 없음(Lax 는 로그인 CSRF 를 못 막음) | `Origin: https://evil.example` 로 로그인 POST → 303 + 세션 쿠키 발급 | `auth/csrf.py` 출처 검사를 앱 전체 POST 에 · `test_cross_site_login_post_is_refused` |
| 4 | 🟡 `https_only=False` 가 배포에서도 고정 | 설정을 읽어 확인 | `HTTPS_ONLY=1` 환경변수 → 쿠키에 `secure`(curl 로 `Set-Cookie … secure` 확인) |
| 5·6 | 🟡 동시 가입 시 아이디 유일 제약 위반이 500 | 사전 확인을 건너뛴 가입 → 처리 안 된 `IntegrityError` | 저장소가 롤백 후 `UsernameTakenError` → 「이미 쓰고 있는 아이디입니다.」 · `test_duplicate_username_insert_becomes_form_error` |
| 7 | 🟡 3권 한도 확인과 저장 사이 틈 | 사전 확인 없이 저장소로 4권째 → 저장됨 | 넣은 뒤 같은 트랜잭션에서 다시 세어 넘치면 롤백 · `test_member_limit_holds_without_service_precheck` |
| 8 | 🟡 대여중 확인과 책 삭제 사이 틈 → 새 대여 기록까지 CASCADE 삭제 | 사전 확인 없이 대여중 책 삭제 → 대여중 기록도 사라짐 | 「대여중 아님」 조건을 건 `DELETE` 한 문장 · `test_delete_refuses_book_on_loan_atomically` |
| 9 | 🟢 모든 `IntegrityError` 를 「다른 회원이 빌림」으로 오분류 | 없는 책 번호로 저장 → 외래키 실패인데 「방금 다른 회원이 빌렸습니다」 | 유일 인덱스 위반만 골라 바꿈 · `test_foreign_key_failure_is_not_reported_as_borrowed` |
| 10 | 🟡 부분 유일 인덱스가 SQLite 전용 | PostgreSQL 로 DDL 을 뽑으면 `WHERE` 없는 전체 유일 인덱스 → 반납된 책을 다시 못 빌림 | `postgresql_where` 추가 · `test_active_index_keeps_where_on_postgresql` |
| 11 | 🟡 회원 상세 N+1(기록마다 책 쿼리) | 쿼리 수가 기록 수만큼 늘어남 | `MemberRepository.get_detail` 에 `selectinload` · `test_detail_pages_use_constant_queries` |
| 12 | 🟡 책 상세 N+1(이력마다 회원 쿼리) | 같음 | `BookRepository.get_detail` 에 `selectinload` · 같은 테스트 |
| 13 | 🟡 도서 목록이 모든 책의 지난 이력까지 읽음 | 목록 뒤 `book.loans` 가 이미 읽혀 있음 | 목록은 「대여중」 줄만 따로 한 번에(`active_loans_for`) · `test_book_list_does_not_load_history` |

**2회차 — 6건 중 2건 반영, 4건(같은 주장 2쌍) 반려.**

| # | 지적 | 판단 | 근거 · 처리 |
|---:|---|---|---|
| 1 | 🟠 출처 비교가 호스트·포트만 봄 — `https://` 출처가 `http://` 앱에 통과 | **반영** | `Origin: https://127.0.0.1:8014` 로 http 앱에 로그인 → 303 재현. 스킴까지 비교 · `test_other_scheme_same_host_is_refused` |
| 2 | 🟢 두 삭제 요청이 겹치면 늦은 쪽이 「대여중이라 못 지움」(409) | **반영** | 확인 직후 다른 세션이 먼저 지우게 해서 409 재현. 못 지웠으면 다시 조회해 없으면 404 · `test_book_deleted_by_someone_else_is_404_not_on_loan` |
| 3·4 | 🔴 PostgreSQL READ COMMITTED 에서는 「넣고 다시 세기」가 3권 한도를 못 지킨다 | 반려 | 이 앱이 실제로 도는 DB 는 SQLite 이고(PostgreSQL 드라이버는 허용 패키지 밖), SQLite 는 쓰기 잠금이 DB 전체라 두 INSERT 가 겹치지 않는다. 실서버에 같은 회원으로 12권 동시 대여를 보내 **303 3건 · 409 9건, 대여중 3권**을 확인했다. PostgreSQL 에서는 재현할 수 없어 아래 「이렇게 해석했다」에 「옮기면 회원 행 잠금 필요」로 남겼다 |
| 5·6 | 🔴 PostgreSQL 에서는 삭제 한 문장도 동시 대여와 겹칠 수 있다 | 반려 | 같은 이유. SQLite 실서버에서 「대여 ↔ 삭제」 동시 요청 15쌍을 보내 **둘 다 성공한 쌍 0, 책 없는 대여 기록 0** 을 확인했다 |

- 테스트로 고정한 지적은 고치기 전 코드에 새 테스트를 돌려 실패하는 것(빨강)을 먼저 확인했다.

## 📖 용어 사전
쉬운 말 순서로 적었다. 모르는 말이 나오면 여기서 찾는다. (B6-2 의 기본 용어 — 터미널·가상환경·라우터·서비스·저장소·ORM·PRG 등 — 도 그대로 쓴다.)

- **터미널**: 마우스 대신 글자로 컴퓨터에 일을 시키는 창.
- **가상환경(venv)**: 이 프로젝트 전용 파이썬 방. `(.venv)` 가 보이면 방 안이다.
- **pip / requirements.txt**: 패키지 설치 도구 / 「필요한 패키지 목록」 쪽지.
- **서버 / uvicorn / localhost:8000**: 요청을 기다렸다 답하는 프로그램 / 그 엔진 / 「내 컴퓨터의 8000 번 문」.
- **인증(Authentication)**: 「너 누구야?」 — 아이디·비밀번호로 회원임을 확인하는 것. 회원증 검사.
- **인가(Authorization)**: 「너 여기 들어와도 돼?」 — 확인된 사람이 이 기능을 써도 되는지 정하는 것. 회원 전용 방의 문지기.
- **로그인 / 로그아웃**: 회원증을 받기 / 돌려주기.
- **쿠키**: 서버가 브라우저에 맡겨 두는 작은 메모. 브라우저는 같은 사이트에 갈 때마다 그 메모를 자동으로 보여 준다.
- **세션**: 「이 브라우저는 김코디」라는 로그인 상태를 요청 사이에 이어 주는 것. 여기서는 서명된 쿠키 안에 들어 있다.
- **서명(itsdangerous)**: 쿠키에 찍는 도장. 내용을 한 글자라도 고치면 도장이 안 맞아 무효가 된다. 내용을 숨기지는 않는다.
- **SECRET_KEY**: 그 도장을 찍는 열쇠. 남이 알면 가짜 회원증을 만들 수 있다.
- **JWT**: 회원 정보를 담아 서명한 토큰 문자열. 주로 앱·API 에서 헤더에 실어 보낸다. 이 프로젝트는 쓰지 않았다.
- **해시 / bcrypt**: 되돌릴 수 없게 뒤섞은 값 / 비밀번호 전용 해시 방법. DB 가 털려도 원래 비밀번호를 바로 알 수 없다.
- **솔트(salt)**: 해시할 때 섞는 무작위 값. 같은 비밀번호라도 저장된 해시가 사람마다 다르다.
- **Depends(의존성 주입)**: 함수가 「로그인한 회원이 필요해」라고 적어 두면 FastAPI 가 먼저 확인해서 넣어 주는 방식.
- **가드(require_login)**: 보호 경로 앞에 선 문지기 함수.
- **공개 경로 / 보호 경로**: 아무나 / 로그인한 회원만 들어가는 주소.
- **리다이렉트 / 303**: 「저 주소로 다시 가」라는 답 / 「다음엔 GET 으로」라는 번호.
- **next**: 로그인 뒤 돌아갈 원래 주소.
- **열린 리다이렉트**: `next` 에 남의 사이트 주소를 넣어 사용자를 피싱 사이트로 보내는 속임수. `safe_next()` 가 막는다.
- **세션 고정**: 공격자가 미리 만든 세션으로 피해자를 로그인시키는 속임수. 로그인 때 세션을 비워서 막는다.
- **CSRF**: 다른 사이트가 몰래 내 브라우저로 POST 를 보내게 하는 공격. `same_site="lax"` 쿠키가 1차로 막는다.
- **모델 / 테이블**: 표 모양을 적은 파이썬 클래스 / DB 의 표.
- **외래키(FK)**: 다른 표의 번호를 적어 두는 칸. `loans.member_id` = 「이 기록은 몇 번 회원 것」.
- **1:N(일대다)**: 하나에 여러 개가 딸린 관계. 회원 1명 — 대여 기록 여러 줄.
- **N:M(다대다)**: 양쪽 다 여러 개인 관계. 회원 여러 명 — 책 여러 권. 중간 표(`Loan`)로 풀었다.
- **relationship / back_populates**: 외래키를 파이썬 속성(`member.loans`)으로 쓰게 해 주는 설정 / 그 속성을 양쪽(`loan.member`)에서 서로 이어 주는 설정.
- **cascade / delete-orphan**: 부모를 지울 때 자식도 같이 지우기 / 부모에서 떼어 낸 자식도 지우기.
- **RESTRICT**: 자식이 있으면 부모를 못 지우게 막기.
- **상태 변경 / 비즈니스 규칙**: 대여중 → 반납완료처럼 데이터의 단계가 바뀌는 것 / 「이미 대여중이면 못 빌린다」 같은 업무 규칙.
- **부분 유일 인덱스**: 「조건에 맞는 줄끼리만 중복 금지」 규칙. 여기선 대여중인 줄만 책마다 1개.
- **경쟁 상태(race)**: 두 요청이 거의 동시에 와서 둘 다 「아직 비었네」라고 판단해 버리는 상황.
- **상태 코드**: 200 성공 · 303 다른 곳으로 · 401 로그인 실패 · 403 권한 없음 · 404 없음 · 405 이 방식은 안 됨 · 409 지금 상태에선 안 됨 · 422 입력 틀림.
- **전역 예외 처리기**: 어디서 실패하든 같은 모양의 안내 화면으로 바꿔 주는 한 곳.
- **flash**: 리다이렉트 다음 화면에 한 번만 보여 주는 안내(「로그인했습니다」).
- **seed(예시 데이터)**: 처음 켤 때 넣어 두는 테스트 계정·책.
- **테스트 / unittest / cookiejar**: 자동 확인 코드 / 파이썬 기본 테스트 도구 / 쿠키를 기억하는 표준 라이브러리 상자.
- **Ctrl + C**: 터미널에서 돌고 있는 서버를 멈추는 단축키.
