"""
========================================================
  텔레그램 투자 뉴스 필터링 봇  (단일 파일 버전)
========================================================
처음 사용하시는 분도 아래 [설정 섹션]만 수정하면 바로 실행됩니다.
"""

# ================================================================
#  ★ 설정 섹션 ★  ← 이 부분만 본인 환경에 맞게 수정하세요
# ================================================================

# 모니터링할 채널 목록
#   · 채널 유저네임(@포함)을 입력하세요
#   · 여러 채널을 추가하려면 쉼표로 구분하여 한 줄씩 추가
SOURCE_CHANNELS = [
    "@awake_realstock",   # awake - 실시간 주식 공시 채널 (유저네임 확인 후 수정)
]

# 필터링할 키워드 목록
#   · 이 중 하나라도 메시지에 포함되면 전달됩니다
#   · 대소문자를 구분하지 않습니다 (siRNA = sirna = SIRNA 모두 잡힘)
KEYWORDS = [
    "올릭스",
    "에스앤에스텍",
    "siRNA",
    "블랭크 마스크",
    "하림지주",
]

# 키워드 강조 문자 (키워드 앞뒤에 붙습니다)
HIGHLIGHT = "⭐"

# ================================================================
#  여기서부터는 수정하지 않아도 됩니다
# ================================================================

import asyncio
import os
import re
from datetime import datetime
from pathlib import Path

# 외부 라이브러리 import (설치 필요: pip install telethon python-dotenv)
try:
    from dotenv import load_dotenv
    from telethon import TelegramClient, events
except ImportError:
    print(
        "\n[오류] 필요한 라이브러리가 설치되지 않았습니다.\n"
        "아래 명령어를 터미널에 입력하고 다시 실행해주세요:\n\n"
        "  pip install telethon python-dotenv\n"
    )
    raise SystemExit(1)

# .env 파일에서 API 키 로드
load_dotenv()


# ──────────────────────────────────────────────
#  유틸리티 함수들
# ──────────────────────────────────────────────

def check_env() -> tuple[str, str, str, int]:
    """
    .env 파일에서 필수 환경 변수를 읽어 반환합니다.
    누락된 항목이 있으면 친절한 안내 메시지와 함께 종료합니다.
    """
    api_id     = os.getenv("API_ID", "").strip()
    api_hash   = os.getenv("API_HASH", "").strip()
    phone      = os.getenv("PHONE_NUMBER", "").strip()
    target_raw = os.getenv("TARGET_CHAT_ID", "").strip()

    errors = []
    if not api_id:
        errors.append("  · API_ID 가 없습니다  → my.telegram.org 에서 발급")
    if not api_hash:
        errors.append("  · API_HASH 가 없습니다  → my.telegram.org 에서 발급")
    if not phone:
        errors.append("  · PHONE_NUMBER 가 없습니다  → 예: +821012345678")
    if not target_raw:
        errors.append("  · TARGET_CHAT_ID 가 없습니다  → 전달받을 채널/채팅 ID")

    if errors:
        print("\n[오류] .env 파일 설정이 올바르지 않습니다:\n")
        for e in errors:
            print(e)
        print("\n  → .env.example 파일을 참고하여 .env 파일을 만들어주세요.\n")
        raise SystemExit(1)

    return api_id, api_hash, phone, int(target_raw)


def find_keywords(text: str) -> list[str]:
    """메시지 텍스트에서 설정된 키워드를 찾아 목록으로 반환합니다."""
    if not text:
        return []
    found = []
    for kw in KEYWORDS:
        if re.search(re.escape(kw), text, flags=re.IGNORECASE):
            found.append(kw)
    return found


def highlight_text(text: str) -> str:
    """메시지 내 키워드를 ⭐키워드⭐ 형태로 강조합니다."""
    result = text
    for kw in KEYWORDS:
        result = re.sub(
            re.escape(kw),
            f"{HIGHLIGHT}{kw}{HIGHLIGHT}",
            result,
            flags=re.IGNORECASE,
        )
    return result


def build_message(
    original_text: str,
    source_name: str,
    source_username: str | None,
    matched_keywords: list[str],
) -> str:
    """
    전달할 메시지를 포맷합니다.

    예시 출력:
    ─────────────────────────────
    📡 출처: [awake 공시채널](https://t.me/awake_realstock)
    🔑 감지 키워드: `올릭스`, `siRNA`
    ⏰ 2024-01-15 14:32
    ──────────────────────────────
    [공시] ⭐올릭스⭐ 임상 3상 결과 발표...
    ─────────────────────────────
    """
    if source_username:
        clean_username = source_username.lstrip("@")
        source_line = f"📡 출처: [{source_name}](https://t.me/{clean_username})"
    else:
        source_line = f"📡 출처: {source_name}"

    kw_line   = "🔑 감지 키워드: " + ", ".join(f"`{k}`" for k in matched_keywords)
    time_line = "⏰ " + datetime.now().strftime("%Y-%m-%d %H:%M")
    divider   = "─" * 30
    body      = highlight_text(original_text)

    return "\n".join([source_line, kw_line, time_line, divider, body])


# ──────────────────────────────────────────────
#  메인 봇 로직
# ──────────────────────────────────────────────

async def main():
    # 1. 환경 변수 확인
    api_id, api_hash, phone, target_chat_id = check_env()

    # 2. 텔레그램 클라이언트 초기화
    #    session 파일(telegram_session.session)이 생성되어 다음 실행부터는 자동 로그인됩니다
    client = TelegramClient("telegram_session", int(api_id), api_hash)

    print("\n" + "=" * 52)
    print("  텔레그램 투자 뉴스 필터링 봇")
    print("=" * 52)
    print(f"  모니터링 채널 : {', '.join(SOURCE_CHANNELS)}")
    print(f"  필터 키워드   : {', '.join(KEYWORDS)}")
    print(f"  전달 대상     : {target_chat_id}")
    print("=" * 52)

    # 3. 로그인 (처음에는 인증 코드 입력 필요)
    await client.start(phone=phone)
    print("\n✅ 텔레그램 로그인 성공!\n")

    # 4. 소스 채널 엔티티 수집
    watched: dict[int, tuple[str, str | None]] = {}  # {entity_id: (name, username)}

    for ch in SOURCE_CHANNELS:
        try:
            entity   = await client.get_entity(ch)
            name     = getattr(entity, "title", ch)
            username = getattr(entity, "username", None)
            watched[entity.id] = (name, username)
            print(f"  ✅ 모니터링 등록: {name}  ({ch})")
        except Exception as exc:
            print(f"  ❌ 채널 접근 실패: {ch}")
            print(f"     → 오류: {exc}")
            print(f"     → 채널 유저네임(@xxx)이 올바른지, 해당 채널 멤버인지 확인해주세요.")

    if not watched:
        print("\n[종료] 접근 가능한 채널이 없습니다. SOURCE_CHANNELS 설정을 확인해주세요.")
        await client.disconnect()
        return

    print(f"\n[대기 중] 키워드 감지 시 {target_chat_id} 채널로 전달합니다...\n")

    # 5. 새 메시지 수신 핸들러 등록
    @client.on(events.NewMessage())
    async def handler(event):
        try:
            # 모니터링 대상 채널인지 확인
            sender_abs = abs(event.chat_id)
            matched_channel_id = next(
                (wid for wid in watched if abs(wid) == sender_abs), None
            )
            if matched_channel_id is None:
                return

            # 메시지 텍스트 추출
            text = (event.message.text or "").strip()
            if len(text) < 5:   # 너무 짧은 메시지(이모지만 있는 경우 등) 무시
                return

            # 키워드 검색
            matched = find_keywords(text)
            if not matched:
                return

            # 로그 출력
            name, username = watched[matched_channel_id]
            print(f"[{datetime.now().strftime('%H:%M:%S')}] 키워드 감지 in '{name}': {matched}")

            # 전달 메시지 작성 및 전송
            msg = build_message(text, name, username, matched)
            await client.send_message(
                entity=target_chat_id,
                message=msg,
                parse_mode="markdown",
                link_preview=False,
            )
            print(f"  → 전달 완료 ✓")

        except Exception as exc:
            print(f"[오류] 메시지 처리 실패: {exc}")

    # 6. 봇 실행 유지 (Ctrl+C 로 종료)
    await client.run_until_disconnected()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n봇이 종료되었습니다.")
