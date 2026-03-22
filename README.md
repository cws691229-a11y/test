# 📊 텔레그램 투자 뉴스 필터링 봇

> "awake - 실시간 주식 공시 채널"에서 지정 키워드 메시지만 골라 내 채널로 전달합니다.

**필터링 키워드:** 올릭스 / 에스앤에스텍 / siRNA / 블랭크 마스크 / 하림지주

---

## 📁 파일 구성

```
telegram-bot/
├── news_filter_bot.py   ← 봇 전체 코드 (이 파일 하나로 실행)
├── .env                 ← API 키 저장 (직접 만들어야 함, 절대 공유 금지)
├── .env.example         ← .env 작성 예시
└── README.md            ← 지금 읽는 파일
```

---

## 🛠 필요한 라이브러리

| 라이브러리 | 용도 |
|-----------|------|
| `telethon` | 텔레그램 메시지 수신·전송 |
| `python-dotenv` | .env 파일에서 API 키 읽기 |

**설치 명령어 (터미널에 한 번만 입력):**
```
pip install telethon python-dotenv
```

---

## 🚀 처음부터 끝까지 실행 방법

### 터미널(명령 프롬프트)을 처음 여는 분을 위한 안내

---

### STEP 1 — 터미널 열기

**Windows:**
1. 키보드에서 `Windows 키 + R` 누르기
2. `cmd` 입력 후 엔터
3. 검은 창이 뜨면 성공

**Mac:**
1. `Command(⌘) + Space` 눌러 Spotlight 열기
2. `터미널` 입력 후 엔터
3. 흰색/검은색 창이 뜨면 성공

---

### STEP 2 — Python 설치 확인

터미널에 아래를 입력하고 엔터:
```
python --version
```

`Python 3.10.x` 같은 버전이 나오면 이미 설치됨 → STEP 3으로 이동

버전이 안 나오면:
- [python.org/downloads](https://www.python.org/downloads/) 에서 다운로드
- 설치 화면에서 **"Add Python to PATH"** 체크 필수!
- 설치 후 터미널을 닫고 다시 열기

---

### STEP 3 — 봇 파일 폴더로 이동

터미널에서 이 파일들이 있는 폴더로 이동합니다.

**예시 — Windows에서 바탕화면의 telegram-bot 폴더인 경우:**
```
cd C:\Users\내사용자이름\Desktop\telegram-bot
```

**예시 — Mac에서 바탕화면의 telegram-bot 폴더인 경우:**
```
cd ~/Desktop/telegram-bot
```

> 💡 폴더 경로를 모르면:
> - Windows: 해당 폴더에서 주소창 클릭 → 경로 복사
> - Mac: 해당 폴더에서 오른쪽 클릭 → "정보 가져오기" → 위치 확인

---

### STEP 4 — 라이브러리 설치

터미널에 입력:
```
pip install telethon python-dotenv
```

설치 완료 메시지가 나오면 성공.
Mac에서 오류가 나면 `pip3` 로 바꿔 시도:
```
pip3 install telethon python-dotenv
```

---

### STEP 5 — 텔레그램 API 키 발급

이 단계가 가장 중요합니다. **한 번만** 하면 됩니다.

1. 브라우저에서 **https://my.telegram.org** 접속
2. 텔레그램에 가입한 전화번호 입력 → 인증 코드 입력
3. **"API development tools"** 클릭
4. 아래 항목 입력 후 저장:
   - App title: `MyNewsBot` (아무 이름이나 가능)
   - Short name: `mynewsbot` (소문자, 공백 없이)
   - Platform: `Other`
5. 생성된 **`App api_id`** (8자리 숫자)와 **`App api_hash`** (32자리 문자) 메모장에 복사

---

### STEP 6 — 내 채널 ID 찾기

필터링 메시지를 받을 개인 채널의 ID가 필요합니다.

**방법: @userinfobot 이용**
1. 텔레그램 앱에서 `@userinfobot` 검색 후 "시작" 클릭
2. 내 채널에 이 봇을 관리자로 초대
3. 채널에서 아무 메시지 전달(Forward) → 봇이 ID 알려줌
4. 결과에서 `Id:` 다음에 오는 숫자가 채널 ID (예: `-1001234567890`)

> 또는 웹 텔레그램(web.telegram.org) 에서 채널 열기 →
> 주소창 URL의 숫자 부분이 ID

---

### STEP 7 — .env 파일 만들기

이 파일에 API 키를 안전하게 보관합니다.

**방법 A — 복사 후 편집 (권장):**

Windows:
```
copy .env.example .env
```
Mac/Linux:
```
cp .env.example .env
```

그다음 메모장(Windows) 또는 TextEdit(Mac)으로 `.env` 파일 열기.

**방법 B — 직접 만들기:**
메모장을 열고 아래 내용 그대로 입력한 뒤 파일 이름을 `.env` 로 저장:

```
API_ID=여기에숫자만입력
API_HASH=여기에문자열입력
PHONE_NUMBER=+821012345678
TARGET_CHAT_ID=-1001234567890
```

실제 입력 예시:
```
API_ID=87654321
API_HASH=a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4
PHONE_NUMBER=+821098765432
TARGET_CHAT_ID=-1009876543210
```

> ⚠️ 주의사항:
> - `=` 앞뒤에 띄어쓰기 없이 입력
> - 따옴표(`"`, `'`) 없이 입력
> - 이 파일은 **절대 카카오톡, 이메일, 카페에 공유하지 마세요**

---

### STEP 8 — 채널 유저네임 확인 및 설정

`news_filter_bot.py` 파일을 메모장으로 열어 SOURCE_CHANNELS 부분을 수정합니다.

**awake 채널 유저네임 확인 방법:**
1. 텔레그램에서 "awake - 실시간 주식 공시 채널" 채널 열기
2. 채널 이름 클릭 → 채널 정보 보기
3. 링크/유저네임 확인 (예: `t.me/awake_kr` → 유저네임은 `@awake_kr`)

`news_filter_bot.py` 파일 상단의 이 부분을 수정:
```python
SOURCE_CHANNELS = [
    "@awake_kr",   # ← 실제 유저네임으로 교체
]
```

---

### STEP 9 — 봇 실행

터미널에서:
```
python news_filter_bot.py
```

Mac에서 오류 시:
```
python3 news_filter_bot.py
```

**처음 실행 시 과정:**
```
텔레그램 투자 뉴스 필터링 봇
==================================================
Please enter your phone (or bot token): +821012345678  ← 입력
Please enter the code you received: 12345              ← 입력
✅ 텔레그램 로그인 성공!
  ✅ 모니터링 등록: awake 공시채널
[대기 중] 키워드 감지 시 -100xxx 채널로 전달합니다...
```

- 로그인 후 `telegram_session.session` 파일이 생성됩니다
- 다음 실행부터는 자동 로그인됩니다
- **봇 종료:** `Ctrl + C`

---

## 📱 전달 메시지 예시

키워드가 감지되면 아래와 같은 형태로 내 채널에 전달됩니다:

```
📡 출처: awake 공시채널
🔑 감지 키워드: `올릭스`, `siRNA`
⏰ 2024-01-15 14:32
──────────────────────────────
[공시] ⭐올릭스⭐ 주식회사 ─ 임상3상 결과 발표
⭐siRNA⭐ 기반 치료제 FDA 승인 신청 완료
```

---

## 🔑 키워드 변경 방법

`news_filter_bot.py` 파일을 메모장으로 열어 상단의 KEYWORDS 부분을 수정:

```python
KEYWORDS = [
    "올릭스",
    "에스앤에스텍",
    "siRNA",
    "블랭크 마스크",
    "하림지주",
    "새로운키워드",   # ← 이렇게 줄 추가
]
```

수정 후 저장하고 봇을 재시작하면 적용됩니다.

---

## ❓ 자주 묻는 질문

**Q: `ModuleNotFoundError: No module named 'telethon'` 오류가 나요.**
STEP 4를 다시 진행해주세요. `pip install telethon python-dotenv`

**Q: `채널 접근 실패` 오류가 나요.**
- 채널 유저네임(@xxx)이 정확한지 확인
- 해당 채널의 멤버인지 확인 (공개 채널은 멤버 불필요)
- `@` 포함하여 입력했는지 확인

**Q: `FloodWaitError` 오류가 나요.**
텔레그램의 임시 요청 제한입니다. 잠시 기다렸다가 다시 실행해주세요.

**Q: 24시간 계속 켜두려면?**
PC가 켜져 있는 동안만 동작합니다. 항상 켜두고 싶다면 카페에 문의하거나 VPS 서버 이용을 고려해보세요.

**Q: 메시지가 전달이 안 돼요.**
- `.env` 파일의 `TARGET_CHAT_ID` 가 올바른지 확인
- 봇 계정(또는 본인 계정)이 대상 채널의 관리자인지 확인

---

## 🔒 API 키 보안 관리

| 해야 할 것 | 하면 안 되는 것 |
|-----------|--------------|
| .env 파일을 혼자만 보관 | .env 파일을 카카오톡/이메일로 전송 |
| .gitignore 에 .env 포함 | GitHub 등에 .env 업로드 |
| PC 비밀번호 설정 | 공용 PC에서 실행 |
| 주기적으로 API Hash 갱신 | 같은 키를 타인과 공유 |

> telegram_session.session 파일도 외부에 공유하지 마세요.
> 이 파일이 있으면 인증 없이 계정에 접근할 수 있습니다.
