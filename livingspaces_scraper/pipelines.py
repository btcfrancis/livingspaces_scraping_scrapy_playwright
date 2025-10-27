# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
import re
import json
from datetime import datetime
import csv
import os


class DataCleaningPipeline:
    """Pipeline for cleaning and validating scraped data"""
    
    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        
        # Clean and validate SKU
        if adapter.get('sku'):
            adapter['sku'] = str(adapter['sku']).strip()
        
        # Clean product name
        if adapter.get('name'):
            adapter['name'] = self._clean_text(adapter['name'])
        
        # Clean price fields
        for price_field in ['price', 'original_price', 'sale_price']:
            if adapter.get(price_field):
                adapter[price_field] = self._clean_price(adapter[price_field])
        
        # Clean dimensions
        if adapter.get('dimensions'):
            adapter['dimensions'] = self._clean_dimensions(adapter['dimensions'])
        
        # Clean availability
        if adapter.get('availability'):
            adapter['availability'] = self._clean_availability(adapter['availability'])
        
        # Set default currency
        if not adapter.get('currency'):
            adapter['currency'] = 'USD'
        
        # Set scraping metadata
        adapter['scraped_at'] = datetime.now().isoformat()
        adapter['source'] = 'livingspaces.com'
        
        # Clean image URLs
        if adapter.get('image_urls'):
            adapter['image_urls'] = self._clean_image_urls(adapter['image_urls'])
        
        # Set main image
        if adapter.get('image_urls') and not adapter.get('main_image'):
            adapter['main_image'] = adapter['image_urls'][0] if adapter['image_urls'] else None
        
        return item
    
    def _clean_text(self, text):
        """Clean text by removing extra whitespace and special characters"""
        if not text:
            return None
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', str(text))
        # Remove extra whitespace
        text = ' '.join(text.split())
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\-.,()&]', '', text)
        
        return text.strip() if text.strip() else None
    
    def _clean_price(self, price):
        """Clean and extract numeric price value"""
        if not price:
            return None
        
        # Remove common price symbols and text
        cleaned = re.sub(r'[^\d.,]', '', str(price))
        cleaned = cleaned.replace(',', '')
        
        try:
            return float(cleaned)
        except (ValueError, TypeError):
            return None
    
    def _clean_dimensions(self, dimensions):
        """Clean dimension text"""
        if not dimensions:
            return None
        
        # Remove extra whitespace and normalize
        cleaned = ' '.join(str(dimensions).split())
        return cleaned if cleaned else None
    
    def _clean_availability(self, availability):
        """Clean availability status"""
        if not availability:
            return None
        
        cleaned = str(availability).strip().lower()
        if 'in stock' in cleaned or 'available' in cleaned:
            return 'In Stock'
        elif 'out of stock' in cleaned or 'unavailable' in cleaned:
            return 'Out of Stock'
        elif 'pre-order' in cleaned or 'coming soon' in cleaned:
            return 'Pre-Order'
        else:
            return cleaned.title()
    
    def _clean_image_urls(self, urls):
        """Clean and validate image URLs"""
        if not urls:
            return []
        
        cleaned_urls = []
        for url in urls:
            if url and isinstance(url, str):
                # Ensure URL is absolute
                if url.startswith('//'):
                    url = 'https:' + url
                elif url.startswith('/'):
                    url = 'https://www.livingspaces.com' + url
                
                cleaned_urls.append(url)
        
        return cleaned_urls


class CsvExportPipeline:
    """Pipeline for exporting data to CSV files"""
    
    def __init__(self):
        self.file = None
        self.writer = None
        self.fieldnames = None
    
    def open_spider(self, spider):
        # Create output directory if it doesn't exist
        os.makedirs('output', exist_ok=True)
        
        # Open CSV file
        self.file = open('output/livingspaces_products.csv', 'w', newline='', encoding='utf-8')
        
        # Define fieldnames based on the item structure
        self.fieldnames = [
            'sku', 'name', 'brand', 'category', 'subcategory',
            'price', 'original_price', 'sale_price', 'currency',
            'description', 'short_description',
            'dimensions', 'weight', 'color', 'material',
            'availability', 'in_stock', 'stock_quantity',
            'image_urls', 'main_image',
            'specifications', 'features',
            'meta_title', 'meta_description',
            'product_url', 'canonical_url',
            'rating', 'review_count',
            'warranty', 'shipping_info',
            'scraped_at', 'source',
            'collection', 'style', 'room_type', 'finish', 'assembly_required'
        ]
        
        self.writer = csv.DictWriter(self.file, fieldnames=self.fieldnames)
        self.writer.writeheader()
    
    def close_spider(self, spider):
        if self.file:
            self.file.close()
            spider.logger.info(f"Data exported to output/livingspaces_products.csv")
    
    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        
        # Convert item to dictionary
        row = {}
        for field in self.fieldnames:
            value = adapter.get(field)
            
            # Handle special cases
            if field == 'image_urls' and isinstance(value, list):
                row[field] = '; '.join(value) if value else ''
            elif field == 'specifications' and isinstance(value, dict):
                row[field] = json.dumps(value) if value else ''
            elif field == 'features' and isinstance(value, list):
                row[field] = '; '.join(value) if value else ''
            else:
                row[field] = str(value) if value is not None else ''
        
        # Write row to CSV
        self.writer.writerow(row)
        
        return item


class DuplicatesPipeline:
    """Pipeline to remove duplicate items based on SKU"""
    
    def __init__(self):
        self.seen_skus = set()
    
    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        sku = adapter.get('sku')
        
        if sku in self.seen_skus:
            spider.logger.warning(f"Duplicate item found: {sku}")
            raise DropItem(f"Duplicate item found: {sku}")
        else:
            self.seen_skus.add(sku)
            return item


class ValidationPipeline:
    """Pipeline to validate required fields"""
    
    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        
        # Check for required fields
        required_fields = ['sku', 'name', 'price']
        missing_fields = [field for field in required_fields if not adapter.get(field)]
        
        if missing_fields:
            spider.logger.warning(f"Item missing required fields: {missing_fields}")
            # Don't drop the item, just log the warning
        
        return item


class JsonExportPipeline:
    """Pipeline for exporting data to JSON files"""
    
    def __init__(self):
        self.items = []
    
    def process_item(self, item, spider):
        self.items.append(dict(item))
        return item
    
    def close_spider(self, spider):
        # Create output directory if it doesn't exist
        os.makedirs('output', exist_ok=True)
        
        # Export to JSON
        with open('output/livingspaces_products.json', 'w', encoding='utf-8') as f:
            json.dump(self.items, f, indent=2, ensure_ascii=False)
        
        spider.logger.info(f"Data exported to output/livingspaces_products.json")
