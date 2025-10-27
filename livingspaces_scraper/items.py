# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy
from itemloaders.processors import TakeFirst, MapCompose, Join
from w3lib.html import remove_tags


def clean_price(value):
    """Clean and extract numeric price value"""
    if not value:
        return None
    
    # Remove common price symbols and text
    import re
    cleaned = re.sub(r'[^\d.,]', '', str(value))
    cleaned = cleaned.replace(',', '')
    
    try:
        return float(cleaned)
    except (ValueError, TypeError):
        return None


def clean_text(value):
    """Clean text by removing extra whitespace and HTML tags"""
    if not value:
        return None
    
    # Remove HTML tags and clean whitespace
    cleaned = remove_tags(str(value)).strip()
    return cleaned if cleaned else None


def clean_dimensions(value):
    """Clean dimension text"""
    if not value:
        return None
    
    # Remove extra whitespace and normalize
    cleaned = ' '.join(str(value).split())
    return cleaned if cleaned else None


def clean_availability(value):
    """Clean availability status"""
    if not value:
        return None
    
    cleaned = str(value).strip().lower()
    if 'in stock' in cleaned or 'available' in cleaned:
        return 'In Stock'
    elif 'out of stock' in cleaned or 'unavailable' in cleaned:
        return 'Out of Stock'
    elif 'pre-order' in cleaned or 'coming soon' in cleaned:
        return 'Pre-Order'
    else:
        return cleaned.title()


class ProductItem(scrapy.Item):
    """Item for storing product information"""
    
    # Basic product information
    sku = scrapy.Field(
        output_processor=TakeFirst()
    )
    name = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    brand = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    category = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    subcategory = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    
    # Pricing information
    price = scrapy.Field(
        input_processor=MapCompose(clean_price),
        output_processor=TakeFirst()
    )
    original_price = scrapy.Field(
        input_processor=MapCompose(clean_price),
        output_processor=TakeFirst()
    )
    sale_price = scrapy.Field(
        input_processor=MapCompose(clean_price),
        output_processor=TakeFirst()
    )
    currency = scrapy.Field(
        output_processor=TakeFirst()
    )
    
    # Product details
    description = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=Join(' ')
    )
    short_description = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    
    # Physical attributes
    dimensions = scrapy.Field(
        input_processor=MapCompose(clean_dimensions),
        output_processor=TakeFirst()
    )
    weight = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    color = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    material = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    
    # Availability and inventory
    availability = scrapy.Field(
        input_processor=MapCompose(clean_availability),
        output_processor=TakeFirst()
    )
    in_stock = scrapy.Field(
        output_processor=TakeFirst()
    )
    stock_quantity = scrapy.Field(
        output_processor=TakeFirst()
    )
    
    # Images and media
    image_urls = scrapy.Field()
    main_image = scrapy.Field(
        output_processor=TakeFirst()
    )
    
    # Product specifications
    specifications = scrapy.Field()
    features = scrapy.Field()
    
    # SEO and metadata
    meta_title = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    meta_description = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    
    # URLs and identifiers
    product_url = scrapy.Field(
        output_processor=TakeFirst()
    )
    canonical_url = scrapy.Field(
        output_processor=TakeFirst()
    )
    
    # Review and rating information
    rating = scrapy.Field(
        output_processor=TakeFirst()
    )
    review_count = scrapy.Field(
        output_processor=TakeFirst()
    )
    
    # Additional product information
    warranty = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    shipping_info = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    
    # Scraping metadata
    scraped_at = scrapy.Field()
    source = scrapy.Field()
    
    # Custom fields for LivingSpaces specific data
    collection = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    style = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    room_type = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    finish = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    assembly_required = scrapy.Field(
        output_processor=TakeFirst()
    )
