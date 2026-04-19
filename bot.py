"""
텔레그램 투자 뉴스 필터링 봇
==============================
여러 채널의 메시지를 모니터링하고, 설정한 키워드가 포함된 메시지만
지정된 채널로 전달합니다.
"""

import asyncio
import json
import os
import re
from datetime import datetime

from dotenv import load_dotenv
from telethon import TelegramClient, events
from telethon.tl.types import Channel, Chat

# .env 파일에서 환경 변수 로드
load_dotenv()

CONFIG_FILE = "config.json"


def load_config() -> dict:
    """config.json 파일을 읽어서 설정값을 반환합니다."""
    if not os.path.exists(CONFIG_FILE):
        print(f"[오류] {CONFIG_FILE} 파일이 없습니다. config.json을 먼저 설정해주세요.")
        raise FileNotFoundError(f"{CONFIG_FILE} not found")

    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        config = json.load(f)

    # 저장 폴더 경로 확인 및 생성
    config_path = config.get("settings", {}).get("config_path")
    if config_path and not os.path.exists(config_path):
        os.makedirs(config_path, exist_ok=True)
        print(f"[알림] 저장 폴더 생성: {config_path}")

    return config


def highlight_keywords(text: str, keywords: list, case_sensitive: bool, highlight_char: str) -> str:
    """
    메시지 텍스트에서 키워드를 찾아 강조 표시합니다.
    예: '삼성전자' -> '⭐삼성전자⭐'
    """
    highlighted = text
    flags = 0 if case_sensitive else re.IGNORECASE

    for keyword in keywords:
        pattern = re.escape(keyword)
        replacement = f"{highlight_char}{keyword}{highlight_char}"
        highlighted = re.sub(pattern, replacement, highlighted, flags=flags)

    return highlighted


def contains_keyword(text: str, keywords: list, case_sensitive: bool) -> list:
    """
    텍스트에 포함된 키워드 목록을 반환합니다.
    키워드가 없으면 빈 리스트를 반환합니다.
    """
    if not text:
        return []

    found = []
    flags = 0 if case_sensitive else re.IGNORECASE

    for keyword in keywords:
        pattern = re.escape(keyword)
        if re.search(pattern, text, flags=flags):
            found.append(keyword)

    return found


def format_forwarded_message(
    original_text: str,
    source_name: str,
    source_username: str,
    found_keywords: list,
    highlight_char: str,
    keywords: list,
    case_sensitive: bool,
) -> str:
    """
    전달할 메시지를 보기 좋게 포맷합니다.
    소스 채널 정보와 키워드 강조를 포함합니다.
    """
    # 키워드 강조
    highlighted_text = highlight_keywords(original_text, keywords, case_sensitive, highlight_char)

    # 소스 채널 표시
    if source_username:
        source_line = f"📡 출처: [{source_name}](https://t.me/{source_username.lstrip('@')})"
    else:
        source_line = f"📡 출처: {source_name}"

    # 감지된 키워드 목록
    keywords_line = f"🔑 감지 키워드: {', '.join(f'`{kw}`' for kw in found_keywords)}"

    # 시간 표시
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    time_line = f"⏰ {now}"

    # 최종 메시지 조합
    message = (
        f"{source_line}\n"
        f"{keywords_line}\n"
        f"{time_line}\n"
        f"{'─' * 30}\n"
        f"{highlighted_text}"
    )

    return message


async def get_entity_info(client: TelegramClient, channel_id) -> tuple:
    """채널/그룹의 이름과 유저네임을 반환합니다."""
    try:
        entity = await client.get_entity(channel_id)
        name = getattr(entity, "title", str(channel_id))
        username = getattr(entity, "username", None)
        return name, username
    except Exception:
        return str(channel_id), None


async def run_bot():
    """봇의 메인 실행 함수입니다."""
    # 환경 변수 읽기
    api_id = os.getenv("API_ID")
    api_hash = os.getenv("API_HASH")
    phone_number = os.getenv("PHONE_NUMBER")
    target_chat_id_str = os.getenv("TARGET_CHAT_ID")

    # 필수 환경 변수 확인
    missing = []
    if not api_id:
        missing.append("API_ID")
    if not api_hash:
        missing.append("API_HASH")
    if not phone_number:
        missing.append("PHONE_NUMBER")
    if not target_chat_id_str:
        missing.append("TARGET_CHAT_ID")

    if missing:
        print(f"[오류] .env 파일에 다음 항목이 없습니다: {', '.join(missing)}")
        print("       .env.example 파일을 참고하여 .env 파일을 만들어주세요.")
        return

    target_chat_id = int(target_chat_id_str)

    # 설정 파일 로드
    config = load_config()
    source_channels = config.get("source_channels", [])
    keywords = config.get("keywords", [])
    settings = config.get("settings", {})

    case_sensitive = settings.get("case_sensitive", False)
    highlight_char = settings.get("highlight_char", "⭐")
    min_length = settings.get("min_message_length", 10)
    send_source_info = settings.get("send_source_info", True)

    if not source_channels:
        print("[경고] config.json에 모니터링할 채널(source_channels)이 없습니다.")
    if not keywords:
        print("[경고] config.json에 필터링 키워드(keywords)가 없습니다.")

    print("=" * 50)
    print("  텔레그램 투자 뉴스 필터링 봇 시작")
    print("=" * 50)
    print(f"  모니터링 채널 수 : {len(source_channels)}개")
    print(f"  필터링 키워드   : {', '.join(keywords)}")
    print(f"  전달 대상 채널  : {target_chat_id}")
    print("=" * 50)

    # 텔레그램 클라이언트 생성
    client = TelegramClient("session_filter_bot", int(api_id), api_hash)

    await client.start(phone=phone_number)
    print("[완료] 텔레그램 로그인 성공!")

    # 소스 채널 엔티티 목록 구성
    watched_ids = set()
    channel_info_map = {}  # {entity_id: (name, username)}

    for ch in source_channels:
        try:
            entity = await client.get_entity(ch)
            eid = entity.id
            name = getattr(entity, "title", ch)
            username = getattr(entity, "username", None)
            watched_ids.add(eid)
            channel_info_map[eid] = (name, username)
            print(f"  ✅ 모니터링 등록: {name} ({ch})")
        except Exception as e:
            print(f"  ❌ 채널 접근 실패: {ch} → {e}")

    if not watched_ids:
        print("[오류] 모니터링 가능한 채널이 없습니다. config.json을 확인해주세요.")
        await client.disconnect()
        return

    print(f"\n[대기 중] 메시지 수신을 기다립니다...\n")

    @client.on(events.NewMessage())
    async def handler(event):
        """새 메시지가 수신될 때마다 실행되는 핸들러입니다."""
        try:
            # 소스 채널 체크
            sender_id = event.chat_id
            # 슈퍼그룹/채널은 음수 ID로 저장되는 경우가 있어 양수로 변환하여 비교
            abs_sender_id = abs(sender_id)
            matched_id = None
            for wid in watched_ids:
                if abs(wid) == abs_sender_id:
                    matched_id = wid
                    break

            if matched_id is None:
                return  # 모니터링 대상이 아닌 채널 무시

            # 메시지 텍스트 추출
            text = event.message.text or event.message.message or ""
            if len(text) < min_length:
                return

            # 키워드 필터링
            found_keywords = contains_keyword(text, keywords, case_sensitive)
            if not found_keywords:
                return

            # 채널 정보 가져오기
            name, username = channel_info_map.get(matched_id, (str(matched_id), None))

            print(f"[발견] '{name}' 에서 키워드 감지: {found_keywords}")

            # 전달 메시지 포맷
            formatted = format_forwarded_message(
                original_text=text,
                source_name=name,
                source_username=username,
                found_keywords=found_keywords,
                highlight_char=highlight_char,
                keywords=keywords,
                case_sensitive=case_sensitive,
            )

            # 대상 채널로 전송
            await client.send_message(
                entity=target_chat_id,
                message=formatted,
                parse_mode="markdown",
                link_preview=False,
            )
            print(f"  → 전달 완료 to {target_chat_id}")

        except Exception as e:
            print(f"[오류] 메시지 처리 중 오류 발생: {e}")

    # 봇 실행 유지
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(run_bot())
