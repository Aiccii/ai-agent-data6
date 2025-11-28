from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# --- Setup Safari headless ---
options = webdriver.SafariOptions()
options.headless = True
driver = webdriver.Safari(options=options)

url = "https://www.delhaize.be/nl/shop/Verse-groenten-en-fruit/Verse-groenten/Aardappelen/Vastkokende-aardappelen/Aardappelen-Nicola/p/F1989011800378500000"
driver.get(url)

wait = WebDriverWait(driver, 10)  # Wait up to 10s

# --- Product title ---
title = wait.until(EC.presence_of_element_located((By.TAG_NAME, "h1"))).text

# --- Price ---
try:
    price_div = wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "div[data-stellar='st-web-price'][data-testid='product-block-price']")
        )
    )
    # Extract €X,XX
    euros = price_div.find_element(By.CLASS_NAME, "sc-dqia0p-8").text
    cents = price_div.find_element(By.TAG_NAME, "sup").text
    price = f"{euros},{cents} EUR"
except:
    price = "N/A"

# --- Price per kg ---
try:
    unit_div = wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "div[data-testid='product-block-price-per-unit']")
        )
    )
    unit_price = unit_div.find_element(By.TAG_NAME, "span").text
except:
    unit_price = "N/A"

driver.quit()

print("Title:", title)
print("Price:", price)
print("Unit Price:", unit_price)
