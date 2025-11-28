from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import json

options = webdriver.SafariOptions()
options.headless = True
driver = webdriver.Safari(options=options)

url = "https://www.ah.be/producten/product/wi231265/ah-aardappelen-iets-kruimig"
driver.get(url)

wait = WebDriverWait(driver, 10)  # wait up to 10 seconds

# Wait for title h1
title = wait.until(EC.presence_of_element_located((By.TAG_NAME, "h1"))).text

# Wait for unit price span
try:
    unit_price = wait.until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "span.product-card-header_unitPrice__ngSR0"))
    ).text
except:
    unit_price = "N/A"

# Wait for JSON-LD script
try:
    script_tag = wait.until(
        EC.presence_of_element_located((By.XPATH, "//script[@type='application/ld+json']"))
    )
    data = json.loads(script_tag.get_attribute("innerHTML"))
    offers = data.get("offers", {})
    price = offers.get("price", "N/A") + " " + offers.get("priceCurrency", "")
except:
    price = "N/A"

driver.quit()

print("Title:", title)
print("Price:", price)
print("Unit Price:", unit_price)





# beautiful soup version

# import requests
# from bs4 import BeautifulSoup
# import json
#
# # ---- CONFIG ----
# product_url = "https://www.ah.be/producten/product/wi231265/ah-aardappelen-iets-kruimig"
#
# # ---- FETCH PAGE ----
# headers = {
#     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
#                   "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36"
# }
#
# response = requests.get(product_url, headers=headers)
# if response.status_code != 200:
#     print("Failed to fetch page:", response.status_code)
#     exit(1)
#
# # ---- PARSE HTML ----
# soup = BeautifulSoup(response.text, "html.parser")
#
# # ---- TITLE ----
# title_tag = soup.find("h1")
# title = title_tag.get_text(strip=True) if title_tag else "N/A"
#
# # ---- JSON-LD DATA ----
# price = "N/A"
# currency = "N/A"
# availability = "N/A"
# unit = "N/A"
#
# script_tag = soup.find("script", type="application/ld+json")
# if script_tag:
#     try:
#         data = json.loads(script_tag.string)
#         offers = data.get("offers", {})
#         price = offers.get("price", "N/A")
#         currency = offers.get("priceCurrency", "N/A")
#         availability = offers.get("availability", "N/A").split("/")[-1]  # e.g., "InStock"
#
#         # Try to extract unit from description
#         if "description" in data:
#             desc = data["description"].lower()
#             if "kg" in desc:
#                 unit = "kg"
#             elif "g" in desc:
#                 unit = "g"
#             elif "l" in desc:
#                 unit = "l"
#     except Exception as e:
#         print("Error parsing JSON-LD:", e)
#
# # ---- UNIT PRICE ----
# unit_price_tag = soup.find("span", class_="product-card-header_unitPrice__ngSR0")
# unit_price = unit_price_tag.get_text(strip=True) if unit_price_tag else "N/A"
#
# # ---- OUTPUT ----
# print(f"Title: {title}")
# print(f"Price: {price} {currency}")
# print(f"Unit Price: {unit_price}")
# print(f"Unit: {unit}")
# print(f"Availability: {availability}")
