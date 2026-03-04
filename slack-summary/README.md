# Slack Channel Summarizer

Automatically summarize all Slack channels daily and weekly using Claude AI, then save summaries to Notion and send via email.

## Features

- ✅ **Automatic Channel Scanning**: Fetches all channels from your Slack workspace
- ✅ **AI-Powered Summaries**: Uses Claude 3.5 Sonnet for intelligent analysis
- ✅ **Multiple Summaries**: 24-hour daily summaries and 1-week weekly summaries
- ✅ **Notion Integration**: Saves summaries to a Notion database with structured properties
- ✅ **Email Delivery**: Sends beautifully formatted HTML emails to multiple recipients
- ✅ **Automated Scheduling**: Uses macOS cron for hands-off operation
- ✅ **Error Resilience**: Gracefully handles failures per-channel without stopping the process

## Quick Start

### 1. Prerequisites

- Python 3.9+
- macOS (or Linux with cron support)
- Slack workspace with admin access
- Google Gmail account with 2FA enabled
- Notion workspace
- Anthropic Claude API key

### 2. Setup

```bash
# Clone or navigate to the project directory
cd slack-summary

# Copy environment template
cp .env.example .env

# Edit .env with your credentials
nano .env  # or your preferred editor

# Install Python dependencies
pip install -r requirements.txt

# Validate setup
python test_setup.py

# Install automated cron jobs
./setup_cron.sh
```

### 3. Manual Execution

```bash
# Run 24-hour summary
./run_24h.sh

# Run 1-week summary
./run_weekly.sh

# Or directly with Python
python slack_summarizer.py 24    # 24 hours
python slack_summarizer.py 168   # 1 week (168 hours)
```

## Architecture

```
slack-summary/
├── config.py              # Environment configuration
├── slack_client.py        # Slack API client for fetching channels/messages
├── summarizer.py          # Claude AI summarization module
├── notion_client.py       # Notion API client for saving summaries
├── email_client.py        # Gmail SMTP client for sending emails
├── slack_summarizer.py    # Main orchestration script
├── run_24h.sh            # Daily summary wrapper script
├── run_weekly.sh         # Weekly summary wrapper script
├── setup_cron.sh         # Cron job installation script
├── test_setup.py         # Setup validation script
├── requirements.txt      # Python dependencies
├── .env.example          # Environment variable template
├── .gitignore           # Git ignore rules
├── logs/                # Log files (created automatically)
├── README.md            # This file
└── SETUP.md             # Detailed setup guide
```

## How It Works

1. **Collection**: Fetches all non-archived channels and their messages from the past 24 hours (or 168 hours for weekly)
2. **Summarization**: Sends messages to Claude API for intelligent analysis
3. **Storage**: Saves summaries to Notion database with metadata (channel, period, message count)
4. **Distribution**: Sends formatted HTML email to configured recipients
5. **Scheduling**: Runs automatically via cron (9 AM daily, 9 AM Monday weekly)

## Configuration

See `SETUP.md` for detailed credential setup instructions for:
- Slack API token
- Notion integration token
- Claude API key
- Gmail App Password

## Troubleshooting

### Email not sending
- Verify Gmail 2FA is enabled
- Confirm using 16-character App Password (not regular password)
- Check GMAIL_SENDER and GMAIL_APP_PASSWORD in .env

### Slack channels not fetching
- Confirm SLACK_TOKEN is valid
- Check that bot/user has read access to all channels
- Verify token scopes include channels:read and chat:read

### Notion pages not creating
- Verify NOTION_TOKEN is valid
- Confirm database ID is correct
- Ensure integration has permission to database

## Logs

- **Main log**: `logs/slack_summarizer.log`
- **Daily cron**: `logs/cron_24h.log`
- **Weekly cron**: `logs/cron_weekly.log`

Check logs for detailed debugging information.

## Cron Schedule

- **Daily summaries**: 09:00 every day
- **Weekly summaries**: 09:00 every Monday

To view/modify:
```bash
crontab -l      # List current cron jobs
crontab -e      # Edit cron jobs
crontab -r      # Remove all cron jobs
```

## Development

For development or testing:
```bash
# Run with debug logging
LOGLEVEL=DEBUG python slack_summarizer.py 24

# Test with limited channels
python slack_summarizer.py 1  # 1 hour of messages
```

## License

This project is provided as-is for personal use.

## Support

For issues or questions, check the logs in the `logs/` directory for detailed error messages.
