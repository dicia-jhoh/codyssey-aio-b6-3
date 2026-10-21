"""인증·인가 — 비밀번호 해시(security) · 로그인 세션(session) · 보호 경로 가드(dependencies).

흐름:
    로그인 성공 → session.login() 이 세션 쿠키에 회원 번호를 적는다
    /app/** 요청 → dependencies.require_login (Depends) 이 쿠키의 회원 번호를 DB 와 대조
                → 없으면 LoginRequired 를 던지고, main.py 처리기가 /login 으로 보낸다
"""
