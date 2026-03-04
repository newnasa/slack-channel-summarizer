# slack-summary/slack_summarizer.py
import logging
from datetime import datetime
from config import LOG_DIR

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'{LOG_DIR}/slack_summarizer.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main():
    logger.info("Starting Slack channel summary automation...")
    # Tasks will be implemented in subsequent steps
    pass

if __name__ == "__main__":
    main()
