"""
Weidian Product Scraper

This module uses Selenium and undetected-chromedriver to scrape product information from Weidian product pages.
Extracted data includes product name, price, main image, and color variant images/prices.
Results are exported to an Excel file.

Dependencies:
- selenium
- undetected-chromedriver
- pandas
- openpyxl
- re
- selenium_stealth (optional)

Functions:
- scrape_product(driver, product_link): Scrapes product data from a single Weidian link.
- main(Links): Processes a list of Weidian links and exports the results to Excel.

Usage:
Call main(Links) with a list of Weidian product URLs.
"""
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time, random
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
import undetected_chromedriver as uc
from selenium_stealth import stealth
import os
import re

# Set UTF-8 Encoding
import sys
sys.stdout.reconfigure(encoding='utf-8')

def scrape_product(driver, product_link):
    """
    Scrapes product information from a Weidian product page.

    Args:
        driver: Selenium WebDriver instance.
        product_link (str): URL of the Weidian product.

    Returns:
        dict: Product data including name, price, image, and color variants.
    """
    wait = WebDriverWait(driver, 40)
    wait.until(EC.presence_of_element_located((By.CLASS_NAME, "goods-info-name")))

    time.sleep(10)  # Wait for the page to load completely

    try:
        name = driver.find_element(By.CLASS_NAME, "goods-info-name").text
        print(f"Product name: {name}".encode('utf-8', 'ignore').decode())
    except Exception as e:
        print("Error getting product name:", e)
        name = None

    try:
        price = driver.find_element(By.CSS_SELECTOR, ".price-num.flex").text
        print(f"Product price: {price}".encode('utf-8', 'ignore').decode())
    except Exception as e:
        print("Error getting product price:", e)
        price = None

    try:
        element = driver.find_element(By.CSS_SELECTOR, ".scale-mirror__wrap")
        style = element.get_attribute("style")
        match = re.search(r'url\("(.+?)"\)', style)
        if match:
            image_url = match.group(1)
        else:
            print("No URL found")        
        image = image_url
        print(f"Product image URL: {image}".encode('utf-8', 'ignore').decode())
    except Exception as e:
        print("Error getting product image:", e)
        image = None

    try:
        li = driver.find_elements(By.CSS_SELECTOR, ".prop-list.list-prop")[2].find_elements(By.TAG_NAME, 'li')
        driver.execute_script("arguments[0].click();", li[0])
        image_prices = []
        varient_img_divs = driver.find_elements(By.CSS_SELECTOR, '.prop-item.el-tooltip__trigger.el-tooltip__trigger')

        for varient_img_div in varient_img_divs:
            driver.execute_script("arguments[0].click();", varient_img_div)
            img_price = driver.find_element(By.CSS_SELECTOR, ".price-num.flex").text
            image_prices.append(img_price)

        varient_img = [varient_img_div.find_element(By.TAG_NAME, 'img').get_attribute('src') for varient_img_div in varient_img_divs]
    except Exception as e:
        print("Error getting color variants:", e)
        varient_img = []
        img_price = None

    data = {
        "name": name,
        "price": price,
        "image": image
    }
    for idx, img_url in enumerate(varient_img, 1):
        data[f"Color Variant {idx}"] = [ img_url , image_prices[idx - 1]]
    return data

def main(Links):
    """
    Main function to scrape multiple Weidian product links and export results to Excel.

    Args:
        Links (list): List of Weidian product URLs.

    Returns:
        pandas.DataFrame: DataFrame containing scraped product data.
    """
    options = uc.ChromeOptions()
    options.add_argument('--headless')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    driver = uc.Chrome(options=options)

    # Stealth mode (optional)
    # stealth(driver, ...)

    excel_data = []
    for link in Links:
        driver.get(link)
        data = scrape_product(driver, link)
        excel_data.append(data)

    max_color_variants = 0
    for item in excel_data:
        count = len([k for k in item.keys() if k.lower().startswith("color")])
        if count > max_color_variants:
            max_color_variants = count

    print(f"Maximum number of color variants found: {max_color_variants}")

    processed_data = []
    for item in excel_data:
        print(f"Processing item: {item['name']}")
        row = {
            "Name": item['name'],
            "Price": item['price'],
            "Base Image": item['image']
        }
        for i in range(1, max_color_variants + 1):
            key = f"Color Variant {i}"
            if key in item:
                row[f"Variant {i} Image"] = item[key][0]
                row[f"Variant {i} Price"] = item[key][1]
            else:
                row[f"Variant {i} Image"] = None
                row[f"Variant {i} Price"] = None
        processed_data.append(row)
    df = pd.DataFrame(processed_data)

    # Export to Excel
    output_path = os.path.join(os.path.dirname(__file__), "product_variants.xlsx")
    df.to_excel(output_path, index=False, engine='openpyxl')
    print(f"Data exported to {output_path}")

    return df