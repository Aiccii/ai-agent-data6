"""Carrefour supermarket scraper."""
import time
import logging
from typing import List, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from .base_scraper import BaseScraper, Product

logger = logging.getLogger(__name__)


class CarrefourScraper(BaseScraper):
    """Scraper for Carrefour.be."""
    
    def __init__(self, headless: bool = True):
        super().__init__("carrefour", "https://www.carrefour.be", headless)
        self._init_driver()
    
    def _init_driver(self):
        """Initialize Selenium driver."""
        try:
            options = webdriver.SafariOptions()
            if self.headless:
                options.add_argument("--headless")
            self.driver = webdriver.Safari(options=options)
            logger.info("Carrefour scraper initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Safari driver: {e}")
            # Fallback to Chrome
            try:
                from selenium.webdriver.chrome.options import Options
                from selenium.webdriver.chrome.service import Service
                from webdriver_manager.chrome import ChromeDriverManager
                
                options = Options()
                if self.headless:
                    options.add_argument("--headless")
                options.add_argument("--no-sandbox")
                options.add_argument("--disable-dev-shm-usage")
                
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=options)
                logger.info("Carrefour scraper initialized with Chrome")
            except Exception as e2:
                logger.error(f"Failed to initialize Chrome driver: {e2}")
                self.driver = None
    
    def search_product(self, query: str, max_results: int = 5) -> List[Product]:
        """Search for products on Carrefour."""
        if not self.driver:
            logger.error("Driver not initialized")
            return []
        
        products = []
        try:
            # Navigate to search page
            search_url = f"{self.base_url}/fr/search?q={query.replace(' ', '+')}"
            self.driver.get(search_url)
            self._rate_limit(2.0)
            
            wait = WebDriverWait(self.driver, 10)
            
            # Find product cards (Carrefour-specific selectors)
            try:
                product_cards = wait.until(
                    EC.presence_of_all_elements_located(
                        (By.CSS_SELECTOR,
                         "[data-testid='product-card'], .product-card, "
                         ".product-item, article[data-product]")
                    )
                )
            except TimeoutException:
                product_cards = self.driver.find_elements(
                    By.CSS_SELECTOR,
                    ".product-tile, [class*='product']"
                )
            
            for i, card in enumerate(product_cards[:max_results]):
                try:
                    # Extract product name
                    try:
                        name_elem = card.find_element(
                            By.CSS_SELECTOR,
                            "h2, h3, [data-testid='product-title'], .product-title"
                        )
                        name = name_elem.text.strip()
                    except NoSuchElementException:
                        name = f"Product {i+1}"
                    
                    # Extract price
                    try:
                        price_elem = card.find_element(
                            By.CSS_SELECTOR,
                            "[data-testid='price'], .price, [class*='price']"
                        )
                        price_text = price_elem.text
                        price = self._parse_price(price_text)
                    except NoSuchElementException:
                        price = 0.0
                    
                    # Extract unit price
                    unit_price = None
                    try:
                        unit_elem = card.find_element(
                            By.CSS_SELECTOR,
                            ".unit-price, [class*='unit-price']"
                        )
                        unit_price = unit_elem.text.strip()
                    except NoSuchElementException:
                        pass
                    
                    # Extract URL
                    try:
                        link = card.find_element(By.TAG_NAME, "a")
                        url = link.get_attribute("href")
                        if url and not url.startswith("http"):
                            url = self.base_url + url
                    except NoSuchElementException:
                        url = None
                    
                    if name and price > 0:
                        products.append(Product(
                            name=name,
                            price=price,
                            unit_price=unit_price,
                            url=url or f"{search_url}#{i}",
                            store=self.store_name
                        ))
                
                except Exception as e:
                    logger.warning(f"Error parsing product {i}: {e}")
                    continue
            
            logger.info(f"Found {len(products)} products for '{query}'")
            return products
            
        except Exception as e:
            logger.error(f"Error searching Carrefour for '{query}': {e}")
            return []
    
    def get_product_price(self, product_url: str) -> Optional[Product]:
        """Get price for a specific product URL."""
        if not self.driver:
            return None
        
        try:
            self.driver.get(product_url)
            self._rate_limit(2.0)
            
            wait = WebDriverWait(self.driver, 10)
            
            # Get product title
            try:
                title = wait.until(
                    EC.presence_of_element_located((By.TAG_NAME, "h1"))
                ).text
            except TimeoutException:
                title = "Unknown Product"
            
            # Get price
            try:
                price_elem = wait.until(
                    EC.presence_of_element_located(
                        (By.CSS_SELECTOR, "[data-testid='price'], .price, [class*='price']")
                    )
                )
                price_text = price_elem.text
                price = self._parse_price(price_text)
            except TimeoutException:
                price = 0.0
            
            # Get unit price
            unit_price = None
            try:
                unit_elem = wait.until(
                    EC.presence_of_element_located(
                        (By.CSS_SELECTOR, ".unit-price, [class*='unit-price']")
                    )
                )
                unit_price = unit_elem.text.strip()
            except:
                pass
            
            return Product(
                name=title,
                price=price,
                unit_price=unit_price,
                url=product_url,
                store=self.store_name
            )
            
        except Exception as e:
            logger.error(f"Error getting price from {product_url}: {e}")
            return None
    
    def _parse_price(self, price_text: str) -> float:
        """Parse price string to float."""
        try:
            price_text = str(price_text).replace("€", "").replace("EUR", "").strip()
            price_text = price_text.replace(",", ".")
            price_text = "".join(c for c in price_text if c.isdigit() or c == ".")
            return float(price_text)
        except (ValueError, AttributeError):
            return 0.0


