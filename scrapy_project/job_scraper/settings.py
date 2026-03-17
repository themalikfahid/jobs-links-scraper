"""
Scrapy settings for job_scraper project.
"""

BOT_NAME = 'job_scraper'

SPIDER_MODULES = ['job_scraper.spiders']
NEWSPIDER_MODULE = 'job_scraper.spiders'

# Crawl responsibly by identifying yourself
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'

# Obey robots.txt rules
ROBOTSTXT_OBEY = True

# Configure maximum concurrent requests performed by Scrapy
CONCURRENT_REQUESTS = 4

# Configure a delay for requests for the same website
DOWNLOAD_DELAY = 2

# Disable cookies to avoid being blocked
COOKIES_ENABLED = False

# Disable Telnet console
TELNETCONSOLE_ENABLED = False

# Override the default request headers
DEFAULT_REQUEST_HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
}

# Configure item pipelines
ITEM_PIPELINES = {
    'job_scraper.pipelines.JobValidationPipeline': 100,
    'job_scraper.pipelines.JobCleaningPipeline': 200,
    'job_scraper.pipelines.SkillExtractionPipeline': 300,
    'job_scraper.pipelines.DeduplicationPipeline': 400,
    'job_scraper.pipelines.DataExportPipeline': 500,
}

# Enable and configure HTTP caching
HTTPCACHE_ENABLED = True
HTTPCACHE_EXPIRATION_SECS = 0
HTTPCACHE_DIR = 'httpcache'
HTTPCACHE_IGNORE_HTTP_CODES = [500, 502, 503, 504]

# Configure logging
LOG_LEVEL = 'INFO'
LOG_FILE = 'job_scraper.log'

# Output files
JOBS_CSV_FILE = '../data/final/jobs.csv'
JOBS_JSON_FILE = '../data/final/jobs.json'

# Middleware
DOWNLOADER_MIDDLEWARES = {
    'scrapy.downloadermiddlewares.useragent.UserAgentMiddleware': None,
    'job_scraper.middlewares.RandomUserAgentMiddleware': 543,
}

# Avoid getting blocked for making too many requests
DOWNLOAD_TIMEOUT = 30
RETRY_TIMES = 3
RETRY_HTTP_CODES = [500, 502, 503, 504, 408]
