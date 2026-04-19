"""
키워드 및 채널 관리 도구
========================
코딩 없이 명령줄에서 키워드와 채널을 쉽게 관리할 수 있습니다.

사용법:
  python manage_keywords.py list          # 현재 설정 전체 보기
  python manage_keywords.py add-kw 삼성전자  # 키워드 추가
  python manage_keywords.py del-kw 삼성전자  # 키워드 삭제
  python manage_keywords.py add-ch @channel_name  # 채널 추가
  python manage_keywords.py del-ch @channel_name  # 채널 삭제
"""

import json
import os
import sys

CONFIG_FILE = "config.json"


def load_config() -> dict:
    if not os.path.exists(CONFIG_FILE):
        return {
            "source_channels": [],
            "keywords": [],
            "settings": {
                "case_sensitive": False,
                "highlight_char": "⭐",
                "min_message_length": 10,
                "send_source_info": True,
                "config_path": "/home/user/test/data",
            },
        }
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        config = json.load(f)

    # 저장 폴더 경로 확인 및 생성
    config_path = config.get("settings", {}).get("config_path")
    if config_path and not os.path.exists(config_path):
        os.makedirs(config_path, exist_ok=True)

    return config


def save_config(config: dict):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    print(f"[저장 완료] {CONFIG_FILE}")


def cmd_list(config: dict):
    print("\n========== 현재 설정 ==========")
    print(f"\n[모니터링 채널] ({len(config['source_channels'])}개)")
    for i, ch in enumerate(config["source_channels"], 1):
        print(f"  {i}. {ch}")

    print(f"\n[필터링 키워드] ({len(config['keywords'])}개)")
    for i, kw in enumerate(config["keywords"], 1):
        print(f"  {i}. {kw}")

    s = config.get("settings", {})
    print(f"\n[기타 설정]")
    print(f"  대소문자 구분    : {'예' if s.get('case_sensitive') else '아니오'}")
    print(f"  키워드 강조 문자  : {s.get('highlight_char', '⭐')}")
    print(f"  최소 메시지 길이  : {s.get('min_message_length', 10)}자")
    print("================================\n")


def cmd_add_keyword(config: dict, keyword: str):
    keywords = config.setdefault("keywords", [])
    if keyword in keywords:
        print(f"[안내] '{keyword}' 는 이미 존재하는 키워드입니다.")
        return
    keywords.append(keyword)
    save_config(config)
    print(f"[추가 완료] 키워드 '{keyword}' 가 추가되었습니다.")


def cmd_del_keyword(config: dict, keyword: str):
    keywords = config.setdefault("keywords", [])
    if keyword not in keywords:
        print(f"[안내] '{keyword}' 키워드를 찾을 수 없습니다.")
        return
    keywords.remove(keyword)
    save_config(config)
    print(f"[삭제 완료] 키워드 '{keyword}' 가 삭제되었습니다.")


def cmd_add_channel(config: dict, channel: str):
    channels = config.setdefault("source_channels", [])
    if channel in channels:
        print(f"[안내] '{channel}' 은 이미 등록된 채널입니다.")
        return
    channels.append(channel)
    save_config(config)
    print(f"[추가 완료] 채널 '{channel}' 이 추가되었습니다.")


def cmd_del_channel(config: dict, channel: str):
    channels = config.setdefault("source_channels", [])
    if channel not in channels:
        print(f"[안내] '{channel}' 채널을 찾을 수 없습니다.")
        return
    channels.remove(channel)
    save_config(config)
    print(f"[삭제 완료] 채널 '{channel}' 이 삭제되었습니다.")


def print_help():
    print(__doc__)


def main():
    config = load_config()

    if len(sys.argv) < 2:
        print_help()
        return

    command = sys.argv[1].lower()

    if command == "list":
        cmd_list(config)

    elif command == "add-kw":
        if len(sys.argv) < 3:
            print("[오류] 추가할 키워드를 입력해주세요. 예: python manage_keywords.py add-kw 삼성전자")
            return
        cmd_add_keyword(config, sys.argv[2])

    elif command == "del-kw":
        if len(sys.argv) < 3:
            print("[오류] 삭제할 키워드를 입력해주세요. 예: python manage_keywords.py del-kw 삼성전자")
            return
        cmd_del_keyword(config, sys.argv[2])

    elif command == "add-ch":
        if len(sys.argv) < 3:
            print("[오류] 추가할 채널명을 입력해주세요. 예: python manage_keywords.py add-ch @channel_name")
            return
        cmd_add_channel(config, sys.argv[2])

    elif command == "del-ch":
        if len(sys.argv) < 3:
            print("[오류] 삭제할 채널명을 입력해주세요. 예: python manage_keywords.py del-ch @channel_name")
            return
        cmd_del_channel(config, sys.argv[2])

    else:
        print(f"[오류] 알 수 없는 명령어: '{command}'")
        print_help()


if __name__ == "__main__":
    main()
