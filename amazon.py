from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.edge.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
import time

# --- Setup Edge driver ---
service = Service(r"D:\Selenium\msedgedriver.exe")  # Update path if needed
driver = webdriver.Edge(service=service)
driver.maximize_window()

# --- Step 1: Open Amazon ---
driver.get("https://www.amazon.in")

# --- Step 2: Search for a product ---
search_box = driver.find_element(By.ID, "twotabsearchtextbox")
search_box.send_keys("laptop")
search_box.send_keys(Keys.RETURN)

# --- Step 3: Wait until products load ---
WebDriverWait(driver, 15).until(
    EC.presence_of_all_elements_located((By.XPATH, "//div[contains(@data-component-type, 's-search-result')]"))
)
time.sleep(3)
driver.execute_script("window.scrollBy(0, 1500);")
time.sleep(3)

# --- Step 4: Scrape data ---
product_blocks = driver.find_elements(By.XPATH, "//div[contains(@data-component-type, 's-search-result')]")
print(f"\n🟢 Found {len(product_blocks)} product blocks\n")

data = []
for product in product_blocks:
    try:
        title_elem = WebDriverWait(product, 2).until(
            EC.presence_of_element_located((By.XPATH, ".//h2"))
        )
        title = driver.execute_script("return arguments[0].innerText;", title_elem).strip()

        try:
            price_elem = product.find_element(By.XPATH, ".//span[contains(@class,'a-price-whole')]")
            price = driver.execute_script("return arguments[0].innerText;", price_elem).strip()
        except:
            price = "N/A"

        # ✅ FIXED: More robust link extraction
        try:
            # Some products use different link structures (ads, sponsored, etc.)
            link_elem = product.find_element(By.XPATH, ".//h2/a | .//a[@class='a-link-normal s-no-outline']")
            link = link_elem.get_attribute("href")
        except:
            link = "N/A"

        if title:
            data.append({"Title": title, "Price": price, "Link": link})

    except:
        continue

# --- Step 5: Convert to DataFrame ---
df = pd.DataFrame(data)
print("\n✅ DataFrame created successfully!\n")
print(df.head())

# --- Step 6: Save to CSV ---
df.to_csv("amazon_laptops.csv", index=False, encoding="utf-8-sig")
print("\n💾 Saved to amazon_laptops.csv")

input("\nPress ENTER to close the browser...")
driver.quit()
