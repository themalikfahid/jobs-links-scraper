# Job Scraper Architecture Documentation

## System Overview

The Job Scraper system is built on a modular, three-stage architecture:

```
┌─────────────────────────────────────────────────────────────┐
│                    PUBLIC JOB BOARDS                         │
│         (Greenhouse, Lever, LinkedIn, etc.)                  │
└────────────┬────────────────────────────────────────────────┘
             │
        [Browser]
             │
    ┌────────▼──────────┐
    │   STAGE 1: Link   │
    │   Extraction      │
    │   (Selenium)      │
    └────────┬──────────┘
             │ job_links.csv
             ▼
    ┌─────────────────────┐
    │  STAGE 2: Detail    │
    │  Scraping           │
    │  (Scrapy)           │
    └────────┬────────────┘
             │
    ┌────────▼─────────────────────────────────┐
    │        Data Processing Pipelines         │
    │ ┌──────────────────────────────────────┐ │
    │ │ Validation │ Cleaning │ Skills │ Dedup│ │
    │ └──────────────────────────────────────┘ │
    └────────┬─────────────────────────────────┘
             │ jobs.csv / jobs.json
             ▼
    ┌────────────────────────┐
    │  STAGE 3: Analysis &   │
    │  Visualization         │
    │  (Pandas/Matplotlib)   │
    └────────┬───────────────┘
             │
    ┌────────▼──────────────────┐
    │  Insights & Reports       │
    │  - Top Skills             │
    │  - Job Markets            │
    │  - Companies              │
    │  - Entry-level roles      │
    └────────────────────────────┘
```

## Component Architecture

### 1. Selenium Module (`selenium/`)

**Purpose**: Extract job listing URLs from public job boards

**Components**:
- `JobLinkExtractor` class - Main orchestrator
- Browser automation via Selenium WebDriver
- Dynamic content handling (scrolling, pagination)
- Error recovery and logging

**Key Features**:
```python
JobLinkExtractor
├── setup_driver()           # Initialize Chrome WebDriver
├── extract_from_greenhouse() # Greenhouse board extraction
├── extract_from_lever()      # Lever board extraction
├── _scroll_and_extract_*()   # Dynamic content loading
├── _apply_filters()          # Location/remote filters
└── save_to_csv()             # CSV export
```

**Output**:
- `data/raw/job_links.csv` - URLs with metadata

**Configuration**:
```python
extractor = JobLinkExtractor(
    headless=True,   # Run in background
    timeout=10       # WebDriver wait timeout
)
```

### 2. Scrapy Module (`scrapy_project/`)

**Purpose**: Scrape detailed job information from URLs

**Key Files**:
- `items.py` - Data structure definition (JobItem)
- `settings.py` - Project configuration
- `pipelines.py` - Data processing pipeline
- `middlewares.py` - Request/response handlers
- `spiders/job_details.py` - Main spider

**Architecture**:

```python
JobItem (items.py)
    ↓
JobDetailsSpider (spiders/job_details.py)
    │
    ├─→ parse_page()
    │   ├─→ _parse_greenhouse()
    │   ├─→ _parse_lever()
    │   └─→ _parse_generic()
    │
    └─→ Item Pipelines (pipelines.py)
        ├─→ JobValidationPipeline (100)
        ├─→ JobCleaningPipeline (200)
        ├─→ SkillExtractionPipeline (300)
        ├─→ DeduplicationPipeline (400)
        └─→ DataExportPipeline (500)
```

**Pipeline Processing Order** (priority numbers):

1. **JobValidationPipeline (100)**
   - Validates all required fields exist
   - Drops invalid items

2. **JobCleaningPipeline (200)**
   - Strips whitespace
   - Normalizes employment types
   - Cleans text fields
   - Sets default values

3. **SkillExtractionPipeline (300)**
   - Detects tech skills from description
   - Compares against known skill database
   - Populates `required_skills` field

4. **DeduplicationPipeline (400)**
   - Tracks seen URLs
   - Prevents duplicate job entries

5. **DataExportPipeline (500)**
   - Writes to CSV file
   - Writes to JSON file
   - Maintains in-memory collection

**Spider Execution Flow**:

```
start_requests()
    │
    ├─→ Load job_links.csv
    ├─→ Extract URLs and domains
    └─→ Generate Scrapy Requests
            │
            ▼
        parse() [Callback for each response]
            │
            ├─→ Identify job board source
            ├─→ Route to appropriate parser
            │
            ├─→ _parse_greenhouse()
            ├─→ _parse_lever()
            └─→ _parse_generic()
                    │
                    ▼
                Generate JobItem
                    │
                    ▼
                Pipeline Processing
                (Validation → Cleaning → Skills → Dedup → Export)
```

### 3. Analysis Module (`analysis/`)

**Purpose**: Analyze and visualize job market trends

**Components**:
- `JobMarketAnalyzer` class - Main analyzer
- Pandas DataFrames for data manipulation
- Matplotlib/Seaborn for visualizations

**Key Methods**:

```python
JobMarketAnalyzer
├── load_data()                    # Load CSV into DataFrame
├── analyze_skills()               # Top in-demand skills
├── analyze_locations()            # Job distribution by location
├── analyze_companies()            # Top hiring companies
├── analyze_employment_types()     # Employment type distribution
├── analyze_entry_level_roles()    # Entry-level statistics
├── visualize_top_skills()         # Generate bar chart
├── visualize_top_locations()      # Generate bar chart
├── visualize_employment_types()   # Generate pie chart
└── generate_summary_report()      # Text report
```

**Output Files**:
- `analysis/outputs/analysis_report.txt` - Text summary
- `analysis/outputs/top_skills.png` - Skills chart
- `analysis/outputs/top_locations.png` - Location chart
- `analysis/outputs/employment_types.png` - Employment type chart

## Data Flow

### Stage 1: Link Extraction

```
Job Board URL
        ↓
  [Selenium]
  ├─ Navigate to board
  ├─ Wait for content load
  ├─ Apply filters (location, remote)
  ├─ Scroll and extract links
  └─ Remove duplicates
        ↓
job_links.csv
(job_url, extracted_date, source)
```

### Stage 2: Detail Scraping

```
job_links.csv
        ↓
  [Scrapy Spider]
  ├─ Read URLs from CSV
  ├─ Generate HTTP requests
  ├─ Fetch HTML responses
  ├─ Parse based on job board type
  └─ Extract structured fields
        ↓
  [Pipelines]
  ├─ Validate required fields
  ├─ Clean and normalize text
  ├─ Extract tech skills
  ├─ Deduplicate by URL
  └─ Export to CSV/JSON
        ↓
jobs.csv, jobs.json
(job_title, company, location, skills, etc.)
```

### Stage 3: Analysis

```
jobs.csv
        ↓
  [Pandas]
  ├─ Load CSV into DataFrame
  ├─ Calculate aggregations
  ├─ Identify patterns
  └─ Generate statistics
        ↓
  [Matplotlib/Seaborn]
  ├─ Create visualizations
  ├─ Generate charts
  └─ Export PNGs
        ↓
Reports and Charts
(insights, trends, visualizations)
```

## Data Model

### JobItem Structure

```python
JobItem {
    job_title: str              # "Senior Python Engineer"
    company: str                # "TechCorp"
    location: str               # "San Francisco, CA"
    department: str             # "Engineering" (optional)
    employment_type: str        # "Full-time", "Part-time", "Internship"
    posted_date: str            # "2024-03-18" (optional)
    job_url: str                # "https://..."
    job_description: str        # Full job description text
    required_skills: list       # ["Python", "Django", "AWS"]
    nice_to_have_skills: list   # Optional skills (if available)
    salary_range: str           # "$100k-$150k" (if available)
    application_url: str        # Direct application link (optional)
    source: str                 # "Greenhouse", "Lever", etc.
    extracted_date: str         # ISO timestamp of extraction
}
```

### Skill Detection Dictionary

Located in `SkillExtractionPipeline`:

```python
TECH_SKILLS = {
    'python', 'javascript', 'java', 'c++', 'c#', 'php', 'ruby', 'go',
    'typescript', 'kotlin', 'swift', 'r', 'scala', 'sql', 'html', 'css',
    'react', 'angular', 'vue', 'django', 'flask', 'spring', 'express',
    'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git',
    'postgresql', 'mysql', 'mongodb', 'redis', 'elasticsearch',
    'machine learning', 'deep learning', 'nlp', 'computer vision',
    'data science', 'analytics', 'pandas', 'numpy', 'scikit-learn',
    'tensorflow', 'pytorch', 'devops', 'ci/cd'
}
```

## Configuration and Settings

### Selenium Settings

File: `selenium/job_link_extractor.py`

```python
# Chrome options
options.add_argument('--headless')              # Headless mode
options.add_argument('--no-sandbox')            # Disable sandbox
options.add_argument('--disable-dev-shm-usage') # Disable /dev/shm
options.add_argument('--start-maximized')       # Full screen

# WebDriver settings
timeout = 10  # WebDriverWait timeout
```

### Scrapy Settings

File: `scrapy_project/job_scraper/settings.py`

```python
CONCURRENT_REQUESTS = 4              # Parallel requests
DOWNLOAD_DELAY = 2                   # Seconds between requests
COOKIES_ENABLED = False              # Don't use cookies
ROBOTSTXT_OBEY = True                # Respect robots.txt
DOWNLOAD_TIMEOUT = 30                # Request timeout
RETRY_TIMES = 3                       # Retry failed requests
LOG_LEVEL = 'INFO'                   # Logging verbosity
```

### Output Settings

```python
JOBS_CSV_FILE = '../data/final/jobs.csv'
JOBS_JSON_FILE = '../data/final/jobs.json'
HTTPCACHE_ENABLED = True             # Cache responses
```

## Error Handling Strategy

### Selenium Errors

```python
try:
    WebDriverWait(driver, timeout).until(...)
except TimeoutException:
    # Element didn't appear within timeout
    logger.warning("Element timeout")
except NoSuchElementException:
    # Element doesn't exist on page
    logger.warning("Element not found")
except StaleElementReferenceException:
    # Element disappeared during iteration
    logger.debug("Stale element reference")
```

### Scrapy Errors

```python
class JobDetailsSpider:
    def errback(self, failure):
        # Handle request failures
        logger.error(f"Request failed: {failure.request.url}")
        # Can log, store for retry, or skip
```

### Pipeline Errors

```python
class JobValidationPipeline:
    def process_item(self, item, spider):
        if missing_fields:
            raise DropItem(f"Missing fields: {missing_fields}")
        return item  # Continue pipeline on success
```

## Performance Considerations

### Concurrency

- **Selenium**: Single browser instance (inherently sequential)
- **Scrapy**: Configurable via `CONCURRENT_REQUESTS` (default: 4)

```python
CONCURRENT_REQUESTS = 4  # Increase for faster scraping
                         # Decrease if getting blocked
```

### Rate Limiting

```python
DOWNLOAD_DELAY = 2  # 2 seconds between requests
                    # Increase for polite scraping
```

### Memory Usage

- Deduplication pipeline stores all seen URLs in memory
- For millions of jobs, consider database-backed deduplication

### Caching

- HTTP caching enabled by default
- Avoid re-fetching same page multiple times

## Extensibility

### Adding Support for New Job Boards

1. **Add parser method to spider**:
   ```python
   def _parse_new_board(self, response, item):
       item['job_title'] = response.xpath("//.../<selector>")
       return item
   ```

2. **Update route in parse()**:
   ```python
   if 'newboard.com' in response.url:
       yield self._parse_new_board(response, item)
   ```

3. **Add board to source identifier**:
   ```python
   if 'newboard' in url:
       return 'NewBoard'
   ```

### Customizing Skill Extraction

Edit `TECH_SKILLS` in `SkillExtractionPipeline`:

```python
TECH_SKILLS = {
    'python', 'javascript',  # Add your skills
    'custom-skill',
}
```

### Adding New Analysis Methods

```python
class JobMarketAnalyzer:
    def analyze_salary_trends(self):
        """Analyze salary data by location and role"""
        df_with_salary = self.df[self.df['salary_range'].notna()]
        # Analysis logic
        return results
```

## Testing Strategy

### Unit Tests

```python
# tests/test_items.py
def test_job_item_creation():
    item = JobItem()
    item['job_title'] = "Engineer"
    assert item['job_title'] == "Engineer"

# tests/test_pipelines.py
def test_validation_pipeline():
    pipeline = JobValidationPipeline()
    item = {'job_title': 'Engineer'}  # Missing required fields
    with pytest.raises(DropItem):
        pipeline.process_item(item, None)
```

### Integration Tests

```python
# tests/test_spider.py
def test_spider_parsing():
    spider = JobDetailsSpider()
    response = get_fixture('greenhouse_job.html')
    items = list(spider.parse(response))
    assert len(items) == 1
    assert items[0]['job_title'] == "Senior Engineer"
```

## Logging Architecture

### Log Levels

- **DEBUG**: Detailed information, for diagnosing problems
- **INFO**: Confirmation that things are working as expected
- **WARNING**: Something unexpected happened
- **ERROR**: A serious problem, system couldn't perform task
- **CRITICAL**: A very serious error

### Log Locations

- `selenium/job_link_extractor.log` - Selenium operations
- `scrapy_project/job_scraper.log` - Scrapy operations
- Console output - Real-time monitoring

## Security Considerations

1. **No Credentials Storage**: Never commit passwords or API keys
2. **No PII Extraction**: Don't collect personal information beyond public job posts
3. **Rate Limiting**: Respect server resources with delays
4. **robots.txt Compliance**: Check and obey robots.txt
5. **User-Agent**: Identify requests clearly

## Scalability

### Current Limitations

- Single-threaded Selenium (bottleneck for link extraction)
- In-memory deduplication (memory limits ~millions of records)
- Local file storage (no centralized database)

### Scaling Strategies

1. **Horizontal Scaling**: Run multiple instances with different job boards
2. **Database Backend**: Replace CSV with PostgreSQL/MongoDB
3. **Queue System**: Use Celery + Redis for distributed processing
4. **Elasticsearch**: Replace Pandas analysis with ES aggregations
5. **Caching**: Use Redis cache for frequent queries

---

**Last Updated**: March 18, 2024  
**Version**: 1.0.0
