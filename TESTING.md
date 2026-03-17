"""
Testing Guide for Job Scraper Project
Run various test suites to verify the system is working correctly.
"""

# ============================================================================
# UNIT TESTS - Test Individual Components
# ============================================================================

# File: tests/test_items.py
"""
import pytest
from job_scraper.items import JobItem


def test_job_item_creation():
    '''Test JobItem can be created and populated.'''
    item = JobItem()
    item['job_title'] = 'Senior Engineer'
    item['company'] = 'TechCorp'
    
    assert item['job_title'] == 'Senior Engineer'
    assert item['company'] == 'TechCorp'


def test_job_item_required_fields():
    '''Test JobItem with missing required fields.'''
    item = JobItem()
    # Missing fields should still allow creation
    # Validation happens in pipeline
    assert len(item) == 0
"""


# File: tests/test_pipelines.py
"""
import pytest
from job_scraper.pipelines import (
    JobValidationPipeline,
    JobCleaningPipeline,
    DeduplicationPipeline,
)
from job_scraper.items import JobItem


class TestValidationPipeline:
    def test_valid_item_passes(self):
        '''Valid item should pass validation.'''
        pipeline = JobValidationPipeline()
        item = JobItem({
            'job_title': 'Engineer',
            'company': 'TechCorp',
            'job_url': 'https://example.com/jobs/1',
            'job_description': 'Description',
        })
        result = pipeline.process_item(item, None)
        assert result is not None
    
    def test_invalid_item_dropped(self):
        '''Item missing required fields should be dropped.'''
        from job_scraper.pipelines import DropItem
        
        pipeline = JobValidationPipeline()
        item = JobItem({
            'job_title': 'Engineer',
            # Missing required fields
        })
        with pytest.raises(DropItem):
            pipeline.process_item(item, None)


class TestCleaningPipeline:
    def test_text_cleaning(self):
        '''Text should be cleaned and normalized.'''
        pipeline = JobCleaningPipeline()
        item = JobItem({
            'job_title': '  Senior  Engineer  ',
            'company': 'TechCorp',
            'job_url': 'https://example.com/jobs/1',
            'job_description': 'Description',
        })
        result = pipeline.process_item(item, None)
        assert result['job_title'] == 'Senior Engineer'
    
    def test_employment_type_normalization(self):
        '''Employment type should be normalized.'''
        pipeline = JobCleaningPipeline()
        item = JobItem({
            'job_title': 'Engineer',
            'company': 'TechCorp',
            'job_url': 'https://example.com/jobs/1',
            'job_description': 'Description',
            'employment_type': 'full time',
        })
        result = pipeline.process_item(item, None)
        assert result['employment_type'] == 'Full-time'


class TestDeduplicationPipeline:
    def test_deduplication(self):
        '''Duplicate URLs should be detected.'''
        from job_scraper.pipelines import DropItem
        
        pipeline = DeduplicationPipeline()
        item1 = JobItem({'job_url': 'https://example.com/jobs/1'})
        item2 = JobItem({'job_url': 'https://example.com/jobs/1'})
        
        # First item should pass
        result1 = pipeline.process_item(item1, None)
        assert result1 is not None
        
        # Duplicate should be dropped
        with pytest.raises(DropItem):
            pipeline.process_item(item2, None)
"""


# ============================================================================
# INTEGRATION TESTS - Test Complete Workflows
# ============================================================================

# File: tests/test_selenium_integration.py
"""
import pytest
from selenium.job_link_extractor import JobLinkExtractor


@pytest.fixture
def extractor():
    return JobLinkExtractor(headless=True, timeout=10)


def test_extract_from_github_jobs(extractor):
    '''Test extraction from a real public job board (GitHub Jobs).'''
    # Note: This requires an actual connection to a live website
    
    # Skip in CI environment if needed
    if os.environ.get('CI') == 'true':
        pytest.skip('Skipping live website test in CI')
    
    links = extractor.extract_from_greenhouse(
        board_url='https://example.greenhouse.io/jobs'
    )
    
    # Should extract some links
    assert len(links) > 0
    
    # Links should be valid URLs
    for link in links:
        assert link.startswith('http')


def test_csv_export(tmp_path, extractor):
    '''Test CSV export functionality.'''
    extractor.job_links = {
        'https://example.com/job/1',
        'https://example.com/job/2',
    }
    
    csv_file = tmp_path / 'test_jobs.csv'
    extractor.save_to_csv(str(csv_file))
    
    # File should exist
    assert csv_file.exists()
    
    # File should contain CSV data
    with open(csv_file) as f:
        content = f.read()
        assert 'job_url' in content
        assert 'https://example.com/job/1' in content
"""


# ============================================================================
# SCRAPY TESTS - Test Spider Components
# ============================================================================

# File: tests/test_spider.py
"""
import pytest
from scrapy.http import HtmlResponse, Request
from job_scraper.spiders.job_details import JobDetailsSpider


@pytest.fixture
def spider():
    return JobDetailsSpider()


def get_fixture(filename):
    '''Load HTML fixture from file.'''
    with open(f'tests/fixtures/{filename}', 'r') as f:
        return f.read()


def test_spider_parse_greenhouse(spider):
    '''Test spider parsing of Greenhouse HTML.'''
    html = get_fixture('greenhouse_job.html')
    request = Request('https://example.greenhouse.io/jobs/123')
    response = HtmlResponse(
        url=request.url,
        request=request,
        body=html.encode('utf-8')
    )
    
    items = list(spider.parse(response))
    
    assert len(items) > 0
    assert 'job_title' in items[0]
    assert 'job_url' in items[0]


def test_spider_error_handling(spider):
    '''Test spider handles errors gracefully.'''
    # Test with invalid HTML
    request = Request('https://invalid.url')
    response = HtmlResponse(
        url=request.url,
        request=request,
        body=b'<html></html>'
    )
    
    # Should not raise exception
    items = list(spider.parse(response))
    # Empty results are OK for invalid page
    assert isinstance(items, list)
"""


# ============================================================================
# END-TO-END TESTS - Test Full Pipeline
# ============================================================================

# File: tests/test_e2e.py
"""
import pytest
import os
import csv
from pathlib import Path


def test_full_pipeline(tmp_path):
    '''Test the complete pipeline from extraction to analysis.'''
    
    # Use temporary directory for testing
    os.chdir(tmp_path)
    
    # Stage 1: Create test job_links.csv
    job_links_file = 'data/raw/job_links.csv'
    os.makedirs(os.path.dirname(job_links_file), exist_ok=True)
    
    with open(job_links_file, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['job_url', 'extracted_date', 'source'])
        writer.writerow(['https://example.com/job/1', '2024-03-18', 'Test'])
    
    assert os.path.exists(job_links_file)
    
    # Stage 2: Run spider (would be done via scrapy crawl)
    # This is mock data for testing
    
    jobs_file = 'data/final/jobs.csv'
    os.makedirs(os.path.dirname(jobs_file), exist_ok=True)
    
    with open(jobs_file, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            'job_title', 'company', 'location', 'employment_type',
            'required_skills', 'job_url', 'extracted_date'
        ])
        writer.writerow([
            'Engineer', 'TechCorp', 'SF', 'Full-time',
            'Python; Django', 'https://example.com/job/1', '2024-03-18'
        ])
    
    assert os.path.exists(jobs_file)
    
    # Stage 3: Run analysis
    from analysis.job_market_analysis import JobMarketAnalyzer
    
    analyzer = JobMarketAnalyzer(csv_file=jobs_file)
    analyzer.load_data()
    
    skills = analyzer.analyze_skills(top_n=10)
    assert 'skill' in skills
    assert 'count' in skills
    
    report = analyzer.generate_summary_report()
    assert 'Engineer' in report or 'JOB MARKET' in report
"""


# ============================================================================
# PERFORMANCE TESTS - Test System Performance
# ============================================================================

# File: tests/test_performance.py
"""
import pytest
import time
from job_scraper.pipelines import JobCleaningPipeline


@pytest.mark.performance
def test_pipeline_speed():
    '''Test that pipeline can process items quickly.'''
    pipeline = JobCleaningPipeline()
    
    item = {
        'job_title': 'Senior Engineer',
        'company': 'TechCorp',
        'job_url': 'https://example.com/job/1',
        'job_description': 'Test description',
    }
    
    start = time.time()
    for _ in range(1000):
        pipeline._clean_text('Test text')
    elapsed = time.time() - start
    
    # Should process 1000 items in less than 1 second
    assert elapsed < 1.0, f'Performance issue: {elapsed:.2f}s for 1000 items'
"""


# ============================================================================
# RUNNING TESTS
# ============================================================================

"""
Run all tests:
    pytest tests/

Run specific test file:
    pytest tests/test_pipelines.py

Run with verbose output:
    pytest tests/ -v

Run with coverage:
    pytest tests/ --cov=. --cov-report=html

Run only unit tests:
    pytest tests/ -m unit

Run performance tests:
    pytest tests/ -m performance

Run with markers:
    pytest tests/ -m "not integration"

Run in parallel (requires pytest-xdist):
    pytest tests/ -n auto

Watch mode (requires pytest-watch):
    ptw tests/
"""


# ============================================================================
# QUICK VALIDATION SCRIPTS
# ============================================================================

# File: validate_setup.py
"""
#!/usr/bin/env python
'''Quick validation that the system is set up correctly.'''

import os
import sys
import subprocess


def check_imports():
    '''Check that all required packages can be imported.'''
    packages = [
        'selenium',
        'scrapy',
        'pandas',
        'matplotlib',
        'seaborn',
    ]
    
    missing = []
    for package in packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f'❌ Missing packages: {", ".join(missing)}')
        print('   Run: pip install -r requirements.txt')
        return False
    
    print('✅ All packages imported successfully')
    return True


def check_files():
    '''Check that all required files exist.'''
    required_files = [
        'selenium/job_link_extractor.py',
        'scrapy_project/job_scraper/settings.py',
        'analysis/job_market_analysis.py',
        'README.md',
        'requirements.txt',
    ]
    
    missing = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing.append(file_path)
    
    if missing:
        print(f'❌ Missing files: {", ".join(missing)}')
        return False
    
    print('✅ All required files present')
    return True


def check_directories():
    '''Check that all required directories exist.'''
    required_dirs = [
        'data/raw',
        'data/final',
        'analysis/outputs',
    ]
    
    missing = []
    for dir_path in required_dirs:
        if not os.path.exists(dir_path):
            missing.append(dir_path)
    
    if missing:
        print(f'❌ Missing directories: {", ".join(missing)}')
        return False
    
    print('✅ All required directories exist')
    return True


if __name__ == '__main__':
    print('Running validation checks...')
    
    results = [
        check_imports(),
        check_files(),
        check_directories(),
    ]
    
    if all(results):
        print('\\n✅ All checks passed!')
        sys.exit(0)
    else:
        print('\\n❌ Some checks failed')
        sys.exit(1)
"""
