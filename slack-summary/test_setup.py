"""Test script to validate environment and module imports."""

import sys
import os

def test_imports():
    """Test that all modules can be imported."""
    try:
        from config import SLACK_TOKEN, NOTION_TOKEN, CLAUDE_API_KEY
        from slack_client import SlackClient
        from summarizer import summarize_channel
        from notion_client import NotionClient
        from email_client import EmailClient
        print("✓ All imports successful")
        return True
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False

def test_env_vars():
    """Test that all required environment variables are set."""
    required = [
        'SLACK_TOKEN', 'NOTION_TOKEN', 'CLAUDE_API_KEY',
        'GMAIL_SENDER', 'GMAIL_APP_PASSWORD', 'GMAIL_RECIPIENTS',
        'NOTION_DATABASE_ID'
    ]
    missing = [var for var in required if not os.getenv(var)]

    if missing:
        print(f"✗ Missing environment variables: {', '.join(missing)}")
        return False
    print("✓ All environment variables set")
    return True

if __name__ == "__main__":
    print("Testing Slack Channel Summarizer setup...\n")

    import_ok = test_imports()
    env_ok = test_env_vars()

    if import_ok and env_ok:
        print("\n✓ Setup validation passed!")
        sys.exit(0)
    else:
        print("\n✗ Setup validation failed!")
        sys.exit(1)
