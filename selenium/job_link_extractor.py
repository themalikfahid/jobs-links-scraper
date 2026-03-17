"""
Selenium-based job link extractor for public job boards.
Supports Greenhouse, Lever, and custom job listing pages.
Handles dynamic content, pagination, and scrolling.
"""

import logging
import time
import os
import csv
from datetime import datetime
from typing import List, Set
from urllib.parse import urljoin

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    StaleElementReferenceException,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('job_link_extractor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class JobLinkExtractor:
    """
    Extracts job listing links from public job boards.
    
    Supports:
    - Greenhouse job boards
    - Lever job boards
    - Generic job listing pages
    """
    
    def __init__(self, headless: bool = True, timeout: int = 10):
        """
        Initialize the job link extractor.
        
        Args:
            headless: Run browser in headless mode
            timeout: WebDriverWait timeout in seconds
        """
        self.headless = headless
        self.timeout = timeout
        self.driver = None
        self.wait = None
        self.visited_urls: Set[str] = set()
        self.job_links: Set[str] = set()
        
    def setup_driver(self) -> webdriver.Chrome:
        """Initialize Chrome WebDriver with appropriate options."""
        options = webdriver.ChromeOptions()
        
        if self.headless:
            options.add_argument('--headless')
            logger.info("Running in headless mode")
        
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        options.add_argument('--start-maximized')
        
        try:
            driver = webdriver.Chrome(options=options)
            logger.info("Chrome WebDriver initialized successfully")
            return driver
        except Exception as e:
            logger.error(f"Failed to initialize WebDriver: {e}")
            raise
    
    def extract_from_greenhouse(self, board_url: str, search_keywords: List[str] = None,
                               location_filter: str = None, remote_only: bool = False) -> List[str]:
        """
        Extract job links from a Greenhouse job board.
        
        Args:
            board_url: URL of the Greenhouse board (e.g., https://company.greenhouse.io/jobs)
            search_keywords: Keywords to search for (e.g., ["Software Engineer", "Data Analyst"])
            location_filter: Location to filter by
            remote_only: If True, filter for remote positions only
            
        Returns:
            List of job detail page URLs
        """
        logger.info(f"Starting Greenhouse extraction from {board_url}")
        self.driver = self.setup_driver()
        self.wait = WebDriverWait(self.driver, self.timeout)
        
        try:
            self.driver.get(board_url)
            logger.info(f"Loaded page: {board_url}")
            time.sleep(2)  # Allow page to fully load
            
            # Wait for job listings to load
            self.wait.until(EC.presence_of_all_elements_located(
                (By.CLASS_NAME, "opening")
            ))
            logger.info("Job listings loaded")
            
            # Apply filters if specified
            if location_filter:
                self._apply_greenhouse_location_filter(location_filter)
            if remote_only:
                self._apply_greenhouse_remote_filter()
            
            # Extract links from all visible jobs
            self._scroll_and_extract_greenhouse_links()
            
            logger.info(f"Extracted {len(self.job_links)} unique job links")
            return list(self.job_links)
            
        except Exception as e:
            logger.error(f"Error during Greenhouse extraction: {e}")
            raise
        finally:
            if self.driver:
                self.driver.quit()
                logger.info("WebDriver closed")
    
    def extract_from_lever(self, board_url: str, search_keywords: List[str] = None,
                          location_filter: str = None) -> List[str]:
        """
        Extract job links from a Lever job board.
        
        Args:
            board_url: URL of the Lever board
            search_keywords: Keywords to search for
            location_filter: Location to filter by
            
        Returns:
            List of job detail page URLs
        """
        logger.info(f"Starting Lever extraction from {board_url}")
        self.driver = self.setup_driver()
        self.wait = WebDriverWait(self.driver, self.timeout)
        
        try:
            self.driver.get(board_url)
            logger.info(f"Loaded page: {board_url}")
            time.sleep(2)
            
            # Wait for job listings
            self.wait.until(EC.presence_of_all_elements_located(
                (By.CLASS_NAME, "posting")
            ))
            
            # Extract links
            self._scroll_and_extract_lever_links()
            
            logger.info(f"Extracted {len(self.job_links)} unique job links")
            return list(self.job_links)
            
        except Exception as e:
            logger.error(f"Error during Lever extraction: {e}")
            raise
        finally:
            if self.driver:
                self.driver.quit()
    
    def _apply_greenhouse_location_filter(self, location: str):
        """Apply location filter on Greenhouse board."""
        try:
            # Find the location filter dropdown
            location_filter = self.wait.until(
                EC.element_to_be_clickable((By.NAME, "location"))
            )
            location_filter.click()
            time.sleep(1)
            
            # Select the specified location
            location_option = self.driver.find_element(
                By.XPATH,
                f"//option[contains(text(), '{location}')]"
            )
            location_option.click()
            time.sleep(2)
            logger.info(f"Applied location filter: {location}")
        except TimeoutException:
            logger.warning(f"Location filter not found or timed out")
        except Exception as e:
            logger.warning(f"Error applying location filter: {e}")
    
    def _apply_greenhouse_remote_filter(self):
        """Apply remote work filter on Greenhouse board."""
        try:
            remote_checkbox = self.wait.until(
                EC.element_to_be_clickable((By.ID, "filter_commitment_remote"))
            )
            remote_checkbox.click()
            time.sleep(2)
            logger.info("Applied remote work filter")
        except Exception as e:
            logger.warning(f"Error applying remote filter: {e}")
    
    def _scroll_and_extract_greenhouse_links(self):
        """Scroll through page and extract all Greenhouse job links."""
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        
        while True:
            # Extract links from current view
            try:
                job_elements = self.driver.find_elements(By.CLASS_NAME, "opening")
                for element in job_elements:
                    try:
                        link = element.find_element(By.TAG_NAME, "a").get_attribute("href")
                        if link and link not in self.job_links:
                            self.job_links.add(link)
                            logger.debug(f"Found job link: {link}")
                    except StaleElementReferenceException:
                        continue
            except Exception as e:
                logger.debug(f"Error extracting links: {e}")
            
            # Scroll down
            self.driver.execute_script("window.scrollBy(0, 500)")
            time.sleep(1)
            
            # Check if we've reached the end
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height
    
    def _scroll_and_extract_lever_links(self):
        """Scroll through page and extract all Lever job links."""
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        
        while True:
            # Extract links
            try:
                job_elements = self.driver.find_elements(By.CLASS_NAME, "posting")
                for element in job_elements:
                    try:
                        link = element.find_element(By.TAG_NAME, "a").get_attribute("href")
                        if link and link not in self.job_links:
                            self.job_links.add(link)
                            logger.debug(f"Found job link: {link}")
                    except StaleElementReferenceException:
                        continue
            except Exception as e:
                logger.debug(f"Error extracting links: {e}")
            
            # Scroll down
            self.driver.execute_script("window.scrollBy(0, 500)")
            time.sleep(1)
            
            # Check for "Load More" button
            try:
                load_more = self.driver.find_element(By.CLASS_NAME, "load-more")
                if load_more.is_displayed():
                    load_more.click()
                    time.sleep(2)
            except NoSuchElementException:
                pass
            
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height
    
    def save_to_csv(self, output_path: str):
        """
        Save extracted job links to CSV file.
        
        Args:
            output_path: Path to save the CSV file
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        try:
            with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['job_url', 'extracted_date', 'source'])
                
                for url in sorted(self.job_links):
                    writer.writerow([
                        url,
                        datetime.now().isoformat(),
                        self._identify_source(url)
                    ])
            
            logger.info(f"Saved {len(self.job_links)} job links to {output_path}")
            return output_path
        except Exception as e:
            logger.error(f"Error saving to CSV: {e}")
            raise
    
    def _identify_source(self, url: str) -> str:
        """Identify the job board source from the URL."""
        if 'greenhouse.io' in url:
            return 'Greenhouse'
        elif 'lever.co' in url:
            return 'Lever'
        else:
            return 'Unknown'


def main():
    """Example usage of the JobLinkExtractor."""
    # Example: Extract from a public Greenhouse board
    # Replace with an actual job board URL
    
    extractor = JobLinkExtractor(headless=True, timeout=10)
    
    # Example configuration
    job_board_url = "https://example.greenhouse.io/jobs"  # Replace with actual URL
    
    try:
        # Extract job links
        job_links = extractor.extract_from_greenhouse(
            board_url=job_board_url,
            location_filter=None,  # Optional: "United States", "Remote", etc.
            remote_only=False
        )
        
        # Save to CSV
        output_path = "../data/raw/job_links.csv"
        extractor.save_to_csv(output_path)
        
        logger.info(f"Successfully extracted {len(job_links)} jobs")
        
    except Exception as e:
        logger.error(f"Extraction failed: {e}")


if __name__ == "__main__":
    main()
