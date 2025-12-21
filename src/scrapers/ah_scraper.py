"""Albert Heijn supermarket scraper - FIXED."""

import time
import json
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


class AlbertHeijnScraper(BaseScraper):
    """Scraper for Albert Heijn (AH.be) - FIXED."""

    def __init__(self, headless: bool = True):
        super().__init__("ah", "https://www.ah.be", headless)
        self._init_driver()

    def _init_driver(self):
        """Initialize Selenium driver."""
        try:
            options = webdriver.SafariOptions()
            if self.headless:
                options.add_argument("--headless")
            self.driver = webdriver.Safari(options=options)
            logger.info("Albert Heijn scraper initialized")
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
                # Add user agent
                options.add_argument(
                    "user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
                )

                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=options)
                logger.info("Albert Heijn scraper initialized with Chrome")
            except Exception as e2:
                logger.error(f"Failed to initialize Chrome driver: {e2}")
                self.driver = None

    def search_product(self, query: str, max_results: int = 5) -> List[Product]:
        """Search for products on Albert Heijn."""
        if not self.driver:
            logger.error("Driver not initialized")
            return []

        products = []
        try:
            # FIXED: Correct search URL
            search_url = f"{self.base_url}/zoeken?query={query.replace(' ', '+')}"
            logger.info(f"Searching AH: {search_url}")

            self.driver.get(search_url)
            self._rate_limit(5.0)  # Wait longer for results to load

            wait = WebDriverWait(self.driver, 15)

            # Try multiple selectors to find product cards
            selectors_to_try = [
                "[data-testid='product-card']",
                ".product-card",
                "article[data-product]",
                "[class*='ProductCard']",
                "[class*='product-card']",
                "article",
                "div[data-testhook='product-card']",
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
                logger.warning("No product cards found with any selector")
                # Debug: save page source
                logger.info(f"Page title: {self.driver.title}")
                logger.info(f"Current URL: {self.driver.current_url}")
                return []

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
                        "[class*='Title']",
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
                        logger.warning(f"Could not find name for product {i}")
                        name = f"Product {i+1}"

                    # Extract price - try multiple strategies
                    price = 0.0

                    # Strategy 1: JSON-LD
                    try:
                        script_tag = card.find_element(
                            By.XPATH, ".//script[@type='application/ld+json']"
                        )
                        data = json.loads(script_tag.get_attribute("innerHTML"))
                        offers = data.get("offers", {})
                        if isinstance(offers, dict):
                            price_str = str(offers.get("price", "0"))
                            price = self._parse_price(price_str)
                            logger.info(f"Found price via JSON-LD: €{price}")
                    except:
                        pass

                    # Strategy 2: Price element with multiple selectors
                    if price == 0:
                        price_selectors = [
                            "[data-testid='price-amount']",
                            ".price-amount",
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
                                        logger.info(f"Found price via {sel}: €{price}")
                                        break
                            except:
                                continue

                    # Strategy 3: Look for euro symbol and numbers
                    if price == 0:
                        try:
                            card_text = card.text
                            import re

                            # Look for patterns like "€5.99" or "5,99"
                            price_matches = re.findall(r"€?\s*(\d+[,\.]\d{2})", card_text)
                            if price_matches:
                                price = self._parse_price(price_matches[0])
                                logger.info(f"Found price via regex: €{price}")
                        except:
                            pass

                    # Extract unit price (optional)
                    unit_price = None
                    unit_selectors = [
                        "[data-testid='unit-price']",
                        ".unit-price",
                        "[class*='unitPrice']",
                        "[class*='unit']",
                    ]

                    for sel in unit_selectors:
                        try:
                            unit_elem = card.find_element(By.CSS_SELECTOR, sel)
                            unit_price = unit_elem.text.strip()
                            if unit_price:
                                break
                        except:
                            continue

                    # Get URL
                    url = None
                    try:
                        link = card.find_element(By.TAG_NAME, "a")
                        url = link.get_attribute("href")
                        if url and not url.startswith("http"):
                            url = self.base_url + url
                    except:
                        pass

                    if name and price > 0:
                        logger.info(f"Product {i+1}: {name} - EUR{price}")
                        products.append(
                            Product(
                                name=name,
                                price=price,
                                unit_price=unit_price,
                                url=url or f"{search_url}#{i}",
                                store=self.store_name,
                            )
                        )
                    else:
                        logger.warning(f"Product {i+1}: name='{name}', price={price} (skipped)")

                except Exception as e:
                    logger.warning(f"Error parsing product {i}: {e}")
                    continue

            logger.info(f"Successfully found {len(products)} products for '{query}'")
            return products

        except Exception as e:
            logger.error(f"Error searching Albert Heijn for '{query}': {e}")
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
            title = "Unknown Product"
            title_selectors = ["h1", "[data-testid='product-title']", ".product-title"]

            for selector in title_selectors:
                try:
                    title_elem = wait.until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                    )
                    title = title_elem.text.strip()
                    if title:
                        break
                except:
                    continue

            # Get price from JSON-LD
            price = 0.0
            unit_price = None

            try:
                script_tag = wait.until(
                    EC.presence_of_element_located(
                        (By.XPATH, "//script[@type='application/ld+json']")
                    )
                )
                data = json.loads(script_tag.get_attribute("innerHTML"))
                offers = data.get("offers", {})
                if isinstance(offers, dict):
                    price_str = str(offers.get("price", "0"))
                    price = self._parse_price(price_str)
            except:
                # Fallback to price element
                try:
                    price_elem = wait.until(
                        EC.presence_of_element_located(
                            (
                                By.CSS_SELECTOR,
                                "[data-testid='price-amount'], .price, [class*='price']",
                            )
                        )
                    )
                    price_text = price_elem.text
                    price = self._parse_price(price_text)
                except:
                    pass

            # Get unit price
            try:
                unit_elem = self.driver.find_element(
                    By.CSS_SELECTOR, "[data-testid='unit-price'], .unit-price, [class*='unit']"
                )
                unit_price = unit_elem.text.strip()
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
            if not price_text:
                return 0.0

            price_text = str(price_text).replace("€", "").replace("EUR", "").strip()
            price_text = price_text.replace(",", ".")
            price_text = "".join(c for c in price_text if c.isdigit() or c == ".")
            return float(price_text) if price_text else 0.0
        except (ValueError, AttributeError):
            return 0.0
