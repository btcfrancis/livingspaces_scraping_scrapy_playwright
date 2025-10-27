import scrapy
from scrapy_playwright.page import PageMethod
from scrapy.http import Request
from urllib.parse import urljoin, urlparse
import re
import json
from datetime import datetime
from ..items import ProductItem


class LivingspacesSpider(scrapy.Spider):
    name = 'livingspaces'
    allowed_domains = ['livingspaces.com']
    start_urls = ['https://www.livingspaces.com']
    
    # Category URLs to scrape
    category_urls = [
        {
            'url': 'https://www.livingspaces.com/furniture/living-room/seating/sofas',
            'category': 'Living Room',
            'subcategory': 'Seating',
            'product_type': 'Sofas'
        },
        {
            'url': 'https://www.livingspaces.com/furniture/outdoor/outdoor-lounge-furniture/outdoor-sofas-loveseats',
            'category': 'Outdoor',
            'subcategory': 'Outdoor Lounge Furniture',
            'product_type': 'Outdoor Sofas & Loveseats'
        }
    ]
    
    custom_settings = {
        'DOWNLOAD_DELAY': 3,
        'RANDOMIZE_DOWNLOAD_DELAY': 0.5,
        'CONCURRENT_REQUESTS': 4,
        'CONCURRENT_REQUESTS_PER_DOMAIN': 2,
    }
    
    def start_requests(self):
        """Start requests for each category"""
        for category_info in self.category_urls:
            yield Request(
                url=category_info['url'],
                callback=self.parse_category,
                meta={
                    'playwright': True,
                    'playwright_page_methods': [
                        PageMethod('wait_for_load_state', 'networkidle'),
                        PageMethod('wait_for_selector', '[data-testid="product-tile"]', timeout=10000),
                    ],
                    'category_info': category_info
                }
            )
    
    def parse_category(self, response):
        """Parse category page to extract product links"""
        category_info = response.meta['category_info']
        
        # Extract product links from the category page
        product_links = response.css('a[href*="/product/"]::attr(href)').getall()
        
        # Also look for product links in different selectors
        product_links.extend(response.css('a[data-testid="product-tile"]::attr(href)').getall())
        product_links.extend(response.css('.product-tile a::attr(href)').getall())
        product_links.extend(response.css('[data-testid="product-link"]::attr(href)').getall())
        
        # Clean and deduplicate links
        product_links = list(set([urljoin(response.url, link) for link in product_links if link]))
        
        self.logger.info(f"Found {len(product_links)} products in {category_info['category']} > {category_info['subcategory']}")
        
        # Follow each product link
        for product_url in product_links:
            yield Request(
                url=product_url,
                callback=self.parse_product,
                meta={
                    'playwright': True,
                    'playwright_page_methods': [
                        PageMethod('wait_for_load_state', 'networkidle'),
                        PageMethod('wait_for_selector', 'h1, [data-testid="product-title"]', timeout=10000),
                    ],
                    'category_info': category_info
                }
            )
        
        # Check for pagination
        next_page = response.css('a[aria-label="Next page"]::attr(href)').get()
        if next_page:
            next_page_url = urljoin(response.url, next_page)
            yield Request(
                url=next_page_url,
                callback=self.parse_category,
                meta={
                    'playwright': True,
                    'playwright_page_methods': [
                        PageMethod('wait_for_load_state', 'networkidle'),
                        PageMethod('wait_for_selector', '[data-testid="product-tile"]', timeout=10000),
                    ],
                    'category_info': category_info
                }
            )
    
    def parse_product(self, response):
        """Parse individual product page"""
        category_info = response.meta['category_info']
        
        # Initialize item
        item = ProductItem()
        
        # Basic product information
        item['sku'] = self._extract_sku(response)
        item['name'] = self._extract_name(response)
        item['brand'] = self._extract_brand(response)
        item['category'] = category_info['category']
        item['subcategory'] = category_info['subcategory']
        
        # Pricing information
        item['price'] = self._extract_price(response)
        item['original_price'] = self._extract_original_price(response)
        item['sale_price'] = self._extract_sale_price(response)
        item['currency'] = 'USD'
        
        # Product details
        item['description'] = self._extract_description(response)
        item['short_description'] = self._extract_short_description(response)
        
        # Physical attributes
        item['dimensions'] = self._extract_dimensions(response)
        item['weight'] = self._extract_weight(response)
        item['color'] = self._extract_color(response)
        item['material'] = self._extract_material(response)
        
        # Availability
        item['availability'] = self._extract_availability(response)
        item['in_stock'] = self._extract_in_stock(response)
        
        # Images
        item['image_urls'] = self._extract_images(response)
        item['main_image'] = self._extract_main_image(response)
        
        # Specifications and features
        item['specifications'] = self._extract_specifications(response)
        item['features'] = self._extract_features(response)
        
        # SEO metadata
        item['meta_title'] = response.css('title::text').get()
        item['meta_description'] = response.css('meta[name="description"]::attr(content)').get()
        
        # URLs
        item['product_url'] = response.url
        item['canonical_url'] = response.css('link[rel="canonical"]::attr(href)').get()
        
        # Reviews and ratings
        item['rating'] = self._extract_rating(response)
        item['review_count'] = self._extract_review_count(response)
        
        # Additional information
        item['warranty'] = self._extract_warranty(response)
        item['shipping_info'] = self._extract_shipping_info(response)
        
        # LivingSpaces specific fields
        item['collection'] = self._extract_collection(response)
        item['style'] = self._extract_style(response)
        item['room_type'] = self._extract_room_type(response)
        item['finish'] = self._extract_finish(response)
        item['assembly_required'] = self._extract_assembly_required(response)
        
        # Scraping metadata
        item['scraped_at'] = datetime.now().isoformat()
        item['source'] = 'livingspaces.com'
        
        yield item
    
    def _extract_sku(self, response):
        """Extract product SKU"""
        # Try multiple selectors for SKU
        sku_selectors = [
            '[data-testid="product-sku"]',
            '.product-sku',
            '.sku',
            '[data-testid="sku"]',
            '.product-code',
            '.item-number'
        ]
        
        for selector in sku_selectors:
            sku = response.css(f'{selector}::text').get()
            if sku:
                return sku.strip()
        
        # Try to extract from URL or other sources
        url_parts = response.url.split('/')
        if 'product' in url_parts:
            product_index = url_parts.index('product')
            if product_index + 1 < len(url_parts):
                return url_parts[product_index + 1]
        
        return None
    
    def _extract_name(self, response):
        """Extract product name"""
        name_selectors = [
            'h1::text',
            '[data-testid="product-title"]::text',
            '.product-title::text',
            '.product-name::text',
            'h1.product-name::text',
            '.product-details h1::text'
        ]
        
        for selector in name_selectors:
            name = response.css(selector).get()
            if name:
                return name.strip()
        
        return None
    
    def _extract_brand(self, response):
        """Extract product brand"""
        brand_selectors = [
            '[data-testid="product-brand"]',
            '.product-brand',
            '.brand',
            '.manufacturer',
            '.product-manufacturer'
        ]
        
        for selector in brand_selectors:
            brand = response.css(f'{selector}::text').get()
            if brand:
                return brand.strip()
        
        return None
    
    def _extract_price(self, response):
        """Extract current price"""
        price_selectors = [
            '[data-testid="price-current"]',
            '.price-current',
            '.current-price',
            '.price',
            '.product-price',
            '[data-testid="product-price"]'
        ]
        
        for selector in price_selectors:
            price = response.css(f'{selector}::text').get()
            if price:
                return self._clean_price(price)
        
        return None
    
    def _extract_original_price(self, response):
        """Extract original price"""
        original_price_selectors = [
            '[data-testid="price-original"]',
            '.price-original',
            '.original-price',
            '.was-price',
            '.list-price'
        ]
        
        for selector in original_price_selectors:
            price = response.css(f'{selector}::text').get()
            if price:
                return self._clean_price(price)
        
        return None
    
    def _extract_sale_price(self, response):
        """Extract sale price"""
        sale_price_selectors = [
            '[data-testid="price-sale"]',
            '.price-sale',
            '.sale-price',
            '.now-price'
        ]
        
        for selector in sale_price_selectors:
            price = response.css(f'{selector}::text').get()
            if price:
                return self._clean_price(price)
        
        return None
    
    def _extract_description(self, response):
        """Extract product description"""
        description_selectors = [
            '[data-testid="product-description"]',
            '.product-description',
            '.description',
            '.product-details .description',
            '.product-info .description'
        ]
        
        for selector in description_selectors:
            description = response.css(f'{selector}').get()
            if description:
                return self._clean_text(description)
        
        return None
    
    def _extract_short_description(self, response):
        """Extract short description"""
        short_desc_selectors = [
            '[data-testid="product-short-description"]',
            '.product-short-description',
            '.short-description',
            '.product-summary'
        ]
        
        for selector in short_desc_selectors:
            desc = response.css(f'{selector}::text').get()
            if desc:
                return desc.strip()
        
        return None
    
    def _extract_dimensions(self, response):
        """Extract product dimensions"""
        dimension_selectors = [
            '[data-testid="dimensions"]',
            '.dimensions',
            '.product-dimensions',
            '.size',
            '.measurements'
        ]
        
        for selector in dimension_selectors:
            dimensions = response.css(f'{selector}::text').get()
            if dimensions:
                return dimensions.strip()
        
        return None
    
    def _extract_weight(self, response):
        """Extract product weight"""
        weight_selectors = [
            '[data-testid="weight"]',
            '.weight',
            '.product-weight'
        ]
        
        for selector in weight_selectors:
            weight = response.css(f'{selector}::text').get()
            if weight:
                return weight.strip()
        
        return None
    
    def _extract_color(self, response):
        """Extract product color"""
        color_selectors = [
            '[data-testid="color"]',
            '.color',
            '.product-color',
            '.color-option'
        ]
        
        for selector in color_selectors:
            color = response.css(f'{selector}::text').get()
            if color:
                return color.strip()
        
        return None
    
    def _extract_material(self, response):
        """Extract product material"""
        material_selectors = [
            '[data-testid="material"]',
            '.material',
            '.product-material',
            '.fabric',
            '.construction'
        ]
        
        for selector in material_selectors:
            material = response.css(f'{selector}::text').get()
            if material:
                return material.strip()
        
        return None
    
    def _extract_availability(self, response):
        """Extract availability status"""
        availability_selectors = [
            '[data-testid="availability"]',
            '.availability',
            '.stock-status',
            '.inventory-status'
        ]
        
        for selector in availability_selectors:
            availability = response.css(f'{selector}::text').get()
            if availability:
                return availability.strip()
        
        return None
    
    def _extract_in_stock(self, response):
        """Extract in-stock status"""
        stock_indicators = [
            '[data-testid="in-stock"]',
            '.in-stock',
            '.stock-available'
        ]
        
        for selector in stock_indicators:
            if response.css(selector).get():
                return True
        
        return False
    
    def _extract_images(self, response):
        """Extract product images"""
        image_selectors = [
            '[data-testid="product-image"] img::attr(src)',
            '.product-image img::attr(src)',
            '.product-gallery img::attr(src)',
            '.product-photos img::attr(src)',
            '.gallery img::attr(src)'
        ]
        
        images = []
        for selector in image_selectors:
            images.extend(response.css(selector).getall())
        
        # Clean and make URLs absolute
        cleaned_images = []
        for img in images:
            if img:
                if img.startswith('//'):
                    img = 'https:' + img
                elif img.startswith('/'):
                    img = 'https://www.livingspaces.com' + img
                cleaned_images.append(img)
        
        return list(set(cleaned_images))  # Remove duplicates
    
    def _extract_main_image(self, response):
        """Extract main product image"""
        main_image_selectors = [
            '[data-testid="main-image"] img::attr(src)',
            '.main-image img::attr(src)',
            '.hero-image img::attr(src)',
            '.product-hero img::attr(src)'
        ]
        
        for selector in main_image_selectors:
            img = response.css(selector).get()
            if img:
                if img.startswith('//'):
                    img = 'https:' + img
                elif img.startswith('/'):
                    img = 'https://www.livingspaces.com' + img
                return img
        
        # Fallback to first image from image list
        images = self._extract_images(response)
        return images[0] if images else None
    
    def _extract_specifications(self, response):
        """Extract product specifications"""
        spec_selectors = [
            '[data-testid="specifications"]',
            '.specifications',
            '.product-specs',
            '.specs-table'
        ]
        
        for selector in spec_selectors:
            specs = response.css(selector)
            if specs:
                spec_dict = {}
                spec_rows = specs.css('tr, .spec-row')
                for row in spec_rows:
                    key = row.css('td:first-child, .spec-key::text').get()
                    value = row.css('td:last-child, .spec-value::text').get()
                    if key and value:
                        spec_dict[key.strip()] = value.strip()
                return spec_dict
        
        return {}
    
    def _extract_features(self, response):
        """Extract product features"""
        feature_selectors = [
            '[data-testid="features"] li',
            '.features li',
            '.product-features li',
            '.feature-list li'
        ]
        
        features = []
        for selector in feature_selectors:
            features.extend(response.css(f'{selector}::text').getall())
        
        return [f.strip() for f in features if f.strip()]
    
    def _extract_rating(self, response):
        """Extract product rating"""
        rating_selectors = [
            '[data-testid="rating"]',
            '.rating',
            '.product-rating',
            '.stars'
        ]
        
        for selector in rating_selectors:
            rating = response.css(f'{selector}::text').get()
            if rating:
                try:
                    return float(rating.strip())
                except ValueError:
                    pass
        
        return None
    
    def _extract_review_count(self, response):
        """Extract review count"""
        review_count_selectors = [
            '[data-testid="review-count"]',
            '.review-count',
            '.reviews-count',
            '.num-reviews'
        ]
        
        for selector in review_count_selectors:
            count = response.css(f'{selector}::text').get()
            if count:
                try:
                    return int(re.sub(r'[^\d]', '', count))
                except ValueError:
                    pass
        
        return None
    
    def _extract_warranty(self, response):
        """Extract warranty information"""
        warranty_selectors = [
            '[data-testid="warranty"]',
            '.warranty',
            '.product-warranty'
        ]
        
        for selector in warranty_selectors:
            warranty = response.css(f'{selector}::text').get()
            if warranty:
                return warranty.strip()
        
        return None
    
    def _extract_shipping_info(self, response):
        """Extract shipping information"""
        shipping_selectors = [
            '[data-testid="shipping"]',
            '.shipping',
            '.shipping-info',
            '.delivery-info'
        ]
        
        for selector in shipping_selectors:
            shipping = response.css(f'{selector}::text').get()
            if shipping:
                return shipping.strip()
        
        return None
    
    def _extract_collection(self, response):
        """Extract product collection"""
        collection_selectors = [
            '[data-testid="collection"]',
            '.collection',
            '.product-collection'
        ]
        
        for selector in collection_selectors:
            collection = response.css(f'{selector}::text').get()
            if collection:
                return collection.strip()
        
        return None
    
    def _extract_style(self, response):
        """Extract product style"""
        style_selectors = [
            '[data-testid="style"]',
            '.style',
            '.product-style'
        ]
        
        for selector in style_selectors:
            style = response.css(f'{selector}::text').get()
            if style:
                return style.strip()
        
        return None
    
    def _extract_room_type(self, response):
        """Extract room type"""
        room_selectors = [
            '[data-testid="room-type"]',
            '.room-type',
            '.product-room'
        ]
        
        for selector in room_selectors:
            room = response.css(f'{selector}::text').get()
            if room:
                return room.strip()
        
        return None
    
    def _extract_finish(self, response):
        """Extract product finish"""
        finish_selectors = [
            '[data-testid="finish"]',
            '.finish',
            '.product-finish'
        ]
        
        for selector in finish_selectors:
            finish = response.css(f'{selector}::text').get()
            if finish:
                return finish.strip()
        
        return None
    
    def _extract_assembly_required(self, response):
        """Extract assembly required status"""
        assembly_selectors = [
            '[data-testid="assembly-required"]',
            '.assembly-required',
            '.assembly-info'
        ]
        
        for selector in assembly_selectors:
            assembly = response.css(f'{selector}::text').get()
            if assembly:
                return 'assembly required' in assembly.lower()
        
        return None
    
    def _clean_price(self, price_text):
        """Clean price text and extract numeric value"""
        if not price_text:
            return None
        
        # Remove common price symbols and text
        cleaned = re.sub(r'[^\d.,]', '', str(price_text))
        cleaned = cleaned.replace(',', '')
        
        try:
            return float(cleaned)
        except (ValueError, TypeError):
            return None
    
    def _clean_text(self, text):
        """Clean text by removing HTML tags and extra whitespace"""
        if not text:
            return None
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', str(text))
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        return text.strip() if text.strip() else None
