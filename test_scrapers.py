#!/usr/bin/env python3
"""
Quick test script for scrapers.
Run this to test if scrapers are working correctly.

Usage:
    python test_scrapers.py
    python test_scrapers.py --store delhaize
    python test_scrapers.py --ingredient "kipfilet"
"""

import sys
import argparse
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from scrapers.price_service import PriceService
from scrapers.delhaize_scraper import DelhaizeScraper
from scrapers.ah_scraper import AlbertHeijnScraper
from scrapers.colruyt_scraper import ColruytScraper
from scrapers.carrefour_scraper import CarrefourScraper

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_single_scraper(scraper_class, store_name, query="kipfilet"):
    """Test a single scraper."""
    print(f"\n{'='*60}")
    print(f"Testing {store_name.upper()} scraper")
    print(f"{'='*60}")
    
    try:
        scraper = scraper_class(headless=True)
        print(f"✓ Scraper initialized")
        
        print(f"\nSearching for: '{query}'...")
        products = scraper.search_product(query, max_results=3)
        
        if products:
            print(f"\n✓ Found {len(products)} products:")
            for i, product in enumerate(products, 1):
                print(f"\n  {i}. {product.name}")
                print(f"     Price: €{product.price:.2f}")
                if product.unit_price:
                    print(f"     Unit: {product.unit_price}")
                if product.url:
                    print(f"     URL: {product.url}")
        else:
            print(f"\n✗ No products found")
        
        scraper.cleanup()
        return len(products) > 0
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_price_service(ingredient="chicken breast", store=None):
    """Test PriceService."""
    print(f"\n{'='*60}")
    print(f"Testing PriceService")
    print(f"{'='*60}")
    
    try:
        # Only enable one store for testing to avoid too many browsers
        enabled_stores = [store] if store else ["delhaize"]
        price_service = PriceService(enabled_stores=enabled_stores)
        print(f"✓ PriceService initialized with stores: {enabled_stores}")
        
        print(f"\nGetting price for: '{ingredient}'...")
        result = price_service.get_price(ingredient, store=store)
        
        if "error" in result:
            print(f"\n✗ Error: {result['error']}")
            return False
        
        if store:
            # Single store result
            print(f"\n✓ Price found:")
            print(f"  Store: {result.get('store', 'N/A')}")
            print(f"  Product: {result.get('product_name', 'N/A')}")
            print(f"  Price: €{result.get('price', 0):.2f}")
            if result.get('unit_price'):
                print(f"  Unit: {result.get('unit_price')}")
        else:
            # Multi-store result
            best = result.get("best_price")
            if best:
                print(f"\n✓ Best price found:")
                print(f"  Store: {best.get('store', 'N/A')}")
                print(f"  Price: €{best.get('price', 0):.2f}")
            
            print(f"\n  All stores:")
            for store_name, store_result in result.get("prices_by_store", {}).items():
                if "error" not in store_result:
                    print(f"    {store_name}: €{store_result.get('price', 0):.2f}")
                else:
                    print(f"    {store_name}: Error - {store_result.get('error')}")
        
        price_service.cleanup()
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_recipe_cost():
    """Test recipe cost calculation."""
    print(f"\n{'='*60}")
    print(f"Testing Recipe Cost Calculation")
    print(f"{'='*60}")
    
    recipe = {
        "name": "Chicken Salad",
        "ingredients": ["chicken breast", "lettuce", "tomato", "olive oil"]
    }
    
    try:
        price_service = PriceService(enabled_stores=["delhaize"])
        print(f"✓ PriceService initialized")
        
        print(f"\nCalculating cost for recipe: {recipe['name']}")
        print(f"Ingredients: {', '.join(recipe['ingredients'])}")
        
        cost = price_service.calculate_recipe_cost(recipe)
        print(f"\n✓ Total recipe cost: €{cost:.2f}")
        
        price_service.cleanup()
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    parser = argparse.ArgumentParser(description="Test scrapers")
    parser.add_argument("--store", choices=["delhaize", "ah", "colruyt", "carrefour"],
                       help="Test specific store")
    parser.add_argument("--ingredient", default="kipfilet",
                       help="Ingredient to search for")
    parser.add_argument("--test", choices=["scraper", "price", "recipe", "all"],
                       default="all", help="What to test")
    
    args = parser.parse_args()
    
    print("\n" + "="*60)
    print("SCRAPER TEST SUITE")
    print("="*60)
    
    results = []
    
    if args.test in ["scraper", "all"]:
        if args.store:
            # Test specific scraper
            scrapers = {
                "delhaize": DelhaizeScraper,
                "ah": AlbertHeijnScraper,
                "colruyt": ColruytScraper,
                "carrefour": CarrefourScraper
            }
            if args.store in scrapers:
                results.append(test_single_scraper(
                    scrapers[args.store], 
                    args.store, 
                    args.ingredient
                ))
        else:
            # Test all scrapers
            print("\n⚠️  Testing all scrapers will open multiple browsers.")
            print("   This may take a while. Use --store to test one at a time.\n")
            
            for store_name, scraper_class in [
                ("delhaize", DelhaizeScraper),
                ("ah", AlbertHeijnScraper),
                ("colruyt", ColruytScraper),
                ("carrefour", CarrefourScraper)
            ]:
                results.append(test_single_scraper(
                    scraper_class, 
                    store_name, 
                    args.ingredient
                ))
    
    if args.test in ["price", "all"]:
        results.append(test_price_service(args.ingredient, args.store))
    
    if args.test in ["recipe", "all"]:
        results.append(test_recipe_cost())
    
    # Summary
    print(f"\n{'='*60}")
    print("TEST SUMMARY")
    print(f"{'='*60}")
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("✓ All tests passed!")
        return 0
    else:
        print("✗ Some tests failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())


