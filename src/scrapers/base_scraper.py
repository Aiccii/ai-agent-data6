"""Base scraper interface for Belgian supermarket scrapers."""
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
import time
import logging

logger = logging.getLogger(__name__)


class Product:
    """Represents a product with price information."""
    def __init__(self, name: str, price: float, unit_price: Optional[str] = None, 
                 url: Optional[str] = None, store: Optional[str] = None):
        self.name = name
        self.price = price
        self.unit_price = unit_price
        self.url = url
        self.store = store
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "name": self.name,
            "price": self.price,
            "unit_price": self.unit_price,
            "url": self.url,
            "store": self.store
        }


class BaseScraper(ABC):
    """Base class for all supermarket scrapers."""
    
    def __init__(self, store_name: str, base_url: str, headless: bool = True):
        self.store_name = store_name
        self.base_url = base_url
        self.headless = headless
        self.driver = None
    
    @abstractmethod
    def search_product(self, query: str, max_results: int = 5) -> List[Product]:
        """
        Search for products by query string.
        
        Args:
            query: Product name or search term
            max_results: Maximum number of results to return
            
        Returns:
            List of Product objects
        """
        pass
    
    @abstractmethod
    def get_product_price(self, product_url: str) -> Optional[Product]:
        """
        Get price information for a specific product URL.
        
        Args:
            product_url: URL of the product page
            
        Returns:
            Product object or None if failed
        """
        pass
    
    def normalize_ingredient(self, ingredient: str) -> str:
        """
        Normalize ingredient name for search.
        Override in subclasses for store-specific normalization.
        """
        return ingredient.lower().strip()
    
    def _rate_limit(self, delay: float = 1.0):
        """Add delay to respect rate limits."""
        time.sleep(delay)
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - cleanup."""
        self.cleanup()
    
    def cleanup(self):
        """Clean up resources (close browser, etc.)."""
        if self.driver:
            try:
                self.driver.quit()
            except Exception as e:
                logger.warning(f"Error closing driver: {e}")
            self.driver = None


