
import os

from dotenv import load_dotenv

load_dotenv(override=True)

MAX_FILE_SIZE_MB = 8
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024

KILOBYTE_TO_BYTES = 1024

DISCORD_CHANNEL_IDS = list(map(int, os.getenv('DISCORD_CHANNEL_IDS', '').split(',')))
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN', '')
