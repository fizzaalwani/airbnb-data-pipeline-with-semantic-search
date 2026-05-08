from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import json, re, time
import pandas as pd

driver = webdriver.Chrome()
wait = WebDriverWait(driver, 10)

listings = []

#scraper function
def scrape_listing(link, listing_type):
    driver.get(link)

    room_id = re.search(r"dynamic_product_ids.*?=(\d+)", link).group(1)

    try:
    
        first_anchor = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, f"a[href*='/rooms/{room_id}']" ))
            )

        card = first_anchor.find_element(By.XPATH, "./ancestor::div[@role='group'][1]")
        title = card.find_element(By.CSS_SELECTOR, '[data-testid="listing-card-title"]').text
        description = card.find_element(By.CSS_SELECTOR, '[data-testid="listing-card-name"]').text
        accom_div = card.find_elements(By.XPATH, ".//div[contains(@class,'sxmrbbg')]")

        accomodation = None
        if accom_div:
            spans = accom_div[1].find_elements(By.XPATH, ".//span")
            cleaned = [
                s.text.strip()
                for s in spans
                if s.text.strip() and "·" not in s.text
            ]
            accomodation = " | ".join(cleaned)
            accomodation=accomodation.replace("|","").replace("  "," ")
            # ---- ratings ----
        ratings_el = card.find_elements(By.XPATH, ".//span[contains(text(),'(')]")
        ratings = ratings_el[0].text if ratings_el else None

            # ---- prices ----
        prices = card.find_elements(By.XPATH, ".//span[contains(text(),'$')]")
        price_values = [p.text for p in prices if p.text.strip()]

        def clean_price(text):
            match = re.search(r"\$[\d,]+", text)
            return match.group() if match else None

        if len(price_values) >= 2:
            old_price = clean_price(price_values[0])
            new_price = clean_price(price_values[1])
        elif len(price_values) == 1:
            old_price = None
            new_price = clean_price(price_values[0])
        else:
            old_price = None
            new_price = None
            # ---- nights ----
        nights = card.find_element(By.XPATH, './/span[contains(text(),"nights")]').text
            

        # ---- dates ---- (SAFE)
        date=card.find_element(By.XPATH,".//span[@aria-hidden='true']//span[contains(., '–')]").text
        date = date.replace("\u2009", " ").replace("\u2013", "-")

        # ---- image ----
        image = card.find_element(By.XPATH, ".//img").get_attribute("src")

        print(f"✔ {listing_type} | {title}")

        data= {
            "title": title,
            "type": listing_type,
            "description": description,
            "accomodation":accomodation,
            "date": date,
            "ratings": ratings,
            "nights": nights,
            "old_price": old_price,
            "new_price": new_price,
            "image": image,
            "link": link
        }
        listings.append(data)
    except Exception as e:
        print(f"Error on {link}: {e}")
        return None
    

#  load and scrape both types
datasets = [
    ("data/home_rental_links.json", "home rental"),
    ("data/apartment_links.json", "apartment")
]

for file, listing_type in datasets:
    with open(file, "r") as f:
        links = json.load(f)

    for link in links:
        data = scrape_listing(link, listing_type)
        if data:
            print(data)
            listings.append(data)

        time.sleep(2) 


df = pd.DataFrame(listings)
df.to_csv("airbnb_listings.csv", index=False)

print("✅ CSV saved successfully")