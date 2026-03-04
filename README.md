# Slack Channel Summarizer

> Automatically summarize all Slack channels daily and weekly using Claude AI, save to Notion, and distribute via email.

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Production Ready](https://img.shields.io/badge/status-production%20ready-green.svg)](#)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)

## 🎯 Overview

Slack Channel Summarizer is an intelligent automation system that:

1. **Collects** messages from all Slack channels
2. **Analyzes** them using Claude AI (Sonnet 4.6)
3. **Summarizes** with key points and conversation flow
4. **Stores** in Notion database for searchability
5. **Distributes** via email to stakeholders
6. **Runs automatically** via cron scheduling

Perfect for teams drowning in Slack messages who want intelligent summaries delivered automatically.

## ✨ Features

- ✅ **Automated Channel Monitoring** - Scans all non-archived channels daily/weekly
- ✅ **AI-Powered Summaries** - Claude generates 3-part summaries (summary, key points, flow)
- ✅ **Notion Integration** - Searchable database of all summaries with metadata
- ✅ **Email Distribution** - Professional HTML emails to multiple recipients
- ✅ **Scheduled Automation** - macOS cron (daily 9 AM, Monday 9 AM weekly)
- ✅ **Error Resilient** - Continues processing if individual channels fail
- ✅ **Production Grade** - Comprehensive logging, error handling, documentation

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- macOS or Linux
- Slack workspace (admin access)
- Google Gmail account (2FA required)
- Notion workspace
- Claude API key

### Installation

```bash
# 1. Clone this repository
git clone https://github.com/newnasa/slack-channel-summarizer.git
cd slack-channel-summarizer/slack-summary

# 2. Copy environment template
cp .env.example .env

# 3. Edit .env with your credentials (see SETUP.md)
nano .env

# 4. Install dependencies
pip install -r requirements.txt

# 5. Validate setup
python test_setup.py

# 6. Run your first summary
./run_24h.sh

# 7. Setup automated cron jobs
./setup_cron.sh
```

## 📖 Documentation

- **[SETUP.md](slack-summary/SETUP.md)** - Detailed credential setup guide (Slack, Notion, Claude, Gmail)
- **[slack-summary/README.md](slack-summary/README.md)** - How to use and troubleshoot
- **[PRD.md](PRD.md)** - Product requirements and architecture

## 🏗️ Architecture

```
Slack API
   ↓ (SlackClient)
Fetch all channels & messages (24h or 168h)
   ↓ (Summarizer)
Claude API generates 3-part summaries
   ↓ (NotionClient)
Save summaries to Notion database
   ↓ (EmailClient)
Send HTML email to recipients
   ↓ (Cron)
Run daily (9 AM) & weekly (Monday 9 AM)
```

## 📂 Project Structure

```
slack-channel-summarizer/
├── README.md                    # This file
├── PRD.md                       # Product requirements document
└── slack-summary/
    ├── config.py                # Environment configuration
    ├── slack_client.py          # Slack API client
    ├── summarizer.py            # Claude AI summarization
    ├── notion_client.py         # Notion API integration
    ├── email_client.py          # Gmail SMTP delivery
    ├── slack_summarizer.py      # Main orchestrator
    ├── run_24h.sh              # Daily summary script
    ├── run_weekly.sh           # Weekly summary script
    ├── setup_cron.sh           # Cron job installer
    ├── test_setup.py           # Setup validator
    ├── requirements.txt        # Python dependencies
    ├── .env.example            # Environment template
    ├── .gitignore             # Git ignore rules
    ├── README.md              # User guide
    ├── SETUP.md               # Setup instructions
    └── logs/                  # Execution logs
```

## 🔧 Configuration

All credentials are stored in `.env` (environment variables):

```bash
SLACK_TOKEN=xoxp-...           # Slack User OAuth token
NOTION_TOKEN=ntn_...           # Notion integration token
NOTION_DATABASE_ID=abc123...   # Notion database ID
CLAUDE_API_KEY=sk-ant-...      # Anthropic Claude API key
GMAIL_SENDER=your@gmail.com    # Email sender address
GMAIL_APP_PASSWORD=1234...     # Gmail 16-char app password
GMAIL_RECIPIENTS=email1@gmail.com,email2@gmail.com  # Recipients
```

See **[slack-summary/SETUP.md](slack-summary/SETUP.md)** for detailed instructions on obtaining each credential.

## ⏰ Scheduling

Summaries run automatically via cron:

- **Daily**: 9:00 AM every day (24-hour summaries)
- **Weekly**: 9:00 AM every Monday (168-hour summaries)

Logs are saved to `slack-summary/logs/`:
- `slack_summarizer.log` - Main application log
- `cron_24h.log` - Daily cron execution log
- `cron_weekly.log` - Weekly cron execution log

## 🧪 Testing

Validate your setup before running:

```bash
cd slack-summary
python test_setup.py
```

Expected output:
```
Testing Slack Channel Summarizer setup...

✓ All imports successful
✓ All environment variables set

✓ Setup validation passed!
```

## 🔍 Manual Execution

Run summaries manually anytime:

```bash
cd slack-summary

# 24-hour summary
./run_24h.sh

# 1-week summary
./run_weekly.sh

# Or directly with Python
python slack_summarizer.py 24     # 24 hours
python slack_summarizer.py 168    # 1 week
```

## 📊 How It Works

### 1. Channel Collection
- Fetches all non-archived channels from Slack
- Retrieves messages from last 24 hours (or 168 hours)
- Handles pagination for channels with 100+ messages

### 2. AI Summarization
- Sends messages to Claude API (Sonnet 4.6)
- Generates 3-part summaries:
  - **Summary**: 2-3 sentence overview
  - **Key Points**: 3-5 most important items
  - **Conversation Flow**: Timeline of discussion
- Returns up to 1024 tokens per summary

### 3. Notion Storage
- Creates database entry with:
  - Channel name (with timestamp)
  - Channel identifier
  - Time period (24h or 168h)
  - Message count
  - Creation timestamp
- Includes full summary content as page blocks

### 4. Email Distribution
- Generates professional HTML email
- Includes all channel summaries
- Shows next scheduled update
- Sends to all configured recipients via Gmail SMTP

### 5. Scheduling
- macOS cron runs scripts on schedule
- Logs all executions
- Continues if individual channels fail
- Email failure doesn't stop process

## 🛡️ Security

- **Credentials**: All stored in `.env` (gitignored, never committed)
- **Validation**: Required env vars validated at startup
- **Logging**: No sensitive information logged
- **SMTP**: Uses SSL encryption for email
- **Error Handling**: Graceful failures without exposing secrets

## 🐛 Troubleshooting

### Email Not Sending
- Confirm Gmail 2FA is enabled
- Use 16-character App Password (not regular password)
- Check GMAIL_SENDER matches the account

### Slack Connection Fails
- Verify SLACK_TOKEN is valid
- Confirm bot has read access to channels
- Check token hasn't expired

### Notion Pages Not Creating
- Verify NOTION_TOKEN and NOTION_DATABASE_ID
- Ensure integration has permission to database
- Check database has correct columns

See **[slack-summary/SETUP.md](slack-summary/SETUP.md)** for detailed troubleshooting.

## 📝 Logs

View recent activity:

```bash
# Main log
tail -50 slack-summary/logs/slack_summarizer.log

# Daily cron log
tail -50 slack-summary/logs/cron_24h.log

# Weekly cron log
tail -50 slack-summary/logs/cron_weekly.log
```

## 🚀 Deployment

### Option 1: Local macOS (Recommended)
1. Follow Quick Start above
2. Run `./setup_cron.sh` in slack-summary directory
3. Cron handles scheduling automatically

### Option 2: Server Deployment
- Run on dedicated Linux server
- Use system cron for scheduling
- Same setup process

## 📦 Dependencies

```
slack-sdk==3.23.0          # Slack API client
anthropic==0.28.0          # Claude API client
notion-client==2.2.1       # Notion API client
python-dotenv==1.0.0       # Environment variable loading
```

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to:
- Report bugs
- Suggest improvements
- Submit pull requests

## 💡 Future Enhancements

Potential improvements for future versions:
- Custom channel filtering
- Configurable summary schedules
- Direct Slack posting of summaries
- Message filtering (exclude bots, threads)
- Multi-language support
- Custom summary format templates
- Integration with other platforms (Discord, Teams)

## 📞 Support

For issues or questions:
1. Check logs in `slack-summary/logs/`
2. Review [slack-summary/SETUP.md](slack-summary/SETUP.md) for detailed setup
3. Check error messages in logs for specific guidance

## 🎓 Technology Stack

- **Language**: Python 3.9+
- **AI Model**: Claude 3.5 Sonnet
- **APIs**: Slack SDK, Notion Python Client, Gmail SMTP
- **Scheduling**: macOS/Linux cron
- **Hosting**: Local machine or server

## ✅ Status

**Production Ready** ✨

All 9 development tasks completed:
- ✅ Project structure & configuration
- ✅ Slack channel collection
- ✅ Claude AI summarization
- ✅ Notion database integration
- ✅ Gmail email delivery
- ✅ Local testing & validation
- ✅ Weekly summary mode & scripts
- ✅ macOS cron automation
- ✅ Comprehensive documentation

Ready for immediate deployment and use!

---

**Made with ❤️ by Claude Code** | [Project Planning](PRD.md) | [Setup Guide](slack-summary/SETUP.md)
