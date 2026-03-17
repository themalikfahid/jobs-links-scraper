"""
Configuration examples and base settings.
Copy and modify these examples for your specific job boards.
"""

# ============================================================================
# GREENHOUSE JOB BOARD CONFIGURATION
# ============================================================================

GREENHOUSE_CONFIG = {
    'board_url': 'https://company-name.greenhouse.io/jobs',
    'headless': True,
    'timeout': 10,
    'filters': {
        'location': 'San Francisco, CA',  # Optional: specific location
        'remote_only': False,  # Optional: filter for remote roles
    }
}

# Example usage:
# extractor = JobLinkExtractor(**GREENHOUSE_CONFIG)
# links = extractor.extract_from_greenhouse(**GREENHOUSE_CONFIG)


# ============================================================================
# LEVER JOB BOARD CONFIGURATION
# ============================================================================

LEVER_CONFIG = {
    'board_url': 'https://company-name.lever.co/jobs',
    'headless': True,
    'timeout': 10,
}

# Example usage:
# extractor = JobLinkExtractor(**LEVER_CONFIG)
# links = extractor.extract_from_lever(board_url=LEVER_CONFIG['board_url'])


# ============================================================================
# SCRAPY CONFIGURATION
# ============================================================================

SCRAPY_SETTINGS = {
    'BOT_NAME': 'job_scraper',
    'CONCURRENT_REQUESTS': 4,
    'DOWNLOAD_DELAY': 2,
    'COOKIES_ENABLED': False,
    'ROBOTSTXT_OBEY': True,
    'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'RETRY_TIMES': 3,
    'DOWNLOAD_TIMEOUT': 30,
    'LOG_LEVEL': 'INFO',
}

# For aggressive scraping (not recommended):
# AGGRESSIVE_SETTINGS = {
#     'CONCURRENT_REQUESTS': 16,
#     'DOWNLOAD_DELAY': 0,
# }

# For polite/respectful scraping:
# POLITE_SETTINGS = {
#     'CONCURRENT_REQUESTS': 1,
#     'DOWNLOAD_DELAY': 5,
# }


# ============================================================================
# SKILL DETECTION KEYWORDS
# ============================================================================

# Tech skills to detect in job descriptions
TECH_SKILLS = {
    # Programming Languages
    'python', 'javascript', 'java', 'c++', 'c#', 'php', 'ruby', 'go',
    'rust', 'typescript', 'kotlin', 'swift', 'r', 'scala', 'perl',
    
    # Web Technologies
    'html', 'css', 'xml', 'json', 'rest', 'graphql', 'websocket',
    
    # Frontend Frameworks
    'react', 'angular', 'vue', 'ember', 'svelte', 'jquery',
    
    # Backend Frameworks
    'django', 'flask', 'fastapi', 'spring', 'express', 'rails',
    'laravel', 'asp.net', 'spring boot',
    
    # Databases
    'sql', 'postgresql', 'mysql', 'mongodb', 'redis', 'cassandra',
    'elasticsearch', 'dynamodb', 'firestore', 'sqlite', 'oracle',
    
    # Cloud & DevOps
    'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins',
    'gitlab', 'github', 'ci/cd', 'terraform', 'ansible',
    
    # Data & Analytics
    'pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch',
    'spark', 'hadoop', 'data science', 'machine learning',
    'deep learning', 'nlp', 'computer vision', 'analytics',
    
    # Tools & Platforms
    'git', 'linux', 'unix', 'windows', 'mac', 'jira', 'confluence',
    'slack', 'agile', 'scrum', 'kanban',
}


# ============================================================================
# SELENIUM BROWSER OPTIONS
# ============================================================================

SELENIUM_CHROME_OPTIONS = {
    'headless': True,           # Run in background
    'no_sandbox': True,         # Disable sandbox
    'disable_dev_shm_usage': True,  # Handle low-memory systems
    'disable_blink_features': True, # Avoid detection as automation
    'start_maximized': True,    # Full screen mode
    'window_size': '1920,1080', # Specific window size
}

# Advanced options:
# 'enable_automation': False,
# 'excludeSwitches': ['enable-automation'],
# 'useAutomationExtension': False,


# ============================================================================
# ANALYSIS SETTINGS
# ============================================================================

ANALYSIS_SETTINGS = {
    'csv_file': 'data/final/jobs.csv',
    'output_dir': 'analysis/outputs',
    'top_skills_count': 20,
    'top_locations_count': 15,
    'top_companies_count': 20,
    'chart_dpi': 300,  # Resolution
    'chart_figsize': (12, 6),
}


# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        },
        'detailed': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'standard',
            'level': 'INFO',
        },
        'file': {
            'class': 'logging.FileHandler',
            'filename': 'job_scraper.log',
            'formatter': 'detailed',
            'level': 'DEBUG',
        },
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': 'INFO',
    }
}


# ============================================================================
# JOB BOARD SELECTORS (Custom XPath for new boards)
# ============================================================================

# XPath selectors for different job boards
# Can be extended for additional job boards

SELECTORS = {
    'greenhouse': {
        'job_listings': "//div[@class='opening']",
        'job_link': ".//a",
        'job_title': "//h1[@class='app-header__title']",
        'job_description': "//div[@class='description']",
        'location': "//div[@class='location']",
        'posted_date': "//div[@class='posted-date']",
    },
    'lever': {
        'job_listings': "//div[@class='posting']",
        'job_link': ".//a",
        'job_title': "//h1[@class='posting-headline__title']",
        'job_description': "//div[@class='page-centered posting-page__content']",
        'location': "//div[@class='posting-metadata']//span",
    },
    'generic': {
        'job_listings': "//div[@class='job-item'], //article[@class='job']",
        'job_link': ".//a",
        'job_title': "//h1, //h2[@class='title']",
        'job_description': "//div[@class='description'], //div[@class='content']",
        'location': "//div[@class='location'], //span[@class='location']",
    }
}


# ============================================================================
# ENTRY-LEVEL ROLE DETECTION KEYWORDS
# ============================================================================

ENTRY_LEVEL_KEYWORDS = {
    'entry level', 'entry-level', 'junior', 'intern', 'internship',
    'graduate', 'recent graduate', 'trainee', 'apprentice',
    '0-2 years', 'no experience required', 'early career',
}


# ============================================================================
# ENVIRONMENT VARIABLES (use with python-dotenv)
# ============================================================================

# .env file template:
# SELENIUM_HEADLESS=True
# SELENIUM_TIMEOUT=10
# SCRAPY_CONCURRENT_REQUESTS=4
# SCRAPY_DOWNLOAD_DELAY=2
# LOG_LEVEL=INFO
# CHROME_PATH=/path/to/chromedriver


# ============================================================================
# USAGE EXAMPLES
# ============================================================================

"""
Example 1: Using Greenhouse Configuration
--------------------------------------------

from selenium.job_link_extractor import JobLinkExtractor
import config

extractor = JobLinkExtractor(
    headless=config.GREENHOUSE_CONFIG['headless'],
    timeout=config.GREENHOUSE_CONFIG['timeout']
)

links = extractor.extract_from_greenhouse(
    board_url=config.GREENHOUSE_CONFIG['board_url'],
    location_filter=config.GREENHOUSE_CONFIG['filters']['location']
)

extractor.save_to_csv('data/raw/job_links.csv')


Example 2: Custom Skill Detection
-----------------------------------

from job_scraper.pipelines import SkillExtractionPipeline
import config

pipeline = SkillExtractionPipeline()
pipeline.TECH_SKILLS = config.TECH_SKILLS  # Use custom skills

# Or extend existing skills:
pipeline.TECH_SKILLS.update({
    'my-custom-skill',
    'another-tech',
})


Example 3: Scrapy with Custom Settings
----------------------------------------

# scrapy_project/job_scraper/settings.py

import config

CONCURRENT_REQUESTS = config.SCRAPY_SETTINGS['CONCURRENT_REQUESTS']
DOWNLOAD_DELAY = config.SCRAPY_SETTINGS['DOWNLOAD_DELAY']
LOG_LEVEL = config.SCRAPY_SETTINGS['LOG_LEVEL']


Example 4: Analysis with Custom Settings
-----------------------------------------

from analysis.job_market_analysis import JobMarketAnalyzer
import config

analyzer = JobMarketAnalyzer(csv_file=config.ANALYSIS_SETTINGS['csv_file'])
analyzer.output_dir = config.ANALYSIS_SETTINGS['output_dir']

top_skills = analyzer.analyze_skills(
    top_n=config.ANALYSIS_SETTINGS['top_skills_count']
)
"""
