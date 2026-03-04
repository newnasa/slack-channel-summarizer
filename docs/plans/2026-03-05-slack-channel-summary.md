# Slack 채널 요약 자동화 시스템 Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Slack 워크스페이스의 모든 채널을 매일/매주 모니터링하고 요약을 Notion과 Gmail로 자동 전송하는 시스템 구축

**Architecture:** Python 스크립트가 Slack MCP로 모든 채널의 메시지를 수집하고, Claude API로 각 채널을 요약한 후, Notion MCP로 문서를 작성하고 Gmail SMTP로 이메일을 발송합니다. macOS의 cron job으로 매일 자동 실행됩니다.

**Tech Stack:** Python 3.9+, Slack MCP, Notion MCP, Claude API (Sonnet 4.6), Gmail SMTP, macOS cron

---

## Task 1: 프로젝트 구조 및 설정 파일 생성

**Files:**
- Create: `slack-summary/config.py`
- Create: `slack-summary/requirements.txt`
- Create: `slack-summary/slack_summarizer.py` (skeleton)

**Step 1: config.py 작성**

```python
# slack-summary/config.py
import os
from datetime import datetime

# Slack & Notion 설정
SLACK_TOKEN = os.getenv("SLACK_TOKEN", "")
NOTION_TOKEN = os.getenv("NOTION_TOKEN", "")
CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY", "")

# Gmail 설정
GMAIL_SENDER = "new.nasa.ai@gmail.com"
GMAIL_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")  # Gmail App Password 필요
GMAIL_RECIPIENTS = [
    "new.nasa.ai@gmail.com",
    "kyuwon.0218@gmail.com"
]

# Notion Database ID (채널 요약 저장할 곳)
NOTION_DATABASE_ID = os.getenv("NOTION_DATABASE_ID", "")

# 시간 설정
HOURS_24 = 24
HOURS_168 = 168  # 1주일

# 로깅
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)
```

**Step 2: requirements.txt 작성**

```
slack-sdk==3.23.0
anthropic==0.28.0
notion-client==2.2.1
python-dotenv==1.0.0
```

**Step 3: slack_summarizer.py skeleton 작성**

```python
# slack-summary/slack_summarizer.py
import logging
from datetime import datetime
from config import LOG_DIR

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'{LOG_DIR}/slack_summarizer.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main():
    logger.info("Starting Slack channel summary automation...")
    # Tasks will be implemented in subsequent steps
    pass

if __name__ == "__main__":
    main()
```

**Step 4: Commit**

```bash
mkdir -p slack-summary
git add slack-summary/config.py slack-summary/requirements.txt slack-summary/slack_summarizer.py
git commit -m "init: setup slack-summary project structure"
```

---

## Task 2: Slack 채널 수집 모듈 구현

**Files:**
- Create: `slack-summary/slack_client.py`
- Modify: `slack-summary/slack_summarizer.py`

**Step 1: slack_client.py 작성 - 채널 목록 수집**

```python
# slack-summary/slack_client.py
import logging
from slack_sdk import WebClient
from config import SLACK_TOKEN

logger = logging.getLogger(__name__)

class SlackClient:
    def __init__(self):
        self.client = WebClient(token=SLACK_TOKEN)

    def get_all_channels(self):
        """공개 채널 및 비공개 채널 모두 수집"""
        channels = []
        cursor = None

        while True:
            response = self.client.conversations_list(
                exclude_archived=True,
                limit=100,
                cursor=cursor
            )
            channels.extend(response['channels'])

            cursor = response.get('response_metadata', {}).get('next_cursor')
            if not cursor:
                break

        logger.info(f"Found {len(channels)} channels")
        return channels

    def get_channel_messages(self, channel_id, hours=24):
        """특정 채널의 메시지 수집"""
        from datetime import datetime, timedelta
        import time

        oldest_time = datetime.now() - timedelta(hours=hours)
        oldest_timestamp = str(int(oldest_time.timestamp()))

        messages = []
        cursor = None

        while True:
            response = self.client.conversations_history(
                channel=channel_id,
                oldest=oldest_timestamp,
                limit=100,
                cursor=cursor
            )
            messages.extend(response['messages'])

            cursor = response.get('response_metadata', {}).get('next_cursor')
            if not cursor:
                break

        logger.info(f"Found {len(messages)} messages in {channel_id}")
        return messages
```

**Step 2: slack_summarizer.py 업데이트**

```python
# slack-summary/slack_summarizer.py (업데이트)
import logging
from datetime import datetime
from config import LOG_DIR
from slack_client import SlackClient

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'{LOG_DIR}/slack_summarizer.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main():
    logger.info("Starting Slack channel summary automation...")

    slack = SlackClient()
    channels = slack.get_all_channels()

    channel_data = {}
    for channel in channels:
        channel_id = channel['id']
        channel_name = channel['name']

        # 24시간 메시지 수집
        messages_24h = slack.get_channel_messages(channel_id, hours=24)

        channel_data[channel_name] = {
            'id': channel_id,
            'messages_24h': messages_24h
        }

    logger.info(f"Collected messages from {len(channel_data)} channels")
    return channel_data

if __name__ == "__main__":
    main()
```

**Step 3: pip install 테스트**

```bash
cd slack-summary
pip install -r requirements.txt
```

**Step 4: Commit**

```bash
git add slack-summary/slack_client.py slack-summary/slack_summarizer.py
git commit -m "feat: implement Slack channel and message collection"
```

---

## Task 3: Claude API를 통한 요약 생성 모듈

**Files:**
- Create: `slack-summary/summarizer.py`
- Modify: `slack-summary/slack_summarizer.py`

**Step 1: summarizer.py 작성**

```python
# slack-summary/summarizer.py
import logging
from anthropic import Anthropic
from config import CLAUDE_API_KEY

logger = logging.getLogger(__name__)

client = Anthropic(api_key=CLAUDE_API_KEY)

def summarize_channel(channel_name, messages):
    """채널 메시지를 요약"""
    if not messages:
        return {
            'summary': '이 기간에 메시지가 없습니다.',
            'key_messages': [],
            'flow': '활동 없음'
        }

    # 메시지 포맷팅
    formatted_messages = []
    for msg in messages:
        user = msg.get('user', 'Unknown')
        text = msg.get('text', '')
        ts = msg.get('ts', '')
        formatted_messages.append(f"[{ts}] {user}: {text}")

    messages_text = "\n".join(formatted_messages)

    # Claude를 통한 요약 요청
    prompt = f"""Slack 채널 '{channel_name}'의 메시지를 분석하고 다음을 제공하세요:

1. **간단 요약**: 이 채널에서 논의된 주요 내용 (2-3 문장)
2. **중요한 메시지**: 가장 중요한 메시지 3-5개 (요점만)
3. **전체 흐름**: 시간순으로 어떤 일이 일어났는지 (시작, 중간, 결말)

메시지들:
{messages_text}

한국어로 답변해주세요."""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return response.content[0].text
```

**Step 2: slack_summarizer.py 업데이트**

```python
# slack-summary/slack_summarizer.py (업데이트)
import logging
from datetime import datetime
from config import LOG_DIR
from slack_client import SlackClient
from summarizer import summarize_channel

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'{LOG_DIR}/slack_summarizer.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main():
    logger.info("Starting Slack channel summary automation...")

    slack = SlackClient()
    channels = slack.get_all_channels()

    summaries = {}
    for channel in channels:
        channel_id = channel['id']
        channel_name = channel['name']

        # 24시간 메시지 수집
        messages_24h = slack.get_channel_messages(channel_id, hours=24)

        # 요약 생성
        summary = summarize_channel(channel_name, messages_24h)
        summaries[channel_name] = summary
        logger.info(f"Summarized {channel_name}")

    logger.info(f"Generated summaries for {len(summaries)} channels")
    return summaries

if __name__ == "__main__":
    main()
```

**Step 3: Commit**

```bash
git add slack-summary/summarizer.py slack-summary/slack_summarizer.py
git commit -m "feat: implement Claude-based channel summarization"
```

---

## Task 4: Notion으로 요약 저장

**Files:**
- Create: `slack-summary/notion_client.py`
- Modify: `slack-summary/slack_summarizer.py`

**Step 1: notion_client.py 작성**

```python
# slack-summary/notion_client.py
import logging
from datetime import datetime
from notion_client import Client
from config import NOTION_TOKEN, NOTION_DATABASE_ID

logger = logging.getLogger(__name__)

class NotionClient:
    def __init__(self):
        self.client = Client(auth=NOTION_TOKEN)
        self.database_id = NOTION_DATABASE_ID

    def create_summary_page(self, channel_name, period_hours, summaries):
        """각 채널의 요약을 Notion에 저장"""

        content = f"""# {channel_name} 요약

**기간**: 지난 {period_hours}시간

{summaries[channel_name]}
"""

        response = self.client.pages.create(
            parent={"database_id": self.database_id},
            properties={
                "Title": {"title": [{"text": {"content": f"{channel_name} - {datetime.now().strftime('%Y-%m-%d %H:%M')}"}}]},
                "Channel": {"rich_text": [{"text": {"content": channel_name}}]},
                "Period": {"select": {"name": f"{period_hours}h"}},
                "Created": {"date": {"start": datetime.now().isoformat()}}
            },
            children=[
                {
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {
                        "rich_text": [{"type": "text", "text": {"content": summaries[channel_name]}}]
                    }
                }
            ]
        )

        logger.info(f"Created Notion page for {channel_name}")
        return response

    def create_summary_database_if_needed(self):
        """요약 저장용 Notion Database 생성 (기존 사용)"""
        logger.info(f"Using Notion Database: {self.database_id}")
```

**Step 2: slack_summarizer.py 업데이트**

```python
# slack-summary/slack_summarizer.py (업데이트)
import logging
from datetime import datetime
from config import LOG_DIR
from slack_client import SlackClient
from summarizer import summarize_channel
from notion_client import NotionClient

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'{LOG_DIR}/slack_summarizer.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main(period_hours=24):
    logger.info(f"Starting Slack channel summary automation for {period_hours}h period...")

    slack = SlackClient()
    notion = NotionClient()
    channels = slack.get_all_channels()

    summaries = {}
    for channel in channels:
        channel_id = channel['id']
        channel_name = channel['name']

        # 메시지 수집
        messages = slack.get_channel_messages(channel_id, hours=period_hours)

        # 요약 생성
        summary = summarize_channel(channel_name, messages)
        summaries[channel_name] = summary
        logger.info(f"Summarized {channel_name}")

    # Notion에 저장
    for channel_name in summaries:
        notion.create_summary_page(channel_name, period_hours, summaries)

    logger.info(f"Generated and saved summaries for {len(summaries)} channels")
    return summaries

if __name__ == "__main__":
    main(period_hours=24)
```

**Step 3: Commit**

```bash
git add slack-summary/notion_client.py slack-summary/slack_summarizer.py
git commit -m "feat: save summaries to Notion"
```

---

## Task 5: Gmail로 요약 이메일 발송

**Files:**
- Create: `slack-summary/email_client.py`
- Modify: `slack-summary/slack_summarizer.py`

**Step 1: email_client.py 작성**

```python
# slack-summary/email_client.py
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from config import GMAIL_SENDER, GMAIL_PASSWORD, GMAIL_RECIPIENTS

logger = logging.getLogger(__name__)

class EmailClient:
    def __init__(self):
        self.sender = GMAIL_SENDER
        self.password = GMAIL_PASSWORD
        self.recipients = GMAIL_RECIPIENTS

    def send_summary_email(self, summaries, period_hours):
        """요약을 이메일로 발송"""

        # HTML 본문 생성
        html_content = f"""
<html>
<head>
    <meta charset="utf-8">
</head>
<body style="font-family: Arial, sans-serif;">
    <h2>Slack 채널 요약 - {period_hours}시간</h2>
    <p>생성 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    <hr>
"""

        for channel_name, summary in summaries.items():
            html_content += f"""
    <h3>{channel_name}</h3>
    <pre style="background-color: #f4f4f4; padding: 10px; border-radius: 5px;">
{summary}
    </pre>
    <hr>
"""

        html_content += """
</body>
</html>
"""

        # 이메일 생성
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"Slack 채널 요약 - {period_hours}시간 ({datetime.now().strftime('%Y-%m-%d')})"
        msg['From'] = self.sender
        msg['To'] = ", ".join(self.recipients)

        # HTML 부분 추가
        msg.attach(MIMEText(html_content, 'html', 'utf-8'))

        # 발송
        try:
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
                server.login(self.sender, self.password)
                server.sendmail(self.sender, self.recipients, msg.as_string())
            logger.info(f"Email sent to {len(self.recipients)} recipients")
            return True
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return False
```

**Step 2: slack_summarizer.py 업데이트**

```python
# slack-summary/slack_summarizer.py (최종)
import logging
from datetime import datetime
from config import LOG_DIR
from slack_client import SlackClient
from summarizer import summarize_channel
from notion_client import NotionClient
from email_client import EmailClient

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'{LOG_DIR}/slack_summarizer.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main(period_hours=24):
    logger.info(f"Starting Slack channel summary automation for {period_hours}h period...")

    try:
        slack = SlackClient()
        notion = NotionClient()
        email = EmailClient()

        channels = slack.get_all_channels()
        summaries = {}

        for channel in channels:
            channel_id = channel['id']
            channel_name = channel['name']

            messages = slack.get_channel_messages(channel_id, hours=period_hours)
            summary = summarize_channel(channel_name, messages)
            summaries[channel_name] = summary
            logger.info(f"Summarized {channel_name}")

        # Notion에 저장
        for channel_name in summaries:
            notion.create_summary_page(channel_name, period_hours, summaries)

        # 이메일 발송
        email.send_summary_email(summaries, period_hours)

        logger.info(f"Successfully completed summary for {len(summaries)} channels")

    except Exception as e:
        logger.error(f"Error in main: {str(e)}", exc_info=True)
        raise

if __name__ == "__main__":
    main(period_hours=24)
```

**Step 3: .env 파일 작성 (설정)**

```bash
# slack-summary/.env
SLACK_TOKEN=xoxb-your-token
NOTION_TOKEN=ntn_your-token
CLAUDE_API_KEY=sk-ant-your-key
GMAIL_APP_PASSWORD=your-gmail-app-password
NOTION_DATABASE_ID=your-database-id
```

**Step 4: Commit**

```bash
git add slack-summary/email_client.py slack-summary/slack_summarizer.py slack-summary/.env.example
git commit -m "feat: implement email sending for summaries"
```

---

## Task 6: 로컬 테스트 및 환경 변수 검증

**Files:**
- Test: `slack-summary/slack_summarizer.py`

**Step 1: 환경 변수 설정**

```bash
cd slack-summary
cp .env.example .env
# .env 파일에 실제 토큰 및 비밀번호 입력
```

**Step 2: 24시간 요약 테스트 실행**

```bash
python slack_summarizer.py
```

Expected output:
```
2026-03-05 10:00:00 - INFO - Starting Slack channel summary automation for 24h period...
2026-03-05 10:00:05 - INFO - Found 15 channels
2026-03-05 10:00:10 - INFO - Summarized general
...
2026-03-05 10:01:00 - INFO - Created Notion page for general
...
2026-03-05 10:02:00 - INFO - Email sent to 2 recipients
2026-03-05 10:02:01 - INFO - Successfully completed summary for 15 channels
```

**Step 3: Commit**

```bash
git add slack-summary/.env
git commit -m "test: 24h summary generation and email sending"
```

---

## Task 7: 1주일 요약 모드 추가 및 스크립트 최적화

**Files:**
- Modify: `slack-summary/slack_summarizer.py`
- Create: `slack-summary/run_24h.sh`
- Create: `slack-summary/run_weekly.sh`

**Step 1: 메인 스크립트에 모드 추가**

```python
# slack-summary/slack_summarizer.py (최종 업데이트)
import logging
import sys
from datetime import datetime
from config import LOG_DIR
from slack_client import SlackClient
from summarizer import summarize_channel
from notion_client import NotionClient
from email_client import EmailClient

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'{LOG_DIR}/slack_summarizer.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main(period_hours=24):
    logger.info(f"Starting Slack channel summary automation for {period_hours}h period...")

    try:
        slack = SlackClient()
        notion = NotionClient()
        email = EmailClient()

        channels = slack.get_all_channels()
        summaries = {}

        for channel in channels:
            channel_id = channel['id']
            channel_name = channel['name']

            messages = slack.get_channel_messages(channel_id, hours=period_hours)
            summary = summarize_channel(channel_name, messages)
            summaries[channel_name] = summary
            logger.info(f"Summarized {channel_name}")

        # Notion에 저장
        for channel_name in summaries:
            notion.create_summary_page(channel_name, period_hours, summaries)

        # 이메일 발송
        email.send_summary_email(summaries, period_hours)

        logger.info(f"Successfully completed summary for {len(summaries)} channels")

    except Exception as e:
        logger.error(f"Error in main: {str(e)}", exc_info=True)
        raise

if __name__ == "__main__":
    period = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    main(period_hours=period)
```

**Step 2: run_24h.sh 작성**

```bash
#!/bin/bash
# slack-summary/run_24h.sh

cd /Users/newnasa/workspace/slack-summary
source .env
python slack_summarizer.py 24
```

**Step 3: run_weekly.sh 작성**

```bash
#!/bin/bash
# slack-summary/run_weekly.sh

cd /Users/newnasa/workspace/slack-summary
source .env
python slack_summarizer.py 168
```

**Step 4: 스크립트 실행 권한 추가**

```bash
chmod +x slack-summary/run_24h.sh
chmod +x slack-summary/run_weekly.sh
```

**Step 5: Commit**

```bash
git add slack-summary/slack_summarizer.py slack-summary/run_24h.sh slack-summary/run_weekly.sh
git commit -m "feat: add flexible period parameter and shell scripts"
```

---

## Task 8: macOS Cron 작업 설정

**Files:**
- Create: `slack-summary/setup_cron.sh`

**Step 1: setup_cron.sh 작성**

```bash
#!/bin/bash
# slack-summary/setup_cron.sh

SCRIPT_DIR="/Users/newnasa/workspace/slack-summary"

# 기존 crontab 백업
crontab -l > /tmp/crontab_backup.txt 2>/dev/null || true

# 새 crontab 설정 (기존 + 새로운 것)
(crontab -l 2>/dev/null || true; echo "") | grep -v "run_24h.sh\|run_weekly.sh" > /tmp/new_crontab.txt

# 24시간 요약: 매일 오전 9시
echo "0 9 * * * $SCRIPT_DIR/run_24h.sh >> $SCRIPT_DIR/logs/cron_24h.log 2>&1" >> /tmp/new_crontab.txt

# 1주일 요약: 매주 월요일 오전 9시
echo "0 9 * * 1 $SCRIPT_DIR/run_weekly.sh >> $SCRIPT_DIR/logs/cron_weekly.log 2>&1" >> /tmp/new_crontab.txt

# 새 crontab 설치
crontab /tmp/new_crontab.txt

echo "Cron jobs installed successfully!"
echo "24h summary: Daily at 09:00"
echo "Weekly summary: Every Monday at 09:00"
crontab -l
```

**Step 2: Cron 설정 실행**

```bash
bash slack-summary/setup_cron.sh
```

Expected output:
```
Cron jobs installed successfully!
24h summary: Daily at 09:00
Weekly summary: Every Monday at 09:00
0 9 * * * /Users/newnasa/workspace/slack-summary/run_24h.sh >> /Users/newnasa/workspace/slack-summary/logs/cron_24h.log 2>&1
0 9 * * 1 /Users/newnasa/workspace/slack-summary/run_weekly.sh >> /Users/newnasa/workspace/slack-summary/logs/cron_weekly.log 2>&1
```

**Step 3: Cron 작동 확인**

```bash
# 현재 설치된 crontab 확인
crontab -l

# 로그 확인 (실행 후)
tail -f /Users/newnasa/workspace/slack-summary/logs/cron_24h.log
```

**Step 4: Commit**

```bash
git add slack-summary/setup_cron.sh
git commit -m "ops: setup macOS cron for daily and weekly summaries"
```

---

## Task 9: 문서화 및 최종 검증

**Files:**
- Create: `slack-summary/README.md`
- Create: `slack-summary/SETUP.md`

**Step 1: README.md 작성**

```markdown
# Slack 채널 요약 자동화 시스템

Slack 워크스페이스의 모든 채널을 매일/매주 모니터링하고 요약을 Notion과 Gmail로 자동 전송합니다.

## 기능

- ✅ 모든 Slack 채널 자동 스캔
- ✅ Claude AI를 통한 지능형 요약 (간단 요약, 중요 메시지, 전체 흐름)
- ✅ 24시간 및 1주일 단위 요약
- ✅ Notion에 자동 저장
- ✅ Gmail로 자동 이메일 발송
- ✅ macOS cron으로 정기 자동 실행

## 구조

```
slack-summary/
├── config.py           # 설정 파일
├── slack_client.py    # Slack MCP 클라이언트
├── summarizer.py      # Claude 요약 모듈
├── notion_client.py   # Notion MCP 클라이언트
├── email_client.py    # Gmail SMTP 클라이언트
├── slack_summarizer.py # 메인 실행 스크립트
├── run_24h.sh         # 24시간 요약 실행 스크립트
├── run_weekly.sh      # 1주일 요약 실행 스크립트
├── setup_cron.sh      # Cron 설정 스크립트
├── .env               # 환경 변수 (gitignore)
├── requirements.txt   # Python 의존성
└── logs/              # 로그 파일 저장소
```

## 스케줄

- **24시간 요약**: 매일 오전 9시
- **1주일 요약**: 매주 월요일 오전 9시

## 로그

- `logs/slack_summarizer.log` - 메인 애플리케이션 로그
- `logs/cron_24h.log` - 24시간 요약 cron 로그
- `logs/cron_weekly.log` - 1주일 요약 cron 로그
```

**Step 2: SETUP.md 작성**

```markdown
# 설정 가이드

## 사전 요구사항

- Python 3.9+
- macOS (또는 Linux/Unix 계열 OS)
- Slack 워크스페이스 Admin 권한
- Google Gmail 계정
- Notion 워크스페이스
- Anthropic Claude API 계정

## 1단계: Python 의존성 설치

\`\`\`bash
cd slack-summary
pip install -r requirements.txt
\`\`\`

## 2단계: 환경 변수 설정

\`\`\`bash
cp .env.example .env
\`\`\`

필수 토큰들:

### SLACK_TOKEN
1. api.slack.com 접속
2. "Create New App" > "From scratch" > App 이름 입력
3. "OAuth & Permissions" > "User Token Scopes" 추가:
   - channels:read
   - chat:read
   - users:read
4. "Install App to Workspace"
5. 생성된 "User OAuth Token" 복사 → SLACK_TOKEN에 입력

### NOTION_TOKEN
1. notion.so에 로그인
2. Settings & members > Developer
3. "Create new integration"
4. "Internal Integration Token" 복사 → NOTION_TOKEN에 입력

### CLAUDE_API_KEY
1. console.anthropic.com에 로그인
2. API Keys 섹션에서 새 키 생성
3. 복사 → CLAUDE_API_KEY에 입력

### GMAIL_APP_PASSWORD
1. myaccount.google.com > Security
2. "App passwords" (2FA 활성화 필수)
3. 16자 비밀번호 생성
4. 복사 → GMAIL_APP_PASSWORD에 입력

### NOTION_DATABASE_ID
1. Notion에서 채널 요약을 저장할 Database 생성
2. 데이터베이스 URL: `https://notion.so/[DATABASE_ID]?v=...`
3. DATABASE_ID 추출하여 입력

## 3단계: 테스트 실행

\`\`\`bash
python slack_summarizer.py 24
\`\`\`

성공 메시지가 나오면 설정 완료!

## 4단계: Cron 자동화 설정

\`\`\`bash
bash setup_cron.sh
\`\`\`

설치된 cron 확인:
\`\`\`bash
crontab -l
\`\`\`

## 문제 해결

### 이메일 발송 실패
- Gmail 2단계 인증 활성화 확인
- App Password (16자)를 사용했는지 확인
- GMAIL_APP_PASSWORD가 정확한지 확인

### Slack 채널 접근 불가
- Bot/User Token이 올바른지 확인
- Workspace에 앱이 설치되었는지 확인
- 필요한 scopes이 모두 추가되었는지 확인

### Notion 저장 실패
- NOTION_TOKEN이 유효한지 확인
- 데이터베이스 ID가 정확한지 확인
- 통합 권한이 데이터베이스에 있는지 확인

## 수동 테스트

\`\`\`bash
# 24시간 요약
./run_24h.sh

# 1주일 요약
./run_weekly.sh
\`\`\`

## 로그 확인

\`\`\`bash
# 메인 로그
tail -f logs/slack_summarizer.log

# Cron 로그
tail -f logs/cron_24h.log
tail -f logs/cron_weekly.log
\`\`\`
```

**Step 3: Commit**

```bash
git add slack-summary/README.md slack-summary/SETUP.md
git commit -m "docs: add comprehensive setup and usage documentation"
```

---

## Summary

이 계획은 9개의 주요 작업으로 구성되어 있습니다:

1. **프로젝트 구조** - 기본 설정과 파일 구조
2. **Slack 채널 수집** - MCP를 통한 채널 및 메시지 수집
3. **요약 생성** - Claude API를 통한 지능형 요약
4. **Notion 저장** - MCP를 통한 요약 저장
5. **이메일 발송** - Gmail SMTP를 통한 자동 전송
6. **로컬 테스트** - 환경 설정 및 수동 테스트
7. **다중 모드** - 24시간/1주일 유연한 실행
8. **Cron 자동화** - macOS 스케줄 설정
9. **문서화** - 설정 가이드 및 사용 설명서

모든 작업이 완료되면 매일 오전 9시에 24시간 요약이 자동 생성되고, 매주 월요일 오전 9시에 1주일 요약이 자동 생성되어 Notion과 이메일로 전송됩니다.
