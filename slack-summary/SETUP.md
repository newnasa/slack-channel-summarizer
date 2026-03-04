# Detailed Setup Guide

This guide walks through obtaining all required credentials and setting up the Slack Channel Summarizer.

## Prerequisites Checklist

- [ ] Python 3.9 or later installed
- [ ] macOS (or Linux with cron)
- [ ] Access to Slack workspace as admin
- [ ] Google Gmail account
- [ ] Notion workspace
- [ ] Anthropic API account

## Step 1: Slack Token

### Get SLACK_TOKEN

1. Go to [api.slack.com](https://api.slack.com)
2. Click "Create New App" → "From scratch"
3. Enter app name (e.g., "Channel Summarizer")
4. Select your workspace
5. Go to "OAuth & Permissions" in the left menu
6. Under "Scopes", add these **User Token Scopes**:
   - `channels:read` - Read channel information
   - `chat:read` - Read messages
   - `users:read` - Read user information
7. Scroll to "OAuth Tokens for Your Workspace"
8. Click "Install to Workspace"
9. Copy the "User OAuth Token" (starts with `xoxp-` or similar)
10. Add to `.env`: `SLACK_TOKEN=xoxp-...`

## Step 2: Notion Integration

### Get NOTION_TOKEN and NOTION_DATABASE_ID

**Part A: Create Integration**
1. Go to [notion.so](https://notion.so)
2. Click your profile (top-left) → "Settings"
3. Go to "Connections" → "Develop or manage integrations"
4. Click "Create new integration"
5. Name it "Channel Summarizer"
6. Select your workspace
7. Click "Submit"
8. Copy the "Internal Integration Token"
9. Add to `.env`: `NOTION_TOKEN=ntn_...`

**Part B: Create Database**
1. In Notion, create a new page for summaries
2. Add a database with columns:
   - **Name** (Title) - Channel name with timestamp
   - **Channel** (Text) - Channel identifier
   - **Period** (Select) - 24h or 168h
   - **Message Count** (Number) - Number of messages
   - **Created** (Date) - Creation timestamp
3. Share database with your integration:
   - Database menu → "...more" → "Add connections"
   - Select your integration
4. Get the database ID from the URL
5. Add to `.env`: `NOTION_DATABASE_ID=abc123...`

## Step 3: Claude API Key

### Get CLAUDE_API_KEY

1. Go to [console.anthropic.com](https://console.anthropic.com)
2. Sign in or create account
3. Go to "API Keys"
4. Click "Create Key"
5. Copy the API key
6. Add to `.env`: `CLAUDE_API_KEY=sk-ant-...`

## Step 4: Gmail Configuration

### Setup Gmail for App Passwords

**Enable 2-Step Verification (required for App Passwords)**
1. Go to [myaccount.google.com](https://myaccount.google.com)
2. Click "Security" in left menu
3. Find "2-Step Verification" and enable it
4. Follow verification steps

**Create App Password**
1. Go to [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
2. Select "Mail" and "Mac" (or your OS)
3. Google generates a 16-character password
4. Copy this password (NOT your regular Gmail password!)
5. Add to `.env`: `GMAIL_APP_PASSWORD=abcd1234efgh5678`

**Email Addresses**
1. Add to `.env`: `GMAIL_SENDER=your-email@gmail.com`
2. Add recipients as comma-separated: `GMAIL_RECIPIENTS=email1@gmail.com,email2@gmail.com`

## Step 5: Install Dependencies

```bash
cd slack-summary
pip install -r requirements.txt
```

## Step 6: Validate Setup

```bash
python test_setup.py
```

Expected output:
```
Testing Slack Channel Summarizer setup...

✓ All imports successful
✓ All environment variables set

✓ Setup validation passed!
```

## Step 7: Test Run

```bash
# Manual test (24 hours)
./run_24h.sh

# Or
python slack_summarizer.py 24
```

Check logs:
```bash
tail -f logs/slack_summarizer.log
```

## Step 8: Setup Automated Jobs

```bash
./setup_cron.sh
```

Verify installation:
```bash
crontab -l
```

You should see two lines with run_24h.sh and run_weekly.sh.

## Troubleshooting

### Test Import Errors
If `python test_setup.py` fails on imports:
```bash
pip install --upgrade -r requirements.txt
```

### Gmail Authentication Fails
- ❌ Using regular Gmail password
- ✅ Must use 16-character App Password
- Check that 2FA is enabled

### Slack Token Fails
- ❌ Using Bot Token (xoxb-*)
- ✅ Must use User Token (xoxp-*)
- Check that required scopes are added

### Notion Connection Fails
- Verify integration token is correct
- Check that database is shared with integration
- Ensure database ID matches exactly

## Next Steps

1. ✅ Setup complete
2. Run first summary: `./run_24h.sh`
3. Check Notion database for created page
4. Check Gmail for summary email
5. Check logs: `logs/slack_summarizer.log`
6. Cron jobs now run automatically!

## Questions?

Check the logs for detailed error messages:
```bash
tail -50 logs/slack_summarizer.log
```

Error messages include context about what failed and how to fix it.
