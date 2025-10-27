"""
Configuration file for LivingSpaces scraper
"""

# Base URLs
BASE_URL = 'https://www.livingspaces.com'
API_BASE_URL = 'https://www.livingspaces.com/api'

# Category configurations
CATEGORIES = {
    'living_room_sofas': {
        'url': 'https://www.livingspaces.com/furniture/living-room/seating/sofas',
        'category': 'Living Room',
        'subcategory': 'Seating',
        'product_type': 'Sofas'
    },
    'outdoor_sofas': {
        'url': 'https://www.livingspaces.com/furniture/outdoor/outdoor-lounge-furniture/outdoor-sofas-loveseats',
        'category': 'Outdoor',
        'subcategory': 'Outdoor Lounge Furniture',
        'product_type': 'Outdoor Sofas & Loveseats'
    }
}

# Scraping settings
SCRAPING_SETTINGS = {
    'DOWNLOAD_DELAY': 2,
    'RANDOMIZE_DOWNLOAD_DELAY': 0.5,
    'CONCURRENT_REQUESTS': 4,
    'CONCURRENT_REQUESTS_PER_DOMAIN': 2,
    'RETRY_TIMES': 3,
    'RETRY_HTTP_CODES': [500, 502, 503, 504, 522, 524, 408, 429],
    'TIMEOUT': 30,
}

# User agents for rotation
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0',
]

# Request headers
DEFAULT_HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'none',
    'Cache-Control': 'max-age=0',
}

# Playwright settings
PLAYWRIGHT_SETTINGS = {
    'browser_type': 'chromium',
    'headless': True,
    'args': [
        '--no-sandbox',
        '--disable-blink-features=AutomationControlled',
        '--disable-dev-shm-usage',
        '--disable-gpu',
        '--no-first-run',
        '--no-default-browser-check',
        '--disable-extensions',
        '--disable-plugins',
        '--disable-images',
        '--disable-javascript',
    ],
    'viewport': {'width': 1920, 'height': 1080},
    'user_agent': None,  # Will be set dynamically
}

# CSS selectors for data extraction
SELECTORS = {
    'product_links': [
        'a[href*="/product/"]',
        'a[data-testid="product-tile"]',
        '.product-tile a',
        '[data-testid="product-link"]'
    ],
    'product_name': [
        'h1',
        '[data-testid="product-title"]',
        '.product-title',
        '.product-name',
        'h1.product-name',
        '.product-details h1'
    ],
    'product_sku': [
        '[data-testid="product-sku"]',
        '.product-sku',
        '.sku',
        '[data-testid="sku"]',
        '.product-code',
        '.item-number'
    ],
    'product_price': [
        '[data-testid="price-current"]',
        '.price-current',
        '.current-price',
        '.price',
        '.product-price',
        '[data-testid="product-price"]'
    ],
    'product_description': [
        '[data-testid="product-description"]',
        '.product-description',
        '.description',
        '.product-details .description',
        '.product-info .description'
    ],
    'product_images': [
        '[data-testid="product-image"] img',
        '.product-image img',
        '.product-gallery img',
        '.product-photos img',
        '.gallery img'
    ],
    'pagination': [
        'a[aria-label="Next page"]',
        '.pagination .next',
        '.pager .next',
        '[data-testid="next-page"]'
    ]
}

# Data validation rules
VALIDATION_RULES = {
    'required_fields': ['sku', 'name', 'price'],
    'price_fields': ['price', 'original_price', 'sale_price'],
    'text_fields': ['name', 'description', 'brand', 'category'],
    'url_fields': ['product_url', 'main_image'],
    'numeric_fields': ['price', 'original_price', 'sale_price', 'rating', 'review_count'],
}

# Output settings
OUTPUT_SETTINGS = {
    'csv_filename': 'livingspaces_products.csv',
    'json_filename': 'livingspaces_products.json',
    'output_dir': 'output',
    'encoding': 'utf-8',
    'include_headers': True,
}

# Logging settings
LOGGING_SETTINGS = {
    'level': 'INFO',
    'format': '%(asctime)s [%(name)s] %(levelname)s: %(message)s',
    'file': 'scrapy.log',
    'max_bytes': 10 * 1024 * 1024,  # 10MB
    'backup_count': 5,
}

# Anti-bot settings
ANTI_BOT_SETTINGS = {
    'random_delay_range': (1, 3),
    'max_retries': 3,
    'retry_delay': 5,
    'respect_robots_txt': False,
    'cookies_enabled': True,
    'download_timeout': 30,
}

# Proxy settings removed - focusing on basic scraping first
