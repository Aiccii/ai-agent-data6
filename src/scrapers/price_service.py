"""Price service for aggregating prices from multiple Belgian supermarkets."""
import json
import logging
from typing import Dict, List, Optional
from functools import lru_cache


from .mock_scrapers import MockAHScraper as AlbertHeijnScraper
from .mock_scrapers import MockDelhaizeScraper as DelhaizeScraper
from .base_scraper import BaseScraper, Product
from .delhaize_scraper import DelhaizeScraper
from .ah_scraper import AlbertHeijnScraper
from .colruyt_scraper import ColruytScraper
from .carrefour_scraper import CarrefourScraper

USE_MOCK = True  # Set to False for real scraping

if USE_MOCK:
    from .mock_scrapers import MockAHScraper as AlbertHeijnScraper
    from .mock_scrapers import MockDelhaizeScraper as DelhaizeScraper

try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    redis = None


logger = logging.getLogger(__name__)


class PriceService:
    """Service for getting ingredient prices from Belgian supermarkets."""
    
    # Ingredient mapping: English -> Dutch/French variants
    INGREDIENT_MAPPING = {
        "chicken breast": ["kipfilet", "poulet filet", "chicken filet", "kip borst"],
        "ground beef": ["gehakt", "bœuf haché", "rundsgehakt"],
        "salmon": ["zalm", "saumon"],
        "pasta": ["pasta", "deegwaren"],
        "rice": ["rijst", "riz"],
        "tomato": ["tomaat", "tomate"],
        "onion": ["ui", "oignon"],
        "garlic": ["knoflook", "ail"],
        "lettuce": ["sla", "laitue"],
        "bread": ["brood", "pain"],
        "cheese": ["kaas", "fromage"],
        "milk": ["melk", "lait"],
        "eggs": ["eieren", "œufs"],
        "butter": ["boter", "beurre"],
        "olive oil": ["olijfolie", "huile d'olive"],
        "potato": ["aardappel", "pomme de terre", "aardappelen"],
        "carrot": ["wortel", "carotte"],
        "broccoli": ["broccoli"],
        "bell pepper": ["paprika", "poivron"],
        "chicken": ["kip", "poulet"],
        "beef": ["rundvlees", "bœuf"],
        "pork": ["varkensvlees", "porc"],
    }
    
    def __init__(self, cache_url: Optional[str] = None, enabled_stores: Optional[List[str]] = None):
        """
        Initialize PriceService.
        
        Args:
            cache_url: Redis URL for caching (e.g., "redis://localhost:6379")
            enabled_stores: List of store names to enable (None = all)
        """
        self.cache = None
        if cache_url and REDIS_AVAILABLE:
            try:
                self.cache = redis.from_url(cache_url, decode_responses=True)
                self.cache.ping()  # Test connection
                logger.info("Redis cache connected")
            except Exception as e:
                logger.warning(f"Redis not available, caching disabled: {e}")
                self.cache = None
        
        # Initialize scrapers
        self.scrapers: Dict[str, BaseScraper] = {}
        enabled_stores = enabled_stores or ["delhaize", "colruyt", "ah", "carrefour"]
        
        if "delhaize" in enabled_stores:
            self.scrapers["delhaize"] = DelhaizeScraper()
        if "colruyt" in enabled_stores:
            self.scrapers["colruyt"] = ColruytScraper()
        if "ah" in enabled_stores:
            self.scrapers["ah"] = AlbertHeijnScraper()
        if "carrefour" in enabled_stores:
            self.scrapers["carrefour"] = CarrefourScraper()
        
        logger.info(f"PriceService initialized with {len(self.scrapers)} stores")
    
    def normalize_ingredient(self, ingredient: str) -> str:
        """Normalize ingredient name for search."""
        ingredient_lower = ingredient.lower().strip()
        
        # Check mapping
        for eng_name, variants in self.INGREDIENT_MAPPING.items():
            if ingredient_lower == eng_name or ingredient_lower in variants:
                return variants[0] if variants else ingredient_lower
        
        return ingredient_lower
    
    def get_price(self, ingredient: str, store: Optional[str] = None, 
                  use_cache: bool = True) -> Dict:
        """
        Get price for an ingredient from store(s).
        
        Args:
            ingredient: Ingredient name
            store: Specific store name (None = search all stores)
            use_cache: Whether to use cached results
            
        Returns:
            Dictionary with price information
        """
        normalized = self.normalize_ingredient(ingredient)
        
        # Check cache
        cache_key = f"price:{normalized}:{store or 'all'}"
        if use_cache and self.cache:
            try:
                cached = self.cache.get(cache_key)
                if cached:
                    logger.debug(f"Cache hit for {ingredient}")
                    return json.loads(cached)
            except Exception as e:
                logger.warning(f"Cache read error: {e}")
        
        # Search for prices
        if store:
            if store not in self.scrapers:
                logger.warning(f"Store {store} not available")
                return {"error": f"Store {store} not available", "ingredient": ingredient}
            
            prices = self._scrape_store(normalized, store)
        else:
            prices = self._scrape_all_stores(normalized)
        
        # Cache result (24 hours)
        if use_cache and self.cache and prices.get("best_price"):
            try:
                self.cache.setex(cache_key, 86400, json.dumps(prices))
            except Exception as e:
                logger.warning(f"Cache write error: {e}")
        
        return prices
    
    def _scrape_store(self, ingredient: str, store: str) -> Dict:
        """Scrape price from a specific store."""
        scraper = self.scrapers.get(store)
        if not scraper:
            return {"error": f"Store {store} not available"}
        
        try:
            products = scraper.search_product(ingredient, max_results=3)
            if not products:
                return {
                    "ingredient": ingredient,
                    "store": store,
                    "error": "No products found"
                }
            
            # Get best price (lowest)
            best = min(products, key=lambda p: p.price)
            
            return {
                "ingredient": ingredient,
                "store": store,
                "price": best.price,
                "unit_price": best.unit_price,
                "product_name": best.name,
                "url": best.url,
                "all_options": [p.to_dict() for p in products]
            }
        except Exception as e:
            logger.error(f"Error scraping {store} for {ingredient}: {e}")
            return {
                "ingredient": ingredient,
                "store": store,
                "error": str(e)
            }
    
    def _scrape_all_stores(self, ingredient: str) -> Dict:
        """Scrape prices from all available stores."""
        all_prices = {}
        best_price = None
        best_store = None
        
        for store_name, scraper in self.scrapers.items():
            try:
                result = self._scrape_store(ingredient, store_name)
                if "error" not in result and "price" in result:
                    all_prices[store_name] = result
                    
                    # Track best price
                    if best_price is None or result["price"] < best_price:
                        best_price = result["price"]
                        best_store = store_name
            except Exception as e:
                logger.error(f"Error scraping {store_name}: {e}")
                all_prices[store_name] = {"error": str(e)}
        
        return {
            "ingredient": ingredient,
            "prices_by_store": all_prices,
            "best_price": {
                "store": best_store,
                "price": best_price,
                "details": all_prices.get(best_store) if best_store else None
            } if best_price else None
        }
    
    def calculate_recipe_cost(self, recipe: Dict, store: Optional[str] = None) -> float:
        """
        Calculate total cost of a recipe from ingredient prices.
        
        Args:
            recipe: Recipe dictionary with 'ingredients' list
            store: Specific store to use (None = use best price from any store)
            
        Returns:
            Total cost in euros
        """
        total = 0.0
        ingredients = recipe.get("ingredients", [])
        
        if not ingredients:
            # Fallback to static cost if available
            return recipe.get("cost", 0.0)
        
        for ingredient in ingredients:
            # Extract quantity if present (e.g., "500g chicken breast")
            ingredient_name = ingredient
            quantity = 1.0
            
            # Simple quantity extraction (can be improved)
            parts = ingredient.split()
            if len(parts) > 1:
                try:
                    # Try to parse quantity from first part
                    qty_str = parts[0].lower()
                    if "kg" in qty_str:
                        quantity = float(qty_str.replace("kg", "")) * 1000
                    elif "g" in qty_str:
                        quantity = float(qty_str.replace("g", ""))
                    elif "l" in qty_str:
                        quantity = float(qty_str.replace("l", "")) * 1000
                    elif "ml" in qty_str:
                        quantity = float(qty_str.replace("ml", ""))
                    else:
                        quantity = float(parts[0])
                    ingredient_name = " ".join(parts[1:])
                except (ValueError, IndexError):
                    ingredient_name = ingredient
            
            # Get price
            price_info = self.get_price(ingredient_name, store)
            
            if store:
                # Use specific store price
                price = price_info.get("price", 0.0)
            else:
                # Use best price
                best = price_info.get("best_price", {})
                price = best.get("price", 0.0) if best else price_info.get("price", 0.0)
            
            if price > 0:
                # Assume price is per unit (kg, liter, etc.)
                # For simplicity, use price as-is (can be improved with unit conversion)
                total += price * (quantity / 1000) if quantity > 1 else price
            else:
                # Fallback: estimate based on ingredient type
                estimated = self._estimate_price(ingredient_name)
                total += estimated
        
        return round(total, 2)
    
    def _estimate_price(self, ingredient: str) -> float:
        """Estimate price for ingredient when scraping fails."""
        # Rough estimates in euros (can be improved)
        estimates = {
            "chicken": 8.0,
            "beef": 12.0,
            "pork": 7.0,
            "salmon": 15.0,
            "pasta": 1.5,
            "rice": 2.0,
            "vegetable": 2.0,
            "cheese": 5.0,
            "bread": 2.0,
        }
        
        ingredient_lower = ingredient.lower()
        for key, price in estimates.items():
            if key in ingredient_lower:
                return price
        
        return 3.0  # Default estimate
    
    def get_shopping_list_prices(self, ingredients: List[str], 
                                 store: Optional[str] = None) -> Dict:
        """
        Get prices for a shopping list of ingredients.
        
        Args:
            ingredients: List of ingredient names
            store: Specific store (None = compare all stores)
            
        Returns:
            Dictionary with shopping list and prices
        """
        shopping_lists = {}
        
        if store:
            # Single store
            items = []
            total = 0.0
            for ingredient in ingredients:
                price_info = self.get_price(ingredient, store)
                price = price_info.get("price", 0.0)
                items.append({
                    "item": ingredient,
                    "price": price,
                    "unit_price": price_info.get("unit_price", "N/A"),
                    "product_name": price_info.get("product_name", ingredient)
                })
                total += price
            shopping_lists[store] = {
                "items": items,
                "total": round(total, 2)
            }
        else:
            # All stores
            for store_name in self.scrapers.keys():
                items = []
                total = 0.0
                for ingredient in ingredients:
                    price_info = self.get_price(ingredient, store_name)
                    price = price_info.get("price", 0.0)
                    items.append({
                        "item": ingredient,
                        "price": price,
                        "unit_price": price_info.get("unit_price", "N/A"),
                        "product_name": price_info.get("product_name", ingredient)
                    })
                    total += price
                shopping_lists[store_name] = {
                    "items": items,
                    "total": round(total, 2)
                }
            
            # Find best store (lowest total)
            best_store = min(shopping_lists.items(), key=lambda x: x[1]["total"])
            shopping_lists["best_store"] = best_store[0]
            shopping_lists["best_total"] = best_store[1]["total"]
        
        return shopping_lists
    
    def cleanup(self):
        """Clean up all scrapers."""
        for scraper in self.scrapers.values():
            try:
                scraper.cleanup()
            except Exception as e:
                logger.warning(f"Error cleaning up scraper: {e}")


