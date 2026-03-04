"""Configuration module for Slack Channel Summarizer.

Loads credentials and settings from environment variables.
Fails fast if required credentials are missing.
"""

import os


def _get_required_env(var_name: str) -> str:
    """Get required environment variable or raise error.

    Args:
        var_name: Name of environment variable

    Returns:
        Environment variable value

    Raises:
        ValueError: If environment variable is not set
    """
    value = os.getenv(var_name)
    if not value:
        raise ValueError(f"Required environment variable '{var_name}' is not set")
    return value


# Slack configuration
SLACK_TOKEN = _get_required_env("SLACK_TOKEN")

# Notion configuration
NOTION_TOKEN = _get_required_env("NOTION_TOKEN")
NOTION_DATABASE_ID = _get_required_env("NOTION_DATABASE_ID")

# Claude API configuration
CLAUDE_API_KEY = _get_required_env("CLAUDE_API_KEY")

# Gmail configuration
GMAIL_SENDER = _get_required_env("GMAIL_SENDER")
GMAIL_APP_PASSWORD = _get_required_env("GMAIL_APP_PASSWORD")

# Gmail recipients: comma-separated list in env var
GMAIL_RECIPIENTS_ENV = _get_required_env("GMAIL_RECIPIENTS")
GMAIL_RECIPIENTS = [email.strip() for email in GMAIL_RECIPIENTS_ENV.split(",")]

# Time periods (hours)
HOURS_24 = 24
HOURS_168 = 168  # 1 week

# Logging configuration
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)
