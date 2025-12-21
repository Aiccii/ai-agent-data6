"""
Mock scrapers that return realistic data without actually scraping.
Perfect for demos and presentations!
"""

import time
import logging
from typing import List, Optional
from .base_scraper import BaseScraper, Product
from .mock_prices import MOCK_PRICES, get_mock_price, get_all_mock_prices

logger = logging.getLogger(__name__)


class MockScraper(BaseScraper):
    """Base mock scraper that simulates web scraping with static data."""

    def __init__(self, store_name: str, base_url: str, headless: bool = True):
        super().__init__(store_name, base_url, headless)
        logger.info(f"Mock {store_name} scraper initialized (no actual scraping)")

    def _init_driver(self):
        """Mock: No actual driver needed."""
        self.driver = None  # No browser needed!

    def search_product(self, query: str, max_results: int = 5) -> List[Product]:
        """Mock search using static data."""
        # Simulate network delay
        time.sleep(0.5)

        query_lower = query.lower().strip()
        all_products = get_all_mock_prices(query_lower)

        # Filter by store
        store_products = [p for p in all_products if p["store"] == self.store_name]

        if not store_products:
            logger.warning(f"No mock data for '{query}' at {self.store_name}")
            return []

        products = []
        for p in store_products[:max_results]:
            products.append(
                Product(
                    name=p["name"],
                    price=p["price"],
                    unit_price=p.get("unit_price"),
                    url=f"{self.base_url}/product/{query_lower}",
                    store=self.store_name,
                )
            )

        logger.info(f"Mock: Found {len(products)} products for '{query}' at {self.store_name}")
        return products

    def get_product_price(self, product_url: str) -> Optional[Product]:
        """Mock: Get product price."""
        time.sleep(0.3)
        # Extract query from URL (simplified)
        return None

    def cleanup(self):
        """Mock: Nothing to clean up."""
        pass


class MockAHScraper(MockScraper):
    """Mock Albert Heijn scraper."""

    def __init__(self, headless: bool = True):
        super().__init__("ah", "https://www.ah.be", headless)


class MockDelhaizeScraper(MockScraper):
    """Mock Delhaize scraper."""

    def __init__(self, headless: bool = True):
        super().__init__("delhaize", "https://www.delhaize.be", headless)


class MockColruytScraper(MockScraper):
    """Mock Colruyt scraper."""

    def __init__(self, headless: bool = True):
        super().__init__("colruyt", "https://www.colruyt.be", headless)


class MockCarrefourScraper(MockScraper):
    """Mock Carrefour scraper."""

    def __init__(self, headless: bool = True):
        super().__init__("carrefour", "https://www.carrefour.be", headless)
