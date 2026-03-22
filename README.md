# 📊 텔레그램 투자 뉴스 필터링 봇

코딩을 전혀 몰라도 설치하고 사용할 수 있는 텔레그램 투자 뉴스 필터링 봇입니다.

## ✨ 주요 기능

| 기능 | 설명 |
|------|------|
| 📡 다중 채널 모니터링 | 여러 텔레그램 채널의 메시지를 동시에 모니터링 |
| 🔑 키워드 필터링 | 설정한 키워드가 포함된 메시지만 선택 |
| 📤 자동 전달 | 필터링된 메시지를 내 채널로 자동 전달 |
| 🏷️ 출처 표시 | 어느 채널에서 온 메시지인지 표시 |
| ⭐ 키워드 강조 | 메시지 내 키워드를 시각적으로 강조 표시 |

---

## 📋 사전 준비 사항

### 필요한 것들
1. **Python 3.8 이상** — 프로그램 실행 환경
2. **텔레그램 계정** — 일반 사용자 계정 (봇 계정 아님)
3. **텔레그램 API 키** — my.telegram.org 에서 무료 발급

---

## 🚀 설치 방법 (단계별 가이드)

### 1단계: Python 설치

**Windows:**
1. [python.org](https://www.python.org/downloads/) 에 접속
2. "Download Python" 버튼 클릭
3. 설치 시 **"Add Python to PATH"** 체크박스 반드시 체크
4. 설치 완료 후 명령 프롬프트(cmd)에서 `python --version` 입력하여 확인

**Mac:**
1. 터미널 열기 (Spotlight에서 "터미널" 검색)
2. `python3 --version` 입력하여 설치 여부 확인
3. 없다면 [python.org](https://www.python.org/downloads/) 에서 다운로드

---

### 2단계: 프로젝트 폴더 설정

이 파일들이 있는 폴더로 이동합니다.

**Windows 명령 프롬프트(cmd):**
```
cd C:\Users\내이름\Desktop\telegram-bot
```

**Mac/Linux 터미널:**
```
cd ~/Desktop/telegram-bot
```

---

### 3단계: 필요한 라이브러리 설치

아래 명령어를 터미널/cmd에 입력하세요:

```bash
pip install -r requirements.txt
```

> 💡 Mac에서는 `pip3 install -r requirements.txt` 를 사용하세요.

설치가 완료되면 아래와 같은 메시지가 나옵니다:
```
Successfully installed telethon-1.36.0 ...
```

---

### 4단계: 텔레그램 API 키 발급

이것이 가장 중요한 단계입니다. 한 번만 하면 됩니다.

1. 브라우저에서 **https://my.telegram.org** 접속
2. 텔레그램에 등록된 전화번호로 로그인
3. **"API development tools"** 클릭
4. 앱 이름(아무 이름이나 가능, 예: `MyNewsBot`)과 플랫폼(`Other`) 선택 후 저장
5. 화면에 표시되는 **`api_id`** (숫자)와 **`api_hash`** (문자열) 복사해두기

---

### 5단계: .env 파일 만들기

`.env.example` 파일을 복사하여 `.env` 파일을 만들고 내용을 채웁니다.

**Windows cmd:**
```
copy .env.example .env
```

**Mac/Linux 터미널:**
```
cp .env.example .env
```

그 다음 메모장(Windows) 또는 텍스트 편집기로 `.env` 파일을 열어 아래와 같이 수정:

```
API_ID=여기에_숫자_api_id_입력
API_HASH=여기에_문자열_api_hash_입력
PHONE_NUMBER=+821012345678
TARGET_CHAT_ID=-1001234567890
```

> ⚠️ **주의**: `.env` 파일은 절대로 다른 사람에게 공유하지 마세요!

---

### 6단계: 대상 채널 ID 찾기

필터링된 메시지를 받을 채널의 ID가 필요합니다.

**방법 1 — @userinfobot 이용 (추천):**
1. 텔레그램에서 `@userinfobot` 검색 후 시작
2. 대상 채널에 이 봇을 초대하거나, 채널 링크를 봇에게 전달
3. 봇이 채널 ID를 알려줌 (예: `-1001234567890`)

**방법 2 — 웹 텔레그램 이용:**
1. [web.telegram.org](https://web.telegram.org) 접속
2. 대상 채널 클릭
3. 브라우저 주소창의 URL 확인 (예: `#-1001234567890` → ID는 `-1001234567890`)

발급된 ID를 `.env` 파일의 `TARGET_CHAT_ID=` 뒤에 입력하세요.

> 💡 채널에 봇을 관리자로 추가해야 메시지를 전송할 수 있습니다.

---

### 7단계: 모니터링 채널과 키워드 설정

`config.json` 파일을 메모장으로 열어 수정합니다:

```json
{
  "source_channels": [
    "@한국경제TV",
    "@mbc_news",
    "@coinness_live"
  ],
  "keywords": [
    "삼성전자",
    "비트코인",
    "금리인상",
    "코스피"
  ],
  "settings": {
    "case_sensitive": false,
    "highlight_char": "⭐",
    "min_message_length": 10,
    "send_source_info": true
  }
}
```

**설정 항목 설명:**

| 항목 | 설명 | 예시 |
|------|------|------|
| `source_channels` | 모니터링할 채널 목록 | `"@channel_name"` |
| `keywords` | 필터링할 키워드 목록 | `"비트코인"` |
| `case_sensitive` | 대소문자 구분 여부 | `false` (구분 안 함) |
| `highlight_char` | 키워드 강조 문자 | `"⭐"` |
| `min_message_length` | 최소 메시지 길이 (너무 짧은 메시지 무시) | `10` |

> 💡 채널 유저네임은 텔레그램 채널 링크에서 확인 가능합니다.
> 예: `t.me/coinness_live` → `@coinness_live`

---

## ▶️ 봇 실행

모든 설정이 완료되면 아래 명령어로 봇을 시작합니다:

```bash
python bot.py
```

**처음 실행 시:**
1. 전화번호로 인증 코드가 전송됩니다
2. 터미널에 인증 코드를 입력합니다
3. 2단계 인증(2FA)이 설정된 경우 비밀번호도 입력합니다
4. 이후 재실행 시에는 자동 로그인됩니다

**정상 실행 화면:**
```
==================================================
  텔레그램 투자 뉴스 필터링 봇 시작
==================================================
  모니터링 채널 수 : 3개
  필터링 키워드   : 삼성전자, 비트코인, 금리
  전달 대상 채널  : -1001234567890
==================================================
[완료] 텔레그램 로그인 성공!
  ✅ 모니터링 등록: 한국경제TV (@한국경제TV)
  ✅ 모니터링 등록: MBC뉴스 (@mbc_news)

[대기 중] 메시지 수신을 기다립니다...
```

**봇 종료:** `Ctrl + C`

---

## 🔧 키워드 & 채널 관리 (코딩 불필요)

`manage_keywords.py` 도구를 사용하면 쉽게 관리할 수 있습니다:

```bash
# 현재 설정 전체 보기
python manage_keywords.py list

# 키워드 추가
python manage_keywords.py add-kw 엔비디아

# 키워드 삭제
python manage_keywords.py del-kw 엔비디아

# 채널 추가
python manage_keywords.py add-ch @naver_finance

# 채널 삭제
python manage_keywords.py del-ch @naver_finance
```

---

## 📱 전달 메시지 예시

봇이 전달하는 메시지 형태:

```
📡 출처: [한국경제TV](https://t.me/한국경제TV)
🔑 감지 키워드: `삼성전자`, `코스피`
⏰ 2024-01-15 14:32
──────────────────────────────
[속보] ⭐삼성전자⭐ 주가 급등...
⭐코스피⭐ 2,600선 돌파 시도
외국인 매수세 지속 중
```

---

## ❓ 자주 묻는 질문

**Q: 봇을 24시간 실행하려면?**
- PC를 켜두어야 합니다.
- 서버(VPS)를 이용하면 24시간 운영 가능합니다. (월 5,000~15,000원 수준)

**Q: 여러 컴퓨터에서 동시에 실행하면 안 되나요?**
- 같은 계정으로 동시에 실행하면 오류가 날 수 있습니다.

**Q: 채널 멤버가 아니어도 되나요?**
- 공개 채널은 멤버가 아니어도 모니터링 가능합니다.
- 비공개 채널은 반드시 멤버여야 합니다.

**Q: `FloodWaitError` 오류가 나요.**
- 텔레그램의 임시 속도 제한입니다. 잠시 후 자동으로 해결됩니다.

---

## 📁 파일 구조

```
telegram-bot/
├── bot.py                # 메인 봇 코드
├── manage_keywords.py    # 키워드/채널 관리 도구
├── config.json           # 채널 및 키워드 설정
├── .env                  # API 키 (직접 생성, 공유 금지!)
├── .env.example          # .env 파일 예시
├── requirements.txt      # 필요한 라이브러리 목록
└── README.md             # 이 파일
```

---

## ⚠️ 주의 사항

- `.env` 파일에는 API 키가 있으므로 **절대 공유하지 마세요**
- 텔레그램 이용 약관을 준수하여 사용하세요
- 과도한 자동화는 계정 제한의 원인이 될 수 있습니다
