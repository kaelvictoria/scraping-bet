"""
Configuration file for Kerala Voters Scraper
"""

# Scraper Settings
HEADLESS_MODE = False  # Set to True for headless browser
DELAY_BETWEEN_REQUESTS = 2.0  # Delay in seconds between requests
TIMEOUT = 20  # Timeout for element waits in seconds

# Browser Settings
BROWSER_WINDOW_SIZE = "1920,1080"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# Target URL
TARGET_URL = "https://sec.kerala.gov.in/public/voters/list"

# Dropdown IDs (update these based on actual page inspection)
DROPDOWN_IDS = {
    "district": "district",
    "local_body": "local_body", 
    "ward": "ward",
    "polling_station": "polling_station"
}

# Table selectors
TABLE_SELECTORS = [
    "table.table",
    ".table-responsive table",
    "table",
    "#voters-table"
]

# Pagination selectors
PAGINATION_SELECTORS = [
    "a[aria-label='Next']",
    ".pagination .next a",
    "button:contains('Next')",
    ".pagination-next"
]

# Search button selectors
SEARCH_BUTTON_SELECTORS = [
    "button[type='submit']",
    "input[type='submit']",
    ".btn-primary",
    "#search-btn",
    ".search-button"
]

# Data extraction settings
MIN_COLUMNS = 7  # Minimum number of columns expected in table
SKIP_EMPTY_ROWS = True

# File settings
OUTPUT_FILENAME = "kerala_voters_data.csv"
JSON_BACKUP = True
ENCODING = "utf-8"

# Logging settings
LOG_LEVEL = "INFO"
LOG_FILE = "scraper.log"

# Retry settings
MAX_RETRIES = 3
RETRY_DELAY = 2.0

# Progress tracking
SAVE_PROGRESS_AFTER_DISTRICT = True
PROGRESS_FILENAME_PATTERN = "progress_{district}.csv"

# Test settings (for development)
TEST_MODE = False
TEST_DISTRICT = "Thiruvananthapuram"
TEST_LOCAL_BODY = None
TEST_WARD = None
TEST_POLLING_STATION = None 