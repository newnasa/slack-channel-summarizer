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
