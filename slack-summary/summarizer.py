"""Channel message summarizer using Claude API.

Provides intelligent summarization of Slack messages with key points
and conversation flow analysis.
"""

import logging
from anthropic import Anthropic
from config import CLAUDE_API_KEY

logger = logging.getLogger(__name__)

client = Anthropic(api_key=CLAUDE_API_KEY)


def summarize_channel(channel_name: str, messages: list) -> str:
    """Summarize channel messages using Claude API.
    
    Generates:
    1. Brief summary of discussion (2-3 sentences)
    2. Key messages and important points (3-5 items)
    3. Overall flow of conversation (timeline)
    
    Args:
        channel_name: Name of the Slack channel
        messages: List of message dictionaries from Slack API
        
    Returns:
        Formatted summary string with all three sections
        
    Raises:
        ValueError: If messages list is empty or invalid
        APIConnectionError: If Claude API call fails
    """
    if not messages:
        return """# Channel Summary

**Period:** No messages

**Summary:** No activity in this channel during the selected period.

**Key Points:** None

**Flow:** No conversation flow to report.
"""

    # Format messages for Claude
    formatted_messages = _format_messages_for_claude(messages)

    # Create summarization prompt
    prompt = f"""You are a Slack channel analyst. Analyze the following messages from the Slack channel '{channel_name}' and provide a comprehensive summary.

Messages:
{formatted_messages}

Please provide a structured summary with these sections (use markdown):

1. **Summary** (2-3 sentences): What was the main discussion about?
2. **Key Points** (3-5 bullet points): Most important messages or decisions
3. **Conversation Flow** (timeline): How did the discussion progress from start to finish?

Format your response in clear markdown with these exact section headers."""

    try:
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        summary = response.content[0].text
        logger.info(f"Successfully summarized channel '{channel_name}' with {len(messages)} messages")
        return summary

    except Exception as e:
        logger.error(f"Failed to summarize channel '{channel_name}': {str(e)}")
        raise


def _format_messages_for_claude(messages: list) -> str:
    """Format Slack messages for Claude API input.
    
    Args:
        messages: List of message dictionaries from Slack API
        
    Returns:
        Formatted message string with timestamp, user, and content
    """
    formatted = []

    for msg in messages:
        # Extract message components
        user = msg.get('user', 'Unknown')
        text = msg.get('text', '[no text]')
        
        # Format as human-readable timestamp if available
        ts = msg.get('ts', '')

        formatted.append(f"[{ts}] <@{user}>: {text}")

    return "\n".join(formatted)
