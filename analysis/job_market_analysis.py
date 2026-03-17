"""
Job Market Analysis Script

Analyzes scraped job data to identify trends, top skills, companies, locations, etc.
Generates charts and summary statistics.
"""

import os
import logging
from pathlib import Path
from collections import Counter
from datetime import datetime

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)
logger = logging.getLogger(__name__)

# Set style for plots
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)


class JobMarketAnalyzer:
    """Analyze job market trends from scraped job data."""
    
    def __init__(self, csv_file: str = './data/final/jobs.csv'):
        """
        Initialize analyzer with job data.
        
        Args:
            csv_file: Path to jobs CSV file
        """
        self.csv_file = csv_file
        self.df = None
        self.output_dir = './analysis/outputs'
        self.create_output_directory()
        
    def create_output_directory(self):
        """Create output directory for charts and reports."""
        os.makedirs(self.output_dir, exist_ok=True)
        logger.info(f"Output directory: {self.output_dir}")
    
    def load_data(self) -> pd.DataFrame:
        """Load job data from CSV."""
        if not os.path.exists(self.csv_file):
            logger.error(f"CSV file not found: {self.csv_file}")
            raise FileNotFoundError(f"Data file not found: {self.csv_file}")
        
        try:
            self.df = pd.read_csv(self.csv_file)
            logger.info(f"Loaded {len(self.df)} jobs from {self.csv_file}")
            return self.df
        except Exception as e:
            logger.error(f"Error loading CSV: {e}")
            raise
    
    def analyze_skills(self, top_n: int = 20) -> dict:
        """
        Analyze most in-demand skills.
        
        Args:
            top_n: Number of top skills to return
            
        Returns:
            Dictionary with top skills and their counts
        """
        logger.info("Analyzing top in-demand skills...")
        
        if self.df is None:
            self.load_data()
        
        all_skills = []
        for skills_str in self.df['required_skills'].dropna():
            if isinstance(skills_str, str):
                skills = [s.strip().title() for s in skills_str.split(';')]
                all_skills.extend(skills)
        
        skill_counts = Counter(all_skills).most_common(top_n)
        
        result = {
            'skill': [skill for skill, count in skill_counts],
            'count': [count for skill, count in skill_counts]
        }
        
        logger.info(f"Found {len(all_skills)} total skill mentions")
        logger.info(f"Top {top_n} skills: {result['skill']}")
        
        return result
    
    def analyze_locations(self, top_n: int = 15) -> dict:
        """
        Analyze job distribution by location.
        
        Args:
            top_n: Number of top locations to return
            
        Returns:
            Dictionary with locations and job counts
        """
        logger.info("Analyzing job distribution by location...")
        
        if self.df is None:
            self.load_data()
        
        location_counts = self.df['location'].value_counts().head(top_n)
        
        result = {
            'location': location_counts.index.tolist(),
            'count': location_counts.values.tolist()
        }
        
        logger.info(f"Top {top_n} locations: {result['location'][:5]}...")
        
        return result
    
    def analyze_companies(self, top_n: int = 20) -> dict:
        """
        Analyze companies hiring the most.
        
        Args:
            top_n: Number of top companies to return
            
        Returns:
            Dictionary with companies and job counts
        """
        logger.info("Analyzing top hiring companies...")
        
        if self.df is None:
            self.load_data()
        
        company_counts = self.df['company'].value_counts().head(top_n)
        
        result = {
            'company': company_counts.index.tolist(),
            'count': company_counts.values.tolist()
        }
        
        logger.info(f"Top {top_n} companies: {result['company'][:5]}...")
        
        return result
    
    def analyze_employment_types(self) -> dict:
        """
        Analyze distribution of employment types (full-time, part-time, etc.).
        
        Returns:
            Dictionary with employment type distributions
        """
        logger.info("Analyzing employment types...")
        
        if self.df is None:
            self.load_data()
        
        emp_type_counts = self.df['employment_type'].value_counts()
        
        result = {
            'employment_type': emp_type_counts.index.tolist(),
            'count': emp_type_counts.values.tolist()
        }
        
        logger.info(f"Employment type distribution: {result}")
        
        return result
    
    def analyze_entry_level_roles(self) -> dict:
        """
        Identify entry-level and internship positions.
        
        Returns:
            Dictionary with entry-level role statistics
        """
        logger.info("Analyzing entry-level roles...")
        
        if self.df is None:
            self.load_data()
        
        # Find entry-level positions
        entry_level_keywords = ['entry level', 'entry-level', 'junior', 'intern', 'internship', 'graduate']
        entry_mask = self.df['job_title'].str.lower().str.contains(
            '|'.join(entry_level_keywords), na=False
        ) | self.df['employment_type'].str.lower().str.contains('intern', na=False)
        
        entry_level_jobs = self.df[entry_mask]
        
        result = {
            'total_entry_level': len(entry_level_jobs),
            'percentage': round(len(entry_level_jobs) / len(self.df) * 100, 2),
            'top_roles': entry_level_jobs['job_title'].value_counts().head(10).to_dict()
        }
        
        logger.info(f"Entry-level roles found: {result['total_entry_level']} ({result['percentage']}%)")
        
        return result
    
    def visualize_top_skills(self, top_n: int = 15):
        """Generate bar chart for top skills."""
        logger.info("Generating top skills chart...")
        
        skills_data = self.analyze_skills(top_n)
        
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.barh(skills_data['skill'], skills_data['count'], color='steelblue')
        ax.set_xlabel('Number of Job Postings', fontsize=12)
        ax.set_ylabel('Skill', fontsize=12)
        ax.set_title(f'Top {top_n} In-Demand Skills', fontsize=14, fontweight='bold')
        ax.invert_yaxis()
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, 'top_skills.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        logger.info(f"Saved chart: {output_path}")
        plt.close()
    
    def visualize_top_locations(self, top_n: int = 15):
        """Generate bar chart for top locations."""
        logger.info("Generating top locations chart...")
        
        locations_data = self.analyze_locations(top_n)
        
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.barh(locations_data['location'], locations_data['count'], color='coral')
        ax.set_xlabel('Number of Job Postings', fontsize=12)
        ax.set_ylabel('Location', fontsize=12)
        ax.set_title(f'Top {top_n} Job Markets by Location', fontsize=14, fontweight='bold')
        ax.invert_yaxis()
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, 'top_locations.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        logger.info(f"Saved chart: {output_path}")
        plt.close()
    
    def visualize_employment_types(self):
        """Generate pie chart for employment types."""
        logger.info("Generating employment types chart...")
        
        emp_data = self.analyze_employment_types()
        
        fig, ax = plt.subplots(figsize=(10, 8))
        colors = plt.cm.Set3(range(len(emp_data['employment_type'])))
        ax.pie(emp_data['count'], labels=emp_data['employment_type'], 
               autopct='%1.1f%%', colors=colors, startangle=90)
        ax.set_title('Job Distribution by Employment Type', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, 'employment_types.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        logger.info(f"Saved chart: {output_path}")
        plt.close()
    
    def generate_summary_report(self) -> str:
        """
        Generate a comprehensive summary report.
        
        Returns:
            Summary report as string
        """
        logger.info("Generating summary report...")
        
        if self.df is None:
            self.load_data()
        
        report = []
        report.append("=" * 80)
        report.append("JOB MARKET ANALYSIS REPORT")
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("=" * 80)
        report.append("")
        
        # Data Overview
        report.append("DATA OVERVIEW")
        report.append("-" * 40)
        report.append(f"Total Jobs Analyzed: {len(self.df)}")
        report.append(f"Unique Companies: {self.df['company'].nunique()}")
        report.append(f"Unique Locations: {self.df['location'].nunique()}")
        report.append("")
        
        # Top Skills
        report.append("TOP IN-DEMAND SKILLS")
        report.append("-" * 40)
        skills = self.analyze_skills(top_n=10)
        for skill, count in zip(skills['skill'], skills['count']):
            report.append(f"  {skill}: {count} postings")
        report.append("")
        
        # Top Locations
        report.append("TOP JOB MARKETS")
        report.append("-" * 40)
        locations = self.analyze_locations(top_n=10)
        for loc, count in zip(locations['location'], locations['count']):
            report.append(f"  {loc}: {count} postings")
        report.append("")
        
        # Top Companies
        report.append("TOP HIRING COMPANIES")
        report.append("-" * 40)
        companies = self.analyze_companies(top_n=10)
        for company, count in zip(companies['company'], companies['count']):
            report.append(f"  {company}: {count} job postings")
        report.append("")
        
        # Employment Types
        report.append("EMPLOYMENT TYPE DISTRIBUTION")
        report.append("-" * 40)
        emp_types = self.analyze_employment_types()
        for emp_type, count in zip(emp_types['employment_type'], emp_types['count']):
            pct = (count / len(self.df)) * 100
            report.append(f"  {emp_type}: {count} ({pct:.1f}%)")
        report.append("")
        
        # Entry-Level Roles
        report.append("ENTRY-LEVEL OPPORTUNITIES")
        report.append("-" * 40)
        entry_level = self.analyze_entry_level_roles()
        report.append(f"  Total Entry-Level Roles: {entry_level['total_entry_level']} ({entry_level['percentage']}%)")
        report.append("  Top Entry-Level Positions:")
        for role, count in list(entry_level['top_roles'].items())[:5]:
            report.append(f"    - {role}: {count}")
        report.append("")
        
        # Statistics
        report.append("STATISTICS")
        report.append("-" * 40)
        if 'salary_range' in self.df.columns:
            report.append(f"Jobs with salary info: {self.df['salary_range'].notna().sum()}")
        report.append("")
        
        report.append("=" * 80)
        
        report_text = '\n'.join(report)
        
        # Save report to file
        report_path = os.path.join(self.output_dir, 'analysis_report.txt')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_text)
        
        logger.info(f"Saved report: {report_path}")
        
        return report_text


def main():
    """Run the job market analysis."""
    try:
        # Initialize analyzer
        analyzer = JobMarketAnalyzer(csv_file='./data/final/jobs.csv')
        
        # Load data
        analyzer.load_data()
        
        # Generate reports and visualizations
        print(analyzer.generate_summary_report())
        
        # Create visualizations
        analyzer.visualize_top_skills(top_n=20)
        analyzer.visualize_top_locations(top_n=15)
        analyzer.visualize_employment_types()
        
        logger.info("Analysis complete! Check ./analysis/outputs/ for results.")
        
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        raise


if __name__ == "__main__":
    main()
