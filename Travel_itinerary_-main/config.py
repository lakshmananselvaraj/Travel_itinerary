import os
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is not set in environment variables")

# Rate limiting configuration
MAX_RETRIES = 3
BASE_RETRY_DELAY = 1  # seconds
MAX_RETRY_DELAY = 30  # seconds

# Model configuration - use less resource-intensive model by default
DEFAULT_MODEL = "models/gemini-1.5-flash"  # More quota-friendly than gemini-1.5-pro
