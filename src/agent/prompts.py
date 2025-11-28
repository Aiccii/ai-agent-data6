import requests
from bs4 import BeautifulSoup
import json
import time

# ---- CONFIG ----
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36"
}

PRODUCT_URLS = [
    "https://www.ah.be/producten/product/wi231265/ah-aardappelen-iets-kruimig",
    # Add more product URLs here
]


def parse_product(url):
    response = requests.get(url, headers=HEADERS)
    if response.status_code != 200:
        print(f"Failed to fetch {url}: {response.status_code}")
        return None

    soup = BeautifulSoup(response.text, "html.parser")

    # Title
    title_tag = soup.find("h1")
    title = title_tag.get_text(strip=True) if title_tag else "N/A"

    # JSON-LD for structured data
    price = "N/A"
    currency = "N/A"
    unit = "N/A"
    availability = "N/A"

    script_tag = soup.find("script", type="application/ld+json")
    if script_tag:
        try:
            data = json.loads(script_tag.string)
            offers = data.get("offers", {})
            price = offers.get("price", "N/A")
            currency = offers.get("priceCurrency", "N/A")
            availability = offers.get("availability", "N/A").split("/")[-1]

            # Detect unit from description if possible
            if "description" in data:
                desc = data["description"].lower()
                if "kg" in desc:
                    unit = "kg"
                elif "g" in desc:
                    unit = "g"
                elif "l" in desc:
                    unit = "l"
        except Exception as e:
            print("Error parsing JSON-LD:", e)

    return {
        "title": title,
        "price": price,
        "currency": currency,
        "unit": unit,
        "availability": availability,
        "url": url
    }


# ---- SCRAPER ----
if __name__ == "__main__":
    all_products = []
    for url in PRODUCT_URLS:
        product_data = parse_product(url)
        if product_data:
            all_products.append(product_data)
            print(product_data)
        time.sleep(1)  # polite delay to avoid hammering the server
