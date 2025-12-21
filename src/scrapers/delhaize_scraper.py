"""Delhaize supermarket scraper - FIXED."""

import time
import logging
from typing import List, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.common.keys import Keys

from .base_scraper import BaseScraper, Product

logger = logging.getLogger(__name__)


class DelhaizeScraper(BaseScraper):
    """Scraper for Delhaize.be - CORRECTED URL."""

    def __init__(self, headless: bool = True):
        super().__init__("delhaize", "https://www.delhaize.be", headless)
        self._init_driver()

    def _init_driver(self):
        """Initialize Selenium driver."""
        try:
            options = webdriver.SafariOptions()
            if self.headless:
                options.add_argument("--headless")
            self.driver = webdriver.Safari(options=options)
            logger.info("Delhaize scraper initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Safari driver: {e}")
            try:
                from selenium.webdriver.chrome.options import Options
                from selenium.webdriver.chrome.service import Service
                from webdriver_manager.chrome import ChromeDriverManager

                options = Options()
                if self.headless:
                    options.add_argument("--headless")
                options.add_argument("--no-sandbox")
                options.add_argument("--disable-dev-shm-usage")
                # Add user agent to avoid detection
                options.add_argument(
                    "user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                )

                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=options)
                logger.info("Delhaize scraper initialized with Chrome")
            except Exception as e2:
                logger.error(f"Failed to initialize Chrome driver: {e2}")
                self.driver = None

    def search_product(self, query: str, max_results: int = 5) -> List[Product]:
        """Search for products on Delhaize."""
        if not self.driver:
            logger.error("Driver not initialized")
            return []

        products = []
        try:
            # FIXED: Use correct search URL format
            # Based on web search, Delhaize uses /nl/shop/search
            search_url = f"{self.base_url}/nl/shop/search?searchTerm={query}"
            logger.info(f"Searching: {search_url}")

            self.driver.get(search_url)
            self._rate_limit(5.0)  # Wait longer for page to load

            wait = WebDriverWait(self.driver, 15)

            # Try multiple selectors for product cards
            selectors_to_try = [
                "[data-testid='product-tile']",
                ".product-tile",
                "article[data-product]",
                "[class*='ProductTile']",
                "[class*='product-tile']",
                "[class*='product-card']",
                ".product-item",
                "article",
                "div[data-product-id]",
            ]

            product_cards = []
            for selector in selectors_to_try:
                try:
                    elements = wait.until(
                        EC.presence_of_all_elements_located((By.CSS_SELECTOR, selector))
                    )
                    if elements and len(elements) > 0:
                        logger.info(f"Found {len(elements)} elements with selector: {selector}")
                        product_cards = elements
                        break
                except TimeoutException:
                    continue

            if not product_cards:
                # Last resort: get all articles
                product_cards = self.driver.find_elements(By.TAG_NAME, "article")
                logger.info(f"Fallback: Found {len(product_cards)} article elements")

            for i, card in enumerate(product_cards[:max_results]):
                try:
                    # Extract product name - try multiple selectors
                    name = None
                    name_selectors = [
                        "h2",
                        "h3",
                        "[data-testid='product-title']",
                        ".product-title",
                        "[class*='title']",
                    ]
                    for sel in name_selectors:
                        try:
                            name_elem = card.find_element(By.CSS_SELECTOR, sel)
                            name = name_elem.text.strip()
                            if name:
                                break
                        except:
                            continue

                    if not name:
                        name = f"Product {i+1}"

                    # Extract price - try multiple selectors
                    price = 0.0
                    price_selectors = [
                        "[data-testid='product-block-price']",
                        "[data-testid='price']",
                        ".price",
                        "[class*='price']",
                        "[class*='Price']",
                    ]

                    for sel in price_selectors:
                        try:
                            price_elem = card.find_element(By.CSS_SELECTOR, sel)
                            price_text = price_elem.text
                            if price_text:
                                price = self._parse_price(price_text)
                                if price > 0:
                                    break
                        except:
                            continue

                    # Extract unit price (optional)
                    unit_price = None
                    try:
                        unit_elem = card.find_element(
                            By.CSS_SELECTOR,
                            "[data-testid='product-block-price-per-unit'], .unit-price, [class*='unit']",
                        )
                        unit_price = unit_elem.text.strip()
                    except:
                        pass

                    # Extract URL
                    url = None
                    try:
                        link = card.find_element(By.TAG_NAME, "a")
                        url = link.get_attribute("href")
                        if url and not url.startswith("http"):
                            url = self.base_url + url
                    except:
                        pass

                    if name and price > 0:
                        products.append(
                            Product(
                                name=name,
                                price=price,
                                unit_price=unit_price,
                                url=url or f"{search_url}#{i}",
                                store=self.store_name,
                            )
                        )

                except Exception as e:
                    logger.warning(f"Error parsing product {i}: {e}")
                    continue

            logger.info(f"Found {len(products)} products for '{query}'")
            return products

        except Exception as e:
            logger.error(f"Error searching Delhaize for '{query}': {e}")
            import traceback

            traceback.print_exc()
            return []

    def get_product_price(self, product_url: str) -> Optional[Product]:
        """Get price for a specific product URL."""
        if not self.driver:
            return None

        try:
            self.driver.get(product_url)
            self._rate_limit(3.0)

            wait = WebDriverWait(self.driver, 15)

            # Get product title
            try:
                title = wait.until(EC.presence_of_element_located((By.TAG_NAME, "h1"))).text
            except TimeoutException:
                title = "Unknown Product"

            # Get price
            try:
                price_div = wait.until(
                    EC.presence_of_element_located(
                        (
                            By.CSS_SELECTOR,
                            "div[data-stellar='st-web-price'][data-testid='product-block-price'], "
                            ".product-price, [class*='price']",
                        )
                    )
                )
                try:
                    euros = price_div.find_element(By.CLASS_NAME, "sc-dqia0p-8").text
                    cents = price_div.find_element(By.TAG_NAME, "sup").text
                    price_text = f"{euros},{cents}"
                except:
                    price_text = price_div.text

                price = self._parse_price(price_text)
            except TimeoutException:
                price = 0.0

            # Get unit price
            unit_price = None
            try:
                unit_div = wait.until(
                    EC.presence_of_element_located(
                        (
                            By.CSS_SELECTOR,
                            "div[data-testid='product-block-price-per-unit'], .unit-price",
                        )
                    )
                )
                unit_price = unit_div.find_element(By.TAG_NAME, "span").text
            except:
                pass

            return Product(
                name=title,
                price=price,
                unit_price=unit_price,
                url=product_url,
                store=self.store_name,
            )

        except Exception as e:
            logger.error(f"Error getting price from {product_url}: {e}")
            return None

    def _parse_price(self, price_text: str) -> float:
        """Parse price string to float."""
        try:
            # Remove currency symbols and spaces
            price_text = price_text.replace("€", "").replace("EUR", "").strip()
            # Replace comma with dot for decimal
            price_text = price_text.replace(",", ".")
            # Remove any non-numeric characters except dot
            price_text = "".join(c for c in price_text if c.isdigit() or c == ".")
            return float(price_text) if price_text else 0.0
        except (ValueError, AttributeError):
            return 0.0
