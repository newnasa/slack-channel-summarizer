# Slack Channel Summarizer - Product Requirements Document (PRD)

## 1. Executive Summary

**Product Name:** Slack Channel Summarizer
**Version:** 1.0
**Date:** March 2026
**Status:** Production Ready

Slack Channel Summarizer is an automated intelligence system that monitors all Slack channels, generates AI-powered summaries using Claude, stores them in Notion, and distributes them via email on a daily and weekly basis.

## 2. Problem Statement

### Current Challenges
- **Information Overload**: Teams across multiple Slack channels generate hundreds of messages daily
- **Knowledge Loss**: Important discussions and decisions get buried in chat history
- **Time Inefficiency**: Team members spend time catching up on missed conversations
- **No Central Repository**: Summaries exist only in chat; difficult to reference later
- **No Distribution**: Important updates don't reach all stakeholders automatically

## 3. Solution Overview

Slack Channel Summarizer automates the process of:
1. Collecting messages from all workspace channels
2. Analyzing them with Claude AI for intelligent summarization
3. Storing summaries in Notion for searchability and archival
4. Distributing via email to all stakeholders

## 4. Target Users

- **Primary**: Engineering/Product teams using Slack heavily
- **Secondary**: Any organization needing async communication summaries
- **Admin**: Workspace admins, team leads, knowledge managers

## 5. Key Features

### 5.1 Automated Channel Monitoring
- Scans all non-archived Slack channels
- Fetches messages from last 24 hours or 1 week
- Handles pagination for channels with 100+ messages
- Gracefully continues if individual channels fail

### 5.2 AI-Powered Summarization
- Uses Claude 3.5 Sonnet for analysis
- Generates three sections per channel:
  - **Brief Summary**: 2-3 sentence overview
  - **Key Points**: 3-5 most important messages
  - **Conversation Flow**: Timeline of discussion progression
- Preserves important context and decisions

### 5.3 Notion Integration
- Creates database entries for each summary
- Stores metadata: channel name, period, message count, timestamp
- Enables searching and filtering historical summaries
- Supports future integrations with other tools

### 5.4 Email Distribution
- Sends professionally formatted HTML emails
- Includes all channel summaries in single email
- Supports multiple recipients
- Shows next update time

### 5.5 Automated Scheduling
- Daily summaries: 9 AM every day (24-hour window)
- Weekly summaries: 9 AM every Monday (168-hour window)
- Uses macOS cron for reliability
- Logs all executions for debugging

## 6. Technical Architecture

### 6.1 Technology Stack
- **Language**: Python 3.9+
- **AI**: Claude API (Sonnet 4.6)
- **APIs**: Slack SDK, Notion Python Client, Gmail SMTP
- **Scheduling**: macOS/Linux cron
- **Hosting**: Local macOS (user's machine)

### 6.2 Component Architecture
```
SlackClient
  └─ Fetches channels and messages

Claude Summarizer
  └─ Analyzes messages and generates summaries

NotionClient
  └─ Saves summaries to database

EmailClient
  └─ Distributes via Gmail

Main Orchestrator
  └─ Coordinates all components

Cron Scheduler
  └─ Runs daily and weekly
```

### 6.3 Data Flow
```
Slack API → Message Collection
         ↓
Claude API → Summarization
         ↓
Notion API → Storage
         ↓
Gmail SMTP → Distribution
         ↓
Cron → Scheduled Execution
```

## 7. Requirements

### 7.1 Functional Requirements

**FR-1: Channel Collection**
- Must fetch all non-archived channels from Slack workspace
- Must retrieve messages from specified time period (24h or 168h)
- Must handle pagination for channels with 100+ messages
- Must continue processing if individual channel fails

**FR-2: Summarization**
- Must use Claude API for analysis
- Must generate 3 sections: summary, key points, flow
- Must preserve important context and decisions
- Must limit to 1024 tokens per summary

**FR-3: Notion Storage**
- Must create database entries with: Name, Channel, Period, Message Count, Created
- Must include summary content in page blocks
- Must return page ID for tracking
- Must continue on individual failure

**FR-4: Email Distribution**
- Must support multiple recipients
- Must generate professional HTML formatting
- Must include all channel summaries in single email
- Must show next scheduled update time

**FR-5: Automation**
- Must run daily at 9 AM (24-hour summaries)
- Must run Monday at 9 AM (weekly summaries)
- Must log all executions
- Must continue even if email fails

### 7.2 Non-Functional Requirements

**NFR-1: Security**
- Must use environment variables for all credentials
- Must not log sensitive information
- Must validate all required env vars at startup
- Must use secure SMTP (SSL) for email

**NFR-2: Reliability**
- Must handle Slack API errors gracefully
- Must continue processing if individual channels fail
- Must retry on transient failures
- Must provide clear error logging

**NFR-3: Performance**
- Must complete daily summary in <5 minutes
- Must complete weekly summary in <15 minutes
- Must handle workspaces with 50+ channels efficiently

**NFR-4: Maintainability**
- Must include comprehensive logging
- Must have clear code documentation
- Must provide setup and troubleshooting guides
- Must include test validation script

## 8. Acceptance Criteria

- [x] All channels scanned and summarized successfully
- [x] Summaries saved to Notion database with correct properties
- [x] Email delivered to all recipients with proper formatting
- [x] Cron jobs installed and running on schedule
- [x] Logs created and contain expected information
- [x] Error handling prevents complete failure on partial issues
- [x] Documentation enables users to set up independently
- [x] All credentials stored securely in .env

## 9. Success Metrics

**Technical Metrics:**
- 99%+ channel summary success rate
- <300 seconds for daily execution
- <900 seconds for weekly execution
- Zero credential exposure in logs

**User Metrics:**
- Summaries available in Notion within 5 minutes of execution
- Email delivered to all recipients
- Zero manual intervention required after setup

## 10. Timeline

**Phase 1 (Completed)**: Development and Implementation
- Days 1-5: Core modules (Slack, Claude, Notion, Email)
- Days 6: Testing and error handling
- Days 7-9: Automation, scripting, and documentation

**Phase 2 (Complete)**: Deployment
- User credential setup
- Cron configuration
- Validation and testing

## 11. Dependencies

### External Services
- **Slack**: API token, workspace access
- **Claude**: API key, credit balance
- **Notion**: Integration token, database
- **Gmail**: App password, SMTP access

### System Requirements
- Python 3.9+
- macOS or Linux
- Consistent internet connection
- Cron or equivalent scheduler

## 12. Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|-----------|
| API Rate Limits | Summaries delayed or skipped | Implement backoff; continue processing |
| Invalid Credentials | System fails to start | Validate env vars at startup |
| Network Failure | No summaries generated | Retry logic; detailed error logging |
| Large Workspaces | Slow performance | Pagination; efficient message handling |
| Email Failures | Summaries not distributed | Email failure doesn't stop process |

## 13. Future Enhancements

- Custom channel filtering (summarize only specific channels)
- Configurable summary schedule
- Direct Slack posting of summaries
- Message filtering (exclude bot messages, threads)
- Multi-language support
- Custom summary format templates
- Integration with other platforms (Discord, Teams)

## 14. Appendix

### A. Technology Choices

**Why Claude Sonnet 4.6?**
- Best balance of speed and quality
- Cost-effective for high-volume summarization
- Excellent at understanding context in conversations

**Why Notion?**
- Searchable, organized storage
- Easy to browse historical summaries
- Integration with other workflows

**Why Email?**
- Simple distribution mechanism
- Works for all stakeholders
- No additional tool adoption required

**Why Cron?**
- Built-in to macOS/Linux
- Reliable and battle-tested
- Requires no additional services

### B. Security Model

All credentials stored in `.env` file:
- `.env` is gitignored (never committed)
- Environment variables loaded at runtime
- Validation ensures no missing credentials
- Logs never contain sensitive information

### C. Deployment Instructions

See SETUP.md for complete setup guide.

## 15. Sign-Off

**Product Owner**: Claude Code
**Development Team**: Subagent-Driven Development
**Status**: Approved for Production Deployment
**Date**: March 5, 2026
