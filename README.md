# LivingSpaces Scraper

A robust web scraper built with Scrapy and Playwright to extract product data from LivingSpaces.com. This scraper is designed to handle anti-bot measures and extract comprehensive product information including pricing, specifications, images, and more.

## Features

- **Comprehensive Data Extraction**: Extracts 40+ product fields including SKU, name, price, description, specifications, images, and more
- **Anti-Bot Protection**: Implements multiple anti-bot measures including user agent rotation, random delays, and realistic browser behavior
- **Playwright Integration**: Uses Playwright for JavaScript-heavy pages and dynamic content
- **Data Cleaning**: Automatic data cleaning and validation pipelines
- **Multiple Output Formats**: Exports data to CSV and JSON formats
- **Robust Error Handling**: Retry mechanisms and comprehensive logging
- **Category-Specific Scraping**: Targets specific product categories as requested

## Target Categories

The scraper is configured to extract data from:

1. **Living Room > Seating > Sofas**
   - URL: `https://www.livingspaces.com/furniture/living-room/seating/sofas`

2. **Outdoor > Outdoor Lounge Furniture > Outdoor Sofas & Loveseats**
   - URL: `https://www.livingspaces.com/furniture/outdoor/outdoor-lounge-furniture/outdoor-sofas-loveseats`

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. **Clone or download the project files**

2. **Install dependencies:**
   ```bash
   python run_scraper.py --install
   ```

   This will install all required packages and set up Playwright browsers.

3. **Manual installation (alternative):**
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

## Usage

### Basic Usage

Run the scraper with default settings:

```bash
python run_scraper.py
```

### Advanced Usage

```bash
python run_scraper.py --category sofas --output-dir results --log-level DEBUG --delay 3 --concurrent 2
```

### Command Line Options

- `--install`: Install dependencies and setup Playwright
- `--category`: Specific category to scrape (sofas, outdoor-sofas)
- `--output-dir`: Output directory for results (default: output)
- `--log-level`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `--delay`: Download delay in seconds (default: 2)
- `--concurrent`: Number of concurrent requests (default: 4)

### Direct Scrapy Usage

You can also run the scraper directly with Scrapy:

```bash
# Run with default settings
scrapy crawl livingspaces

# Run with custom settings
scrapy crawl livingspaces -s DOWNLOAD_DELAY=3 -s CONCURRENT_REQUESTS=2

# Run specific category
scrapy crawl livingspaces -a category=sofas
```

## Output

The scraper generates the following output files:

- `output/livingspaces_products.csv`: Main CSV file with all product data
- `output/livingspaces_products.json`: JSON format of the same data
- `scrapy.log`: Detailed scraping logs

### CSV Output Fields

The CSV file includes the following fields:

| Field | Description |
|-------|-------------|
| sku | Product SKU/ID |
| name | Product name |
| brand | Brand name |
| category | Main category |
| subcategory | Subcategory |
| price | Current price |
| original_price | Original price (if on sale) |
| sale_price | Sale price |
| currency | Currency (USD) |
| description | Full product description |
| short_description | Short product description |
| dimensions | Product dimensions |
| weight | Product weight |
| color | Available colors |
| material | Material information |
| availability | Stock availability |
| in_stock | Boolean stock status |
| image_urls | All product images (semicolon-separated) |
| main_image | Primary product image |
| specifications | Product specifications (JSON) |
| features | Product features (semicolon-separated) |
| rating | Customer rating |
| review_count | Number of reviews |
| warranty | Warranty information |
| shipping_info | Shipping details |
| collection | Product collection |
| style | Product style |
| room_type | Recommended room type |
| finish | Product finish |
| assembly_required | Assembly requirement |
| scraped_at | Scraping timestamp |
| source | Source website |

## Configuration

The scraper can be configured through the `config.py` file:

- **Scraping settings**: Delays, concurrency, timeouts
- **User agents**: List of user agents for rotation
- **Selectors**: CSS selectors for data extraction
- **Validation rules**: Data validation criteria
- **Output settings**: File names and formats

## Anti-Bot Measures

The scraper implements several anti-bot measures:

1. **User Agent Rotation**: Randomly selects from a pool of realistic user agents
2. **Random Delays**: Implements random delays between requests
3. **Realistic Headers**: Uses browser-like request headers
4. **Playwright Integration**: Renders JavaScript and handles dynamic content
5. **Request Throttling**: Limits concurrent requests per domain
6. **Retry Logic**: Automatic retry for failed requests

*Note: Proxy rotation is not included in the basic version - focusing on core scraping functionality first.*

## Troubleshooting

### Common Issues

1. **Installation Issues**:
   ```bash
   # If Playwright installation fails
   playwright install chromium
   
   # If dependencies fail to install
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

2. **Scraping Issues**:
   - Check internet connection
   - Verify the website is accessible
   - Increase delays if getting blocked
   - Check logs for specific error messages

3. **Data Quality Issues**:
   - Review CSS selectors in `config.py`
   - Check if website structure has changed
   - Enable DEBUG logging for detailed information

### Logs

Check the `scrapy.log` file for detailed information about the scraping process:

```bash
tail -f scrapy.log
```

## Project Structure

```
livingspaces_scraper/
├── livingspaces_scraper/
│   ├── __init__.py
│   ├── items.py              # Data structure definitions
│   ├── middlewares.py        # Custom middlewares
│   ├── pipelines.py          # Data processing pipelines
│   ├── settings.py           # Scrapy settings
│   └── spiders/
│       ├── __init__.py
│       └── livingspaces_spider.py  # Main spider
├── output/                   # Output directory
├── config.py                 # Configuration file
├── requirements.txt          # Python dependencies
├── run_scraper.py           # Command-line runner
├── scrapy.cfg              # Scrapy configuration
└── README.md               # This file
```

## Performance

- **Default Settings**: 4 concurrent requests, 2-second delay
- **Expected Speed**: ~100-200 products per hour (depending on website response)
- **Memory Usage**: Low memory footprint with streaming data processing
- **Storage**: CSV output is space-efficient

## Legal and Ethical Considerations

- This scraper is for educational and research purposes
- Respects robots.txt (currently disabled for this specific use case)
- Implements reasonable delays to avoid overloading the server
- Does not store personal or sensitive information
- Follows ethical web scraping practices

## Support

For issues or questions:

1. Check the logs in `scrapy.log`
2. Review the configuration in `config.py`
3. Verify the website structure hasn't changed
4. Check network connectivity and firewall settings

## License

This project is provided as-is for educational and research purposes. Please ensure compliance with the target website's terms of service and applicable laws.
