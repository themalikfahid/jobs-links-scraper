#!/usr/bin/env python
"""
Setup script for Job Scraper project.
Validates environment and helps with initial configuration.
"""

import os
import sys
import subprocess
import platform
from pathlib import Path


def check_python_version():
    """Check if Python version is 3.8 or higher."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ is required")
        print(f"   Current version: {sys.version}")
        return False
    print(f"✅ Python version {sys.version_info.major}.{sys.version_info.minor} OK")
    return True


def check_chrome_installed():
    """Check if Chrome/Chromium is installed."""
    system = platform.system()
    
    if system == 'Windows':
        paths = [
            r'C:\Program Files\Google\Chrome\Application\chrome.exe',
            r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
        ]
    elif system == 'Darwin':  # macOS
        paths = [
            '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
        ]
    else:  # Linux
        paths = ['/usr/bin/chromium', '/usr/bin/chromium-browser']
    
    for path in paths:
        if os.path.exists(path):
            print("✅ Chrome/Chromium found")
            return True
    
    print("⚠️  Chrome/Chromium not found in default locations")
    print("   Please install Chrome or set CHROME_PATH environment variable")
    return False


def check_chromedriver():
    """Check if ChromeDriver is available."""
    try:
        result = subprocess.run(['chromedriver', '--version'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ ChromeDriver found: {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        pass
    
    print("⚠️  ChromeDriver not found or not in PATH")
    print("   Download from: https://chromedriver.chromium.org/")
    return False


def check_pip_packages():
    """Check if pip can install packages."""
    try:
        import pip
        print("✅ pip is available")
        return True
    except ImportError:
        print("❌ pip not found")
        return False


def create_directories():
    """Ensure all required directories exist."""
    dirs = [
        'data/raw',
        'data/final',
        'analysis/outputs',
        'logs',
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    print(f"✅ Created {len(dirs)} required directories")


def check_requirements_file():
    """Check if requirements.txt exists."""
    if os.path.exists('requirements.txt'):
        print("✅ requirements.txt found")
        return True
    else:
        print("❌ requirements.txt not found")
        return False


def main():
    """Run all checks."""
    print("\n" + "="*50)
    print("Job Scraper - Environment Setup Check")
    print("="*50 + "\n")
    
    checks = [
        ("Python Version", check_python_version),
        ("Chrome/Chromium", check_chrome_installed),
        ("ChromeDriver", check_chromedriver),
        ("pip", check_pip_packages),
        ("Requirements File", check_requirements_file),
    ]
    
    passed = 0
    for check_name, check_func in checks:
        try:
            if check_func():
                passed += 1
        except Exception as e:
            print(f"❌ {check_name}: {e}")
    
    # Create directories
    try:
        create_directories()
    except Exception as e:
        print(f"❌ Failed to create directories: {e}")
    
    print("\n" + "="*50)
    print(f"Setup Check Complete: {passed}/{len(checks)} critical checks passed")
    print("="*50)
    
    if passed == len(checks):
        print("\n✅ Environment is ready!")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Configure job board URL in selenium/job_link_extractor.py")
        print("3. Run Selenium extractor: python selenium/job_link_extractor.py")
        print("4. Run Scrapy spider: cd scrapy_project && scrapy crawl job_details")
        print("5. Run analysis: python analysis/job_market_analysis.py")
    else:
        print("\n⚠️  Please resolve the issues above before proceeding")
        print("\nFor detailed setup instructions, see README.md")
    
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
