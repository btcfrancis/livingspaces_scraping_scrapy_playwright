#!/usr/bin/env python3
"""
Basic test script for LivingSpaces scraper (without proxy functionality)
This script tests the core scraping functionality.
"""

import os
import sys
import subprocess
import time


def test_installation():
    """Test if core dependencies are properly installed."""
    print("Testing basic installation...")
    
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


def test_basic_scraper_run():
    """Test running the scraper with minimal settings."""
    print("\nTesting basic scraper execution...")
    
    # Create test output directory
    test_output_dir = "test_basic_output"
    os.makedirs(test_output_dir, exist_ok=True)
    
    # Run scraper with very limited settings for quick test
    cmd = [
        'scrapy', 'crawl', 'livingspaces',
        '-s', 'DOWNLOAD_DELAY=1',
        '-s', 'CONCURRENT_REQUESTS=1',
        '-s', 'CLOSESPIDER_ITEMCOUNT=2',  # Limit to 2 items for quick test
        '-s', f'FEEDS={{"{test_output_dir}/basic_test.csv": {{"format": "csv", "encoding": "utf8"}}}}',
        '-L', 'INFO'
    ]
    
    try:
        print("Running basic scraper test (limited to 2 items)...")
        print("This may take 1-2 minutes...")
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        
        if result.returncode == 0:
            print("✓ Basic scraper executed successfully")
            return True
        else:
            print(f"✗ Scraper failed with return code {result.returncode}")
            if result.stderr:
                print("STDERR:", result.stderr[-500:])  # Show last 500 chars
            return False
            
    except subprocess.TimeoutExpired:
        print("✗ Scraper timed out (3 minutes)")
        return False
    except Exception as e:
        print(f"✗ Error running scraper: {e}")
        return False


def test_output_creation():
    """Test if output files are created."""
    print("\nTesting output file creation...")
    
    test_output_dir = "test_basic_output"
    csv_file = f"{test_output_dir}/basic_test.csv"
    
    if not os.path.exists(csv_file):
        print("✗ CSV output file not found")
        return False
    
    print("✓ CSV output file created")
    
    # Check if file has content
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            content = f.read()
            if len(content.strip()) == 0:
                print("✗ CSV file is empty")
                return False
            
            lines = content.strip().split('\n')
            print(f"✓ CSV contains {len(lines)} lines")
            
            # Check for header
            if 'sku' in content and 'name' in content and 'price' in content:
                print("✓ CSV contains expected headers")
            else:
                print("✗ CSV missing expected headers")
                return False
                
    except Exception as e:
        print(f"✗ Error reading CSV file: {e}")
        return False
    
    return True


def cleanup_test_files():
    """Clean up test files."""
    print("\nCleaning up test files...")
    
    test_output_dir = "test_basic_output"
    if os.path.exists(test_output_dir):
        import shutil
        shutil.rmtree(test_output_dir)
        print("✓ Test files cleaned up")


def main():
    """Run basic tests."""
    print("LivingSpaces Scraper - Basic Test Suite")
    print("=" * 50)
    print("Testing core functionality without proxy features")
    print("=" * 50)
    
    tests = [
        ("Installation", test_installation),
        ("Spider Import", test_spider_import),
        ("Items Import", test_items_import),
        ("Basic Scraper Run", test_basic_scraper_run),
        ("Output Creation", test_output_creation),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        if test_func():
            passed += 1
        else:
            print(f"Test failed: {test_name}")
    
    print("\n" + "=" * 50)
    print(f"Basic Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("✓ All basic tests passed! The scraper is ready for basic use.")
        print("\nNext steps:")
        print("1. Run: python run_scraper.py --install")
        print("2. Run: python run_scraper.py")
    else:
        print("✗ Some tests failed. Please check the errors above.")
        print("\nTroubleshooting:")
        print("1. Make sure all dependencies are installed")
        print("2. Check your internet connection")
        print("3. Verify the target website is accessible")
    
    cleanup_test_files()
    
    return passed == total


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
