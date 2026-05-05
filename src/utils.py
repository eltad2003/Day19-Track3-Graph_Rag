import os
import time
from typing import Optional

from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


def now_ts():
    return time.time()


def has_openai_key() -> bool:
    return OPENAI_API_KEY is not None and OPENAI_API_KEY.strip() != ""
