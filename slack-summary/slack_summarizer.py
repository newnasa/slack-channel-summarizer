"""Slack Channel Summarizer - Main entry point.

Coordinates collection of Slack messages, summarization via Claude,
and distribution via Notion and email.
"""

import logging
import sys
from config import LOG_DIR
from slack_client import SlackClient
from summarizer import summarize_channel
from notion_client import NotionClient
from email_client import EmailClient


def _setup_logging():
    """Configure logging with file and console handlers."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(f'{LOG_DIR}/slack_summarizer.log'),
            logging.StreamHandler()
        ]
    )


def main(period_hours=24):
    """Main entry point for Slack channel summarization.

    Collects messages from all channels, generates summaries via Claude,
    saves them to Notion, and sends via email.

    Args:
        period_hours: Number of hours of messages to summarize (default 24)

    Returns:
        Dictionary with channel names as keys and summary data as values
    """
    _setup_logging()
    logger = logging.getLogger(__name__)
    logger.info(f"Starting Slack channel summary automation for {period_hours}h period...")

    try:
        slack = SlackClient()
        notion = NotionClient()
        email = EmailClient()

        try:
            channels = slack.get_all_channels()
        except Exception as e:
            logger.error("Failed to fetch channels. Check SLACK_TOKEN and workspace permissions.")
            raise

        channel_summaries = {}
        notion_pages = {}
        failed_channels = []

        for channel in channels:
            channel_id = channel['id']
            channel_name = channel['name']

            try:
                # Fetch messages for this channel
                messages = slack.get_channel_messages(channel_id, hours=period_hours)

                # Generate summary using Claude
                summary = summarize_channel(channel_name, messages)

                # Save summary to Notion
                page_id = notion.create_summary_page(
                    channel_name=channel_name,
                    period_hours=period_hours,
                    summary=summary,
                    message_count=len(messages)
                )

                channel_summaries[channel_name] = {
                    'id': channel_id,
                    'message_count': len(messages),
                    'summary': summary
                }

                notion_pages[channel_name] = page_id

            except Exception as e:
                logger.warning(f"Failed to process channel '{channel_name}': {str(e)}")
                failed_channels.append(channel_name)
                continue

        logger.info(f"Successfully processed {len(channel_summaries)} channels and created {len(notion_pages)} Notion pages")

        # Send email summary
        try:
            email.send_summary_email(channel_summaries, period_hours)
        except Exception as e:
            logger.error(f"Failed to send email summary: {str(e)}")
            # Don't re-raise - email failure shouldn't stop the whole process

        if failed_channels:
            logger.warning(f"Failed to process {len(failed_channels)} channels: {', '.join(failed_channels)}")

        return channel_summaries

    except Exception as e:
        logger.error(f"Fatal error in main: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    period = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    main(period_hours=period)
