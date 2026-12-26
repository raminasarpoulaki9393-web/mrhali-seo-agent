import os

BASE_URL = os.getenv("BASE_URL", "https://www.mrhali.com").rstrip("/")
MAX_PAGES = int(os.getenv("MAX_PAGES", "500"))
REQUEST_DELAY = float(os.getenv("REQUEST_DELAY", "1.0"))
TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "20"))
USER_AGENT = os.getenv(
    "USER_AGENT",
    "MrHaliSEOAuditBot/1.0 (+read-only SEO audit; contact: site owner)"
)
