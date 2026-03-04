"""Notion client for storing channel summaries.

Saves summaries to a Notion database with structured properties.
"""

import logging
from datetime import datetime
from notion_client import Client
from config import NOTION_TOKEN, NOTION_DATABASE_ID

logger = logging.getLogger(__name__)


class NotionClient:
    """Client for interacting with Notion API."""

    def __init__(self):
        """Initialize Notion client with configured token and database."""
        self.client = Client(auth=NOTION_TOKEN)
        self.database_id = NOTION_DATABASE_ID

    def create_summary_page(self, channel_name: str, period_hours: int, summary: str, message_count: int) -> str:
        """Create a new page in Notion database with channel summary.

        Args:
            channel_name: Name of the Slack channel
            period_hours: Number of hours summarized
            summary: Full summary text from Claude
            message_count: Number of messages analyzed

        Returns:
            Page ID of created Notion page

        Raises:
            APIResponseError: If Notion API call fails
        """
        try:
            # Create page with properties and content
            response = self.client.pages.create(
                parent={"database_id": self.database_id},
                properties={
                    "Name": {
                        "title": [
                            {
                                "text": {
                                    "content": f"{channel_name} - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
                                }
                            }
                        ]
                    },
                    "Channel": {
                        "rich_text": [
                            {
                                "text": {
                                    "content": channel_name
                                }
                            }
                        ]
                    },
                    "Period": {
                        "select": {
                            "name": f"{period_hours}h"
                        }
                    },
                    "Message Count": {
                        "number": message_count
                    },
                    "Created": {
                        "date": {
                            "start": datetime.now().isoformat()
                        }
                    }
                },
                children=[
                    {
                        "object": "block",
                        "type": "heading_2",
                        "heading_2": {
                            "rich_text": [
                                {
                                    "type": "text",
                                    "text": {
                                        "content": f"Summary for #{channel_name}"
                                    }
                                }
                            ]
                        }
                    },
                    {
                        "object": "block",
                        "type": "paragraph",
                        "paragraph": {
                            "rich_text": [
                                {
                                    "type": "text",
                                    "text": {
                                        "content": summary
                                    }
                                }
                            ]
                        }
                    }
                ]
            )

            page_id = response['id']
            logger.info(f"Created Notion page for channel '{channel_name}' (ID: {page_id})")
            return page_id

        except Exception as e:
            logger.error(f"Failed to create Notion page for channel '{channel_name}': {str(e)}")
            raise
