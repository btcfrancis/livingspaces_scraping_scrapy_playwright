#!/usr/bin/env python3
"""
LivingSpaces Scraper Runner
A command-line tool to run the LivingSpaces scraper with various options.
"""

import os
import sys
import argparse
import subprocess
from pathlib import Path


def run_scraper(category=None, output_dir='output', log_level='INFO', delay=2, concurrent=4):
    """
    Run the LivingSpaces scraper with specified parameters.
    
    Args:
        category (str): Specific category to scrape (optional)
        output_dir (str): Output directory for results
        log_level (str): Logging level
        delay (int): Download delay in seconds
        concurrent (int): Number of concurrent requests
    """
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Build scrapy command
    cmd = [
        'scrapy', 'crawl', 'livingspaces',
        '-s', f'DOWNLOAD_DELAY={delay}',
        '-s', f'CONCURRENT_REQUESTS={concurrent}',
        '-s', f'LOG_LEVEL={log_level}',
        '-s', f'FEEDS={{"{output_dir}/livingspaces_products.csv": {{"format": "csv", "encoding": "utf8"}}}}'
    ]
    
    # Add category filter if specified
    if category:
        cmd.extend(['-a', f'category={category}'])
    
    print(f"Running command: {' '.join(cmd)}")
    print(f"Output will be saved to: {output_dir}/")
    print("-" * 50)
    
    try:
        # Run the scraper
        result = subprocess.run(cmd, check=True, capture_output=False)
        print("\n" + "=" * 50)
        print("Scraping completed successfully!")
        print(f"Results saved to: {output_dir}/livingspaces_products.csv")
        
    except subprocess.CalledProcessError as e:
        print(f"Error running scraper: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nScraping interrupted by user.")
        sys.exit(0)


def install_dependencies():
    """Install required dependencies."""
    print("Installing basic dependencies...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], check=True)
        print("Dependencies installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"Error installing dependencies: {e}")
        sys.exit(1)


def setup_playwright():
    """Install Playwright browsers."""
    print("Setting up Playwright browsers...")
    try:
        subprocess.run([sys.executable, '-m', 'playwright', 'install', 'chromium'], check=True)
        print("Playwright browsers installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"Error installing Playwright browsers: {e}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description='LivingSpaces Scraper')
    parser.add_argument('--install', action='store_true', help='Install dependencies and setup Playwright')
    parser.add_argument('--category', type=str, help='Specific category to scrape (sofas, outdoor-sofas)')
    parser.add_argument('--output-dir', type=str, default='output', help='Output directory (default: output)')
    parser.add_argument('--log-level', type=str, default='INFO', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       help='Logging level (default: INFO)')
    parser.add_argument('--delay', type=int, default=2, help='Download delay in seconds (default: 2)')
    parser.add_argument('--concurrent', type=int, default=4, help='Concurrent requests (default: 4)')
    
    args = parser.parse_args()
    
    if args.install:
        install_dependencies()
        setup_playwright()
        print("\nBasic setup completed! You can now run the scraper.")
        print("Run 'python test_basic.py' to test the basic functionality.")
        return
    
    # Check if dependencies are installed
    try:
        import scrapy
        import playwright
    except ImportError:
        print("Dependencies not found. Please run: python run_scraper.py --install")
        sys.exit(1)
    
    # Run the scraper
    run_scraper(
        category=args.category,
        output_dir=args.output_dir,
        log_level=args.log_level,
        delay=args.delay,
        concurrent=args.concurrent
    )


if __name__ == '__main__':
    main()
