"""
Spider to scrape job details from job listing URLs.
Reads URLs from job_links.csv and extracts structured job information.
"""

import logging
import csv
import os
from datetime import datetime
from typing import Iterator

import scrapy
from scrapy import signals
from scrapy.http import HtmlResponse

from job_scraper.items import JobItem

logger = logging.getLogger(__name__)


class JobDetailsSpider(scrapy.Spider):
    """
    Spider to scrape detailed job information from job listing URLs.
    
    Usage:
        scrapy crawl job_details [-a csv_file=path/to/jobs.csv]
    """
    
    name = 'job_details'
    allowed_domains = []  # Dynamic, based on CSV URLs
    start_urls = []
    
    custom_settings = {
        'CONCURRENT_REQUESTS': 4,
        'DOWNLOAD_DELAY': 2,
    }
    
    def __init__(self, csv_file: str = '../data/raw/job_links.csv', *args, **kwargs):
        """Initialize spider with CSV file path."""
        super().__init__(*args, **kwargs)
        self.csv_file = csv_file
        self.job_urls = []
        self.processed_count = 0
        
    @classmethod
    def from_crawler(cls, crawler, *args, **kwargs):
        """Create spider instance from crawler."""
        spider = super().from_crawler(crawler, *args, **kwargs)
        crawler.signals.connect(spider.spider_closed, signal=signals.spider_closed)
        return spider
    
    def start_requests(self) -> Iterator:
        """Load URLs from CSV file and generate requests."""
        if not os.path.exists(self.csv_file):
            logger.error(f"CSV file not found: {self.csv_file}")
            return
        
        try:
            with open(self.csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    url = row.get('job_url', '').strip()
                    if url:
                        self.job_urls.append(url)
                        # Add domain to allowed_domains
                        domain = self._extract_domain(url)
                        if domain not in self.allowed_domains:
                            self.allowed_domains.append(domain)
            
            logger.info(f"Loaded {len(self.job_urls)} job URLs from {self.csv_file}")
            
            # Generate requests for all URLs
            for url in self.job_urls:
                yield scrapy.Request(
                    url,
                    callback=self.parse,
                    errback=self.handle_error,
                    meta={'job_url': url}
                )
        
        except Exception as e:
            logger.error(f"Error reading CSV file: {e}")
    
    def parse(self, response: HtmlResponse) -> Iterator[JobItem]:
        """Parse job details page."""
        try:
            item = JobItem()
            
            # Extract basic information
            item['job_url'] = response.meta['job_url']
            item['source'] = self._identify_source(response.url)
            item['extracted_date'] = datetime.now().isoformat()
            
            # Try to extract data based on common patterns
            if 'greenhouse' in response.url:
                yield self._parse_greenhouse(response, item)
            elif 'lever' in response.url:
                yield self._parse_lever(response, item)
            else:
                yield self._parse_generic(response, item)
        
        except Exception as e:
            logger.error(f"Error parsing {response.url}: {e}")
    
    def _parse_greenhouse(self, response: HtmlResponse, item: JobItem) -> JobItem:
        """Parse Greenhouse job posting."""
        # Extract job title
        item['job_title'] = response.xpath(
            "//h1[@class='app-header__title']/text()"
        ).get('').strip() or response.xpath(
            "//h2[@class='level-heading-two']/text()"
        ).get('').strip()
        
        # Extract job description
        description_parts = response.xpath(
            "//div[@class='description']//text() | //div[@class='job-description']//text()"
        ).getall()
        item['job_description'] = ' '.join(description_parts).strip()
        
        # Extract company name from metadata
        item['company'] = response.xpath(
            "//meta[@property='og:title']/@content"
        ).get('').strip()
        
        # Extract location
        item['location'] = response.xpath(
            "//div[@class='location']//text()"
        ).get('').strip()
        
        # Extract department
        item['department'] = response.xpath(
            "//div[@class='department']//text()"
        ).get('').strip()
        
        # Extract employment type
        item['employment_type'] = response.xpath(
            "//div[@class='employment-type']//text()"
        ).get('').strip()
        
        # Extract posted date
        item['posted_date'] = response.xpath(
            "//div[@class='posted-date']//text()"
        ).get('').strip()
        
        # Set defaults for missing fields
        item.setdefault('company', 'Unknown')
        item.setdefault('required_skills', [])
        item.setdefault('nice_to_have_skills', [])
        
        return item
    
    def _parse_lever(self, response: HtmlResponse, item: JobItem) -> JobItem:
        """Parse Lever job posting."""
        # Extract job title
        item['job_title'] = response.xpath(
            "//h1[@class='posting-headline__title']/text()"
        ).get('').strip()
        
        # Extract job description
        description = response.xpath(
            "//div[@class='page-centered posting-page__content']//text()"
        ).getall()
        item['job_description'] = ' '.join(description).strip()
        
        # Extract company and location from metadata
        item['company'] = response.xpath(
            "//meta[@property='og:title']/@content"
        ).get('').strip()
        
        item['location'] = response.xpath(
            "//div[@class='posting-metadata']//span//text()"
        ).get('').strip()
        
        # Set defaults
        item.setdefault('department', '')
        item.setdefault('employment_type', 'Full-time')
        item.setdefault('posted_date', '')
        item.setdefault('required_skills', [])
        
        return item
    
    def _parse_generic(self, response: HtmlResponse, item: JobItem) -> JobItem:
        """Parse generic job posting (fallback)."""
        # Try common selectors
        item['job_title'] = response.xpath(
            "//h1/text() | //h1[@class='title']/text() | //title/text()"
        ).get('').strip()
        
        item['job_description'] = response.xpath(
            "//div[@class='description']/text() | //article/text() | //main//text()"
        ).get('').strip()
        
        # Set defaults for missing fields
        item.setdefault('company', 'Unknown')
        item.setdefault('location', 'Unknown')
        item.setdefault('department', '')
        item.setdefault('employment_type', '')
        item.setdefault('posted_date', '')
        item.setdefault('required_skills', [])
        item.setdefault('nice_to_have_skills', [])
        
        return item
    
    def handle_error(self, failure):
        """Handle request errors."""
        logger.error(f"Request failed: {failure.request.url}")
        logger.error(f"Error: {failure.value}")
    
    def spider_closed(self, spider):
        """Called when spider is closed."""
        logger.info(f"Spider closed. Processed {self.processed_count} items.")
    
    @staticmethod
    def _extract_domain(url: str) -> str:
        """Extract domain from URL."""
        from urllib.parse import urlparse
        parsed = urlparse(url)
        return parsed.netloc
    
    @staticmethod
    def _identify_source(url: str) -> str:
        """Identify job board source from URL."""
        if 'greenhouse' in url:
            return 'Greenhouse'
        elif 'lever' in url:
            return 'Lever'
        else:
            return 'Unknown'
