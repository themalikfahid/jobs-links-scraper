"""
Define the data structures for scraped job items.
"""

import scrapy


class JobItem(scrapy.Item):
    """
    Item for scraped job listings.
    
    Fields:
        job_title: Title of the job position
        company: Company name
        location: Job location
        department: Department or team
        employment_type: Full-time, Part-time, Contract, Internship, etc.
        posted_date: When the job was posted
        job_url: URL to the full job posting
        job_description: Full job description text
        required_skills: List of required skills (extracted)
        nice_to_have_skills: Optional skills
        salary_range: Salary information if available
        application_url: URL to apply
        source: Which job board (Greenhouse, Lever, etc.)
        extracted_date: When we extracted this data
    """
    
    job_title = scrapy.Field()
    company = scrapy.Field()
    location = scrapy.Field()
    department = scrapy.Field()
    employment_type = scrapy.Field()
    posted_date = scrapy.Field()
    job_url = scrapy.Field()
    job_description = scrapy.Field()
    required_skills = scrapy.Field()
    nice_to_have_skills = scrapy.Field()
    salary_range = scrapy.Field()
    application_url = scrapy.Field()
    source = scrapy.Field()
    extracted_date = scrapy.Field()
