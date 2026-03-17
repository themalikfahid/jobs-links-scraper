# Job Market Scraper & Analyzer

A production-quality Python project that combines Selenium and Scrapy to analyze real-world job market trends. Automates job link extraction, detailed data scraping, and provides comprehensive market analysis with visualizations.

## 🎯 Project Overview

This system uses a two-stage approach:

1. **Selenium Module**: Automated browser automation to extract job listing URLs from public job boards (Greenhouse, Lever, etc.)
2. **Scrapy Module**: Distributed web scraping to extract detailed job information from each listing
3. **Analysis Engine**: Data analysis and visualization of job market trends

### Key Features

- ✅ Robust error handling and logging
- ✅ Headless browser support
- ✅ Dynamic content handling (scrolling, pagination, load-more buttons)
- ✅ Automatic skill extraction using keyword detection
- ✅ Data deduplication and validation
- ✅ Polite scraping with configurable delays
- ✅ Both CSV and JSON output formats
- ✅ Comprehensive market trend analysis
- ✅ Beautiful visualizations and reports
- ✅ Fully modular and reusable architecture

## 📁 Project Structure

```
Job_scraper/
├── selenium/
│   └── job_link_extractor.py          # Main Selenium scraper
├── scrapy_project/
│   ├── scrapy.cfg
│   └── job_scraper/
│       ├── __init__.py
│       ├── items.py                    # Data structures (JobItem)
│       ├── settings.py                 # Scrapy configuration
│       ├── pipelines.py                # Data processing pipelines
│       ├── middlewares.py              # Custom middlewares
│       └── spiders/
│           └── job_details.py          # Main scraping spider
├── data/
│   ├── raw/
│   │   └── job_links.csv               # Output from Selenium stage
│   └── final/
│       ├── jobs.csv                    # Main dataset
│       └── jobs.json                   # Alternative JSON format
├── analysis/
│   ├── job_market_analysis.py          # Analysis and visualization
│   └── outputs/
│       ├── top_skills.png
│       ├── top_locations.png
│       ├── employment_types.png
│       └── analysis_report.txt
├── docs/
│   ├── GIT_WORKFLOW.md                 # Git best practices
│   └── ARCHITECTURE.md                 # Technical documentation
├── requirements.txt                    # Python dependencies
├── .gitignore
└── README.md                           # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Chrome/Chromium browser installed
- pip or conda for package management

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Job_scraper
   ```

2. **Create a virtual environment**
   ```bash
   # Using venv
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   
   # Using conda
   conda create -n job_scraper python=3.10
   conda activate job_scraper
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download ChromeDriver** (if not already in PATH)
   - Download from: https://chromedriver.chromium.org/
   - Add to your system PATH or place in the selenium/ directory

## 📖 Usage Guide

### Stage 1: Extract Job Links with Selenium

Extract job listing URLs from a public job board:

```python
from selenium.job_link_extractor import JobLinkExtractor

# Create extractor
extractor = JobLinkExtractor(headless=True, timeout=10)

# Extract from Greenhouse board
job_links = extractor.extract_from_greenhouse(
    board_url="https://example.greenhouse.io/jobs",
    location_filter="United States",  # Optional
    remote_only=False
)

# Save to CSV
extractor.save_to_csv("data/raw/job_links.csv")

# Result: data/raw/job_links.csv with columns: job_url, extracted_date, source
```

#### Supported Job Boards

- **Greenhouse** (`extract_from_greenhouse()`)
- **Lever** (`extract_from_lever()`)
- Generic job boards with custom XPath selectors

#### Configuration Options

```python
# Selenium spider options
extractor = JobLinkExtractor(
    headless=True,        # Run in headless mode for production
    timeout=10            # WebDriver wait timeout in seconds
)

# Filter options
extractor.extract_from_greenhouse(
    board_url="https://company.greenhouse.io/jobs",
    search_keywords=["Software Engineer", "Data Analyst"],  # Optional search
    location_filter="San Francisco, CA",                    # Optional filter
    remote_only=True                                        # Optional filter
)
```

### Stage 2: Scrape Job Details with Scrapy

Run the Scrapy spider to extract detailed information from each job link:

```bash
# From the scrapy_project directory
cd scrapy_project

# Run spider with default settings (reads from ../data/raw/job_links.csv)
scrapy crawl job_details

# Run with custom CSV file
scrapy crawl job_details -a csv_file=/path/to/jobs.csv
```

#### What the Spider Extracts

For each job posting, the spider extracts:

- `job_title` - Position title
- `company` - Company name
- `location` - Job location
- `department` - Department or team
- `employment_type` - Full-time, Part-time, Internship, etc.
- `posted_date` - When job was posted
- `job_url` - URL to job posting
- `job_description` - Full job description text
- `required_skills` - Auto-detected required technical skills
- `nice_to_have_skills` - Optional qualifications
- `salary_range` - Compensation info (if available)
- `source` - Job board source (Greenhouse, Lever, etc.)
- `extracted_date` - When we scraped the data

#### Output Formats

The spider generates two output files:

**CSV Format** (`data/final/jobs.csv`)
- Tabular format, easy to import into Excel/pandas
- Skills are semicolon-separated

**JSON Format** (`data/final/jobs.json`)
- Structured format for programmatic access
- Skills are arrays

### Stage 3: Analyze and Visualize

Run the analysis script to generate insights and visualizations:

```bash
cd analysis
python job_market_analysis.py
```

This generates:

1. **analysis_report.txt** - Comprehensive summary report with:
   - Total jobs and companies analyzed
   - Top 10 in-demand skills
   - Top 10 job markets by location
   - Top 10 hiring companies
   - Employment type distribution
   - Entry-level role statistics

2. **Visualizations** (in `outputs/` directory):
   - `top_skills.png` - Bar chart of in-demand skills
   - `top_locations.png` - Geographic job distribution
   - `employment_types.png` - Pie chart of job types

#### Python API

```python
from analysis.job_market_analysis import JobMarketAnalyzer

# Initialize
analyzer = JobMarketAnalyzer(csv_file='data/final/jobs.csv')
analyzer.load_data()

# Get specific analyses
top_skills = analyzer.analyze_skills(top_n=20)      # Dict with 'skill' and 'count'
top_locations = analyzer.analyze_locations(top_n=15) # Dict with 'location' and 'count'
top_companies = analyzer.analyze_companies(top_n=20)  # Dict with 'company' and 'count'
entry_level = analyzer.analyze_entry_level_roles()    # Dict with entry-level stats
employment = analyzer.analyze_employment_types()      # Dict with employment distribution

# Generate report
report = analyzer.generate_summary_report()
print(report)

# Create visualizations
analyzer.visualize_top_skills(top_n=15)
analyzer.visualize_top_locations(top_n=15)
analyzer.visualize_employment_types()
```

## 🔍 Data Pipeline

```
│ Public Job Board (Greenhouse, Lever, etc.)
│
├─→ [Selenium Extraction] 
│   └─→ Extract job listing URLs
│   └─→ data/raw/job_links.csv
│
├─→ [Scrapy Scraping]
│   └─→ Fetch each job detail page
│   └─→ Extract structured data
│   └─→ Data validation & cleaning
│   └─→ Skill extraction
│   └─→ Deduplication
│   └─→ data/final/jobs.csv, jobs.json
│
└─→ [Analysis]
    └─→ Generate insights
    └─→ Create visualizations
    └─→ analysis/outputs/
```

## 🛡️ Ethical Scraping Practices

This project follows ethical web scraping principles:

- ✅ **Public Data Only**: Only scrapes publicly visible job listings
- ✅ **Rate Limiting**: Configurable delays between requests (default: 2 seconds)
- ✅ **Robots.txt Compliance**: Respects `robots.txt` rules
- ✅ **No Login/Authentication Bypass**: Never attempts to bypass security
- ✅ **No CAPTCHA Breaking**: Never attempts to break CAPTCHAs
- ✅ **Proper User-Agent**: Identifies requests appropriately
- ✅ **Robots.txt Obedience**: Set `ROBOTSTXT_OBEY = True` in settings.py

## 📊 Data Quality Features

### Data Validation
- Required fields check (title, company, description)
- Drop incomplete records

### Data Cleaning
- Strip whitespace and normalize text
- Normalize employment types
- Handle missing values

### Skill Extraction
- Pattern-based detection of 50+ common tech skills
- Python, JavaScript, Java, SQL, AWS, Docker, etc.
- Customizable skill dictionary

### Deduplication
- Remove duplicate job postings by URL
- Prevent duplicate entries in output

## ⚙️ Configuration

### Selenium Configuration

Edit `selenium/job_link_extractor.py`:

```python
extractor = JobLinkExtractor(
    headless=True,    # Toggle headless mode
    timeout=10        # WebDriver timeout (seconds)
)
```

### Scrapy Configuration

Edit `scrapy_project/job_scraper/settings.py`:

```python
CONCURRENT_REQUESTS = 4          # Parallel requests
DOWNLOAD_DELAY = 2               # Delay between requests (seconds)
COOKIES_ENABLED = False          # Disable cookies
ROBOTSTXT_OBEY = True            # Respect robots.txt
LOG_LEVEL = 'INFO'               # Logging level
```

### Analysis Configuration

Edit `analysis/job_market_analysis.py`:

```python
analyzer = JobMarketAnalyzer(csv_file='./data/final/jobs.csv')
analyzer.visualize_top_skills(top_n=20)  # Customize top N
```

## 🐛 Troubleshooting

### ChromeDriver Issues
```
WebDriverException: 'chromedriver' executable needs to be in PATH
```
**Solution**: 
- Download ChromeDriver matching your Chrome version
- Add to PATH or place in `selenium/` directory

### CSV Not Found
```
FileNotFoundError: CSV file not found: data/raw/job_links.csv
```
**Solution**: 
- Run Selenium extractor first to generate the CSV file
- Verify file path is correct

### Spider No Results
```
Loaded 0 job URLs from data/raw/job_links.csv
```
**Solution**:
- Verify job_links.csv contains URLs
- Check that job board selectors match the target site

### Connection Timeout
```
TimeoutException: Message: Timeout waiting for element
```
**Solution**:
- Increase timeout: `extractor = JobLinkExtractor(timeout=20)`
- Check job board is accessible and loading properly

## 📝 Output Example

### CSV Output
```
job_title,company,location,employment_type,required_skills,job_url,extracted_date
Senior Python Engineer,TechCorp,San Francisco CA,Full-time,"Python; Django; PostgreSQL; Docker; AWS",https://...,2024-03-18T10:30:00
```

### JSON Output
```json
[
  {
    "job_title": "Senior Python Engineer",
    "company": "TechCorp",
    "location": "San Francisco CA",
    "employment_type": "Full-time",
    "required_skills": ["Python", "Django", "PostgreSQL", "Docker", "AWS"],
    "job_url": "https://...",
    "extracted_date": "2024-03-18T10:30:00"
  }
]
```

### Analysis Report Sample
```
================================================================================
JOB MARKET ANALYSIS REPORT
Generated: 2024-03-18 10:30:00
================================================================================

DATA OVERVIEW
----------------------------------------
Total Jobs Analyzed: 1,250
Unique Companies: 312
Unique Locations: 45

TOP IN-DEMAND SKILLS
----------------------------------------
  Python: 847 postings
  JavaScript: 623 postings
  AWS: 512 postings
  React: 489 postings
  SQL: 456 postings
  Docker: 412 postings
  Kubernetes: 387 postings
  Java: 356 postings
  Go: 234 postings
  Machine Learning: 187 postings
```

## 📚 Documentation

- See [GIT_WORKFLOW.md](docs/GIT_WORKFLOW.md) for Git branching strategy and best practices
- See [ARCHITECTURE.md](docs/ARCHITECTURE.md) for detailed technical architecture
- See [requirements.txt](requirements.txt) for all dependencies

## 🔧 Technologies Used

- **Selenium** - Browser automation for dynamic content
- **Scrapy** - Distributed web scraping framework
- **Pandas** - Data manipulation and analysis
- **Matplotlib & Seaborn** - Data visualization
- **Python 3.8+** - Core language

## 📄 License

MIT License - See LICENSE file for details

## 🤝 Contributing

1. Create feature branch: `git checkout -b feature/new-feature`
2. Make your changes with tests
3. Submit pull request with clear description
4. Follow PEP 8 style guidelines
5. Add/update documentation as needed

## 📧 Support

For issues or questions:
1. Check this README
2. Review error logs in project root
3. Consult technical documentation in `/docs`
4. Open an issue with detailed error information

## ⭐ Best Practices

- Always run in a virtual environment
- Keep Chrome/Chromium updated for Selenium compatibility
- Monitor API rate limits and adjust DOWNLOAD_DELAY if needed
- Regularly check job board structure for selector changes
- Test on small dataset before large-scale scraping
- Maintain an audit log of scraping runs

---

**Last Updated**: March 18, 2024  
**Maintained By**: Senior Python Engineer  
**Python Version**: 3.8+
