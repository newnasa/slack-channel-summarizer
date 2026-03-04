"""Slack API client for fetching channels and messages.

Handles pagination and error handling for Slack API calls.
"""

import logging
from datetime import datetime, timedelta
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from config import SLACK_TOKEN

logger = logging.getLogger(__name__)


class SlackClient:
    """Client for interacting with Slack API."""

    def __init__(self):
        """Initialize Slack client with configured token."""
        self.client = WebClient(token=SLACK_TOKEN)

    def get_all_channels(self):
        """Fetch all non-archived channels from workspace.

        Returns:
            List of channel dictionaries with id, name, and other metadata

        Raises:
            SlackApiError: If API call fails
        """
        channels = []
        cursor = None

        try:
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

            logger.info(f"Successfully fetched {len(channels)} channels")
            return channels

        except SlackApiError as e:
            logger.error(f"Failed to fetch channels: {e.response['error']}")
            raise

    def get_channel_messages(self, channel_id, hours=24):
        """Fetch messages from a channel within specified time period.

        Args:
            channel_id: Slack channel ID to fetch messages from
            hours: Number of hours to look back (default 24)

        Returns:
            List of message dictionaries with timestamp, user, text, etc.

        Raises:
            SlackApiError: If API call fails
        """
        oldest_time = datetime.now() - timedelta(hours=hours)
        oldest_timestamp = str(int(oldest_time.timestamp()))

        messages = []
        cursor = None

        try:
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

            logger.info(f"Successfully fetched {len(messages)} messages from channel {channel_id}")
            return messages

        except SlackApiError as e:
            logger.error(f"Failed to fetch messages from channel {channel_id}: {e.response['error']}")
            raise
