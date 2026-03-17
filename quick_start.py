"""
Quick start examples for the Job Scraper project.
Run these examples to understand the three-stage pipeline.
"""

# ============================================================================
# EXAMPLE 1: Selenium - Extract Job Links
# ============================================================================

def example_selenium_extraction():
    """
    Example: Extract job links from a public job board using Selenium.
    Output: data/raw/job_links.csv
    """
    from selenium.job_link_extractor import JobLinkExtractor
    
    # Initialize extractor
    extractor = JobLinkExtractor(headless=True, timeout=10)
    
    # Example: Extract from Greenhouse
    # Replace with an actual public job board URL
    job_links = extractor.extract_from_greenhouse(
        board_url="https://example.greenhouse.io/jobs",
        location_filter="San Francisco, CA",  # Optional
        remote_only=False
    )
    
    print(f"Extracted {len(job_links)} job links")
    
    # Save to CSV
    extractor.save_to_csv("data/raw/job_links.csv")
    print("Saved to data/raw/job_links.csv")


# ============================================================================
# EXAMPLE 2: Scrapy - Scrape Job Details
# ============================================================================

def example_scrapy_scraping():
    """
    Example: Scrape detailed job information from extracted links.
    Output: data/final/jobs.csv, data/final/jobs.json
    
    From command line in scrapy_project directory:
    $ scrapy crawl job_details
    or with custom CSV:
    $ scrapy crawl job_details -a csv_file=../data/raw/job_links.csv
    """
    print("""
    To run Scrapy spider:
    
    1. Navigate to scrapy_project directory:
       cd scrapy_project/
    
    2. Run the spider:
       scrapy crawl job_details
    
    3. Check output:
       ls ../data/final/  # Should show jobs.csv and jobs.json
    """)


# ============================================================================
# EXAMPLE 3: Analysis - Analyze Job Market
# ============================================================================

def example_analysis():
    """
    Example: Analyze job market trends and create visualizations.
    Output: analysis/outputs/ (charts and reports)
    """
    from analysis.job_market_analysis import JobMarketAnalyzer
    
    # Initialize analyzer
    analyzer = JobMarketAnalyzer(csv_file='data/final/jobs.csv')
    
    # Load data
    analyzer.load_data()
    
    # Get various analyses
    print("Top 10 In-Demand Skills:")
    skills = analyzer.analyze_skills(top_n=10)
    for skill, count in zip(skills['skill'], skills['count']):
        print(f"  {skill}: {count}")
    
    print("\nTop 10 Job Markets:")
    locations = analyzer.analyze_locations(top_n=10)
    for loc, count in zip(locations['location'], locations['count']):
        print(f"  {loc}: {count}")
    
    print("\nTop 10 Hiring Companies:")
    companies = analyzer.analyze_companies(top_n=10)
    for company, count in zip(companies['company'], companies['count']):
        print(f"  {company}: {count}")
    
    # Generate report
    report = analyzer.generate_summary_report()
    print("\n" + report)
    
    # Create visualizations
    analyzer.visualize_top_skills(top_n=15)
    analyzer.visualize_top_locations(top_n=15)
    analyzer.visualize_employment_types()
    
    print("\nVisualizations saved to analysis/outputs/")


# ============================================================================
# EXAMPLE 4: Complete Pipeline
# ============================================================================

def example_full_pipeline():
    """
    Run the complete three-stage pipeline.
    """
    print("""
    COMPLETE PIPELINE
    
    Stage 1: Selenium Link Extraction
    $ python selenium/job_link_extractor.py
    
    Stage 2: Scrapy Detail Scraping
    $ cd scrapy_project
    $ scrapy crawl job_details
    $ cd ..
    
    Stage 3: Analysis & Visualization
    $ python analysis/job_market_analysis.py
    
    Check outputs:
    - data/raw/job_links.csv          (extracted URLs)
    - data/final/jobs.csv              (job details)
    - data/final/jobs.json             (JSON format)
    - analysis/outputs/                (visualizations)
    """)


# ============================================================================
# EXAMPLE 5: Custom Analysis
# ============================================================================

def example_custom_analysis():
    """
    Example of custom analysis using pandas.
    """
    import pandas as pd
    
    # Load the data
    df = pd.read_csv('data/final/jobs.csv')
    
    print(f"Total jobs: {len(df)}")
    print(f"Unique companies: {df['company'].nunique()}")
    print(f"Unique locations: {df['location'].nunique()}")
    
    # Entry-level roles
    entry_mask = df['job_title'].str.lower().str.contains('entry|junior|intern', na=False)
    entry_level = df[entry_mask]
    print(f"\nEntry-level roles: {len(entry_level)} ({len(entry_level)/len(df)*100:.1f}%)")
    
    # Remote roles
    if 'location' in df.columns:
        remote_mask = df['location'].str.lower().str.contains('remote', na=False)
        print(f"Remote roles: {len(df[remote_mask])} ({len(df[remote_mask])/len(df)*100:.1f}%)")
    
    # Most common locations
    print("\nTop 5 locations:")
    print(df['location'].value_counts().head(5))
    
    # Export filtered results
    remote_jobs = df[df['location'].str.lower().str.contains('remote', na=False)]
    remote_jobs.to_csv('data/final/remote_jobs.csv', index=False)
    print("\nExported remote jobs to data/final/remote_jobs.csv")


# ============================================================================
# EXAMPLE 6: Data Format Examples
# ============================================================================

def example_data_formats():
    """
    Show example data formats from each stage.
    """
    print("""
    DATA FORMAT EXAMPLES
    
    ===================
    Stage 1: job_links.csv
    ===================
    job_url,extracted_date,source
    https://example.greenhouse.io/jobs/123,2024-03-18T10:30:00,Greenhouse
    https://example.lever.co/jobs/456,2024-03-18T10:31:00,Lever
    
    ====================
    Stage 2: jobs.csv
    ====================
    job_title,company,location,employment_type,required_skills,job_url
    Senior Python Engineer,TechCorp,San Francisco CA,Full-time,"Python; Django; AWS",https://...
    Data Analyst,DataCorp,Remote,Full-time,"SQL; Python; Tableau",https://...
    
    ====================
    Stage 3: jobs.json
    ====================
    [
      {
        "job_title": "Senior Python Engineer",
        "company": "TechCorp",
        "required_skills": ["Python", "Django", "AWS"],
        "job_url": "https://..."
      },
      ...
    ]
    """)


# ============================================================================
# Main
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("Job Scraper - Quick Start Examples")
    print("="*60)
    
    examples = [
        ("1", "Selenium Extraction Example", example_selenium_extraction),
        ("2", "Scrapy Scraping Example", example_scrapy_scraping),
        ("3", "Analysis Example", example_analysis),
        ("4", "Complete Pipeline", example_full_pipeline),
        ("5", "Custom Analysis Example", example_custom_analysis),
        ("6", "Data Format Examples", example_data_formats),
        ("0", "Exit", lambda: None),
    ]
    
    while True:
        print("\nSelect an example to run:")
        for num, name, _ in examples:
            print(f"  {num}. {name}")
        
        choice = input("\nEnter choice (0-6): ").strip()
        
        for num, name, func in examples:
            if choice == num:
                if num == "0":
                    print("Exiting...")
                    break
                print(f"\n{'='*60}")
                print(f"Running: {name}")
                print(f"{'='*60}\n")
                try:
                    func()
                except Exception as e:
                    print(f"Error: {e}")
                    print("\nMake sure to run this from the project root directory")
                    print("and that all dependencies are installed")
                break
        else:
            print("Invalid choice. Please try again.")
            continue
        
        if choice == "0":
            break
