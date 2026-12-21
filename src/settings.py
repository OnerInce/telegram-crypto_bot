import logging
import os

# Configure logging
LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO').upper()
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
)
# Lambda's root logger already has a handler, so basicConfig alone does not set the level.
logging.getLogger().setLevel(getattr(logging, LOG_LEVEL, logging.INFO))

# List of the exchange APIs
API_URLS = ['https://web.paribu.com/initials/ticker/extended', 'https://api.btcturk.com/api/v2/ticker']
