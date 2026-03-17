"""
Scrapy middlewares for job scraper.
"""

import logging
import random

logger = logging.getLogger(__name__)

USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15',
]


class RandomUserAgentMiddleware:
    """Middleware to rotate user agents."""
    
    def process_request(self, request, spider):
        """Set a random user agent for each request."""
        request.headers.setdefault('User-Agent', random.choice(USER_AGENTS))
