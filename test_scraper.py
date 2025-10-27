#!/usr/bin/env python3
"""
Test script for LivingSpaces scraper
This script tests the scraper functionality and data extraction.
"""

import os
import sys
import json
import csv
from pathlib import Path
import subprocess
import time


def test_installation():
    """Test if all dependencies are properly installed."""
    print("Testing installation...")
    
    try:
        import scrapy
        print("✓ Scrapy installed")
    except ImportError:
        print("✗ Scrapy not installed")
        return False
    
    try:
        import playwright
        print("✓ Playwright installed")
    except ImportError:
        print("✗ Playwright not installed")
        return False
    
    try:
        from scrapy_playwright.page import PageMethod
        print("✓ Scrapy-Playwright installed")
    except ImportError:
        print("✗ Scrapy-Playwright not installed")
        return False
    
    return True


def test_scraper_run():
    """Test running the scraper with a small sample."""
    print("\nTesting scraper execution...")
    
    # Create test output directory
    test_output_dir = "test_output"
    os.makedirs(test_output_dir, exist_ok=True)
    
    # Run scraper with limited settings
    cmd = [
        'scrapy', 'crawl', 'livingspaces',
        '-s', 'DOWNLOAD_DELAY=1',
        '-s', 'CONCURRENT_REQUESTS=1',
        '-s', 'CLOSESPIDER_ITEMCOUNT=5',  # Limit to 5 items for testing
        '-s', f'FEEDS={{"{test_output_dir}/test_products.csv": {{"format": "csv", "encoding": "utf8"}}}}',
        '-L', 'INFO'
    ]
    
    try:
        print("Running scraper (limited to 5 items)...")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0:
            print("✓ Scraper executed successfully")
            return True
        else:
            print(f"✗ Scraper failed with return code {result.returncode}")
            print("STDOUT:", result.stdout)
            print("STDERR:", result.stderr)
            return False
            
    except subprocess.TimeoutExpired:
        print("✗ Scraper timed out")
        return False
    except Exception as e:
        print(f"✗ Error running scraper: {e}")
        return False


def test_output_files():
    """Test if output files are created and contain valid data."""
    print("\nTesting output files...")
    
    test_output_dir = "test_output"
    csv_file = f"{test_output_dir}/test_products.csv"
    
    if not os.path.exists(csv_file):
        print("✗ CSV output file not found")
        return False
    
    print("✓ CSV output file created")
    
    # Check CSV content
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            
            if not rows:
                print("✗ CSV file is empty")
                return False
            
            print(f"✓ CSV contains {len(rows)} rows")
            
            # Check required fields
            required_fields = ['sku', 'name', 'price']
            for field in required_fields:
                if field not in reader.fieldnames:
                    print(f"✗ Required field '{field}' missing from CSV")
                    return False
            
            print("✓ All required fields present")
            
            # Check data quality
            valid_rows = 0
            for row in rows:
                if row.get('sku') and row.get('name') and row.get('price'):
                    valid_rows += 1
            
            if valid_rows == 0:
                print("✗ No valid data rows found")
                return False
            
            print(f"✓ {valid_rows} valid data rows found")
            
    except Exception as e:
        print(f"✗ Error reading CSV file: {e}")
        return False
    
    return True


def test_spider_import():
    """Test if the spider can be imported correctly."""
    print("\nTesting spider import...")
    
    try:
        from livingspaces_scraper.spiders.livingspaces_spider import LivingspacesSpider
        spider = LivingspacesSpider()
        print("✓ Spider imported successfully")
        print(f"✓ Spider name: {spider.name}")
        print(f"✓ Allowed domains: {spider.allowed_domains}")
        print(f"✓ Start URLs: {len(spider.start_urls)}")
        print(f"✓ Category URLs: {len(spider.category_urls)}")
        return True
    except Exception as e:
        print(f"✗ Error importing spider: {e}")
        return False


def test_items_import():
    """Test if items can be imported correctly."""
    print("\nTesting items import...")
    
    try:
        from livingspaces_scraper.items import ProductItem
        item = ProductItem()
        print("✓ ProductItem imported successfully")
        print(f"✓ Item fields: {len(item.fields)}")
        return True
    except Exception as e:
        print(f"✗ Error importing items: {e}")
        return False


def cleanup_test_files():
    """Clean up test files."""
    print("\nCleaning up test files...")
    
    test_output_dir = "test_output"
    if os.path.exists(test_output_dir):
        import shutil
        shutil.rmtree(test_output_dir)
        print("✓ Test files cleaned up")


def main():
    """Run all tests."""
    print("LivingSpaces Scraper Test Suite")
    print("=" * 40)
    
    tests = [
        ("Installation", test_installation),
        ("Spider Import", test_spider_import),
        ("Items Import", test_items_import),
        ("Scraper Execution", test_scraper_run),
        ("Output Files", test_output_files),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        if test_func():
            passed += 1
        else:
            print(f"Test failed: {test_name}")
    
    print("\n" + "=" * 40)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("✓ All tests passed! The scraper is ready to use.")
    else:
        print("✗ Some tests failed. Please check the errors above.")
    
    cleanup_test_files()
    
    return passed == total


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
