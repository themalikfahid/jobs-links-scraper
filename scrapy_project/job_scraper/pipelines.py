"""
Item pipelines for job scraper.
Handles validation, cleaning, skill extraction, deduplication, and export.
"""

import logging
import csv
import json
from datetime import datetime
from typing import Set
import re

logger = logging.getLogger(__name__)


class JobValidationPipeline:
    """Validate that all required fields are present in job items."""
    
    REQUIRED_FIELDS = ['job_title', 'company', 'job_url', 'job_description']
    
    def process_item(self, item, spider):
        """Validate required fields."""
        missing_fields = [field for field in self.REQUIRED_FIELDS if not item.get(field)]
        
        if missing_fields:
            logger.warning(f"Item missing required fields: {missing_fields}. Dropping item.")
            raise DropItem(f"Missing fields: {missing_fields}")
        
        return item


class JobCleaningPipeline:
    """Clean and normalize job item data."""
    
    def process_item(self, item, spider):
        """Clean and normalize string fields."""
        # Clean text fields
        for field in ['job_title', 'company', 'location', 'department', 'employment_type']:
            if field in item:
                item[field] = self._clean_text(item[field])
        
        # Clean description
        if 'job_description' in item:
            item['job_description'] = self._clean_text(item['job_description'])
        
        # Normalize employment type
        if 'employment_type' in item:
            item['employment_type'] = self._normalize_employment_type(item['employment_type'])
        
        # Ensure extracted_date is set
        if 'extracted_date' not in item:
            item['extracted_date'] = datetime.now().isoformat()
        
        # Clean skills
        if 'required_skills' in item and isinstance(item['required_skills'], list):
            item['required_skills'] = [self._clean_text(skill) for skill in item['required_skills']]
        
        return item
    
    @staticmethod
    def _clean_text(text: str) -> str:
        """Clean and normalize text."""
        if not text:
            return ""
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        # Remove special characters but keep alphanumeric and basic punctuation
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    @staticmethod
    def _normalize_employment_type(emp_type: str) -> str:
        """Normalize employment type values."""
        emp_type = emp_type.lower().strip()
        
        mapping = {
            'full time': 'Full-time',
            'full-time': 'Full-time',
            'ft': 'Full-time',
            'part time': 'Part-time',
            'part-time': 'Part-time',
            'pt': 'Part-time',
            'contract': 'Contract',
            'internship': 'Internship',
            'intern': 'Internship',
            'temporary': 'Temporary',
            'temp': 'Temporary',
        }
        
        return mapping.get(emp_type, emp_type.title())


class SkillExtractionPipeline:
    """Extract and normalize required skills."""
    
    # Common tech skills to detect
    TECH_SKILLS = {
        'python', 'javascript', 'java', 'c++', 'c#', 'php', 'ruby', 'go', 'rust',
        'typescript', 'kotlin', 'swift', 'r', 'scala', 'sql', 'html', 'css',
        'react', 'angular', 'vue', 'django', 'flask', 'spring', 'express',
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git',
        'postgresql', 'mysql', 'mongodb', 'redis', 'elasticsearch',
        'machine learning', 'deep learning', 'nlp', 'computer vision',
        'data science', 'analytics', 'pandas', 'numpy', 'scikit-learn',
        'tensorflow', 'pytorch', 'kubernetes', 'devops', 'ci/cd'
    }
    
    def process_item(self, item, spider):
        """Extract skills from job description."""
        if 'job_description' not in item:
            item['required_skills'] = item.get('required_skills', [])
            return item
        
        description = item['job_description'].lower()
        
        # Extract skills mentioned in description
        found_skills = set()
        for skill in self.TECH_SKILLS:
            if skill in description:
                found_skills.add(skill.title())
        
        # Combine with any already-extracted skills
        existing_skills = set(item.get('required_skills', []))
        item['required_skills'] = list(existing_skills | found_skills)
        
        return item


class DeduplicationPipeline:
    """Deduplicate items based on job_url."""
    
    def __init__(self):
        """Initialize the deduplication pipeline."""
        self.seen_urls: Set[str] = set()
    
    def process_item(self, item, spider):
        """Check for duplicates based on job URL."""
        if item['job_url'] in self.seen_urls:
            logger.warning(f"Duplicate job found: {item['job_url']}")
            raise DropItem("Duplicate job URL")
        
        self.seen_urls.add(item['job_url'])
        return item


class DataExportPipeline:
    """Export items to CSV and JSON files."""
    
    def __init__(self):
        """Initialize the export pipeline."""
        self.csv_file = None
        self.csv_writer = None
        self.items_list = []
    
    def open_spider(self, spider):
        """Initialize export files when spider opens."""
        import os
        
        # Create output directories if they don't exist
        csv_path = spider.settings.get('JOBS_CSV_FILE', '../data/final/jobs.csv')
        json_path = spider.settings.get('JOBS_JSON_FILE', '../data/final/jobs.json')
        
        os.makedirs(os.path.dirname(os.path.abspath(csv_path)), exist_ok=True)
        
        # Open CSV file
        self.csv_file = open(csv_path, 'w', newline='', encoding='utf-8')
        
        # Initialize CSV writer with fieldnames
        fieldnames = [
            'job_title', 'company', 'location', 'department',
            'employment_type', 'posted_date', 'job_url',
            'job_description', 'required_skills', 'nice_to_have_skills',
            'salary_range', 'source', 'extracted_date'
        ]
        self.csv_writer = csv.DictWriter(self.csv_file, fieldnames=fieldnames)
        self.csv_writer.writeheader()
        
        logger.info(f"Export files initialized: CSV={csv_path}, JSON={json_path}")
        self.json_path = json_path
    
    def close_spider(self, spider):
        """Close and finalize export files when spider closes."""
        # Close CSV file
        if self.csv_file:
            self.csv_file.close()
        
        # Write JSON file
        with open(self.json_path, 'w', encoding='utf-8') as f:
            json.dump(self.items_list, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Exported {len(self.items_list)} jobs to CSV and JSON")
    
    def process_item(self, item, spider):
        """Export item to CSV and collect for JSON export."""
        # Convert list fields to strings for CSV
        item_dict = dict(item)
        if item_dict.get('required_skills'):
            item_dict['required_skills'] = '; '.join(item_dict['required_skills'])
        if item_dict.get('nice_to_have_skills'):
            item_dict['nice_to_have_skills'] = '; '.join(item_dict['nice_to_have_skills'])
        
        # Write to CSV
        self.csv_writer.writerow(item_dict)
        
        # Collect for JSON (restore list format)
        item_json = dict(item)
        if isinstance(item_json.get('required_skills'), str):
            item_json['required_skills'] = item_json['required_skills'].split('; ')
        self.items_list.append(item_json)
        
        return item


class DropItem(Exception):
    """Exception to drop an item from processing."""
    pass
