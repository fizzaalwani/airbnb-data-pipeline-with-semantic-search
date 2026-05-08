from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json
import re

driver=webdriver.Chrome()


wait=WebDriverWait(driver,10)

driver.get("https://www.airbnb.com/edinburgh-scotland/stays")


home_rentals=[]

apartments=[]

# serviced_apartments=[]
home_pattern=re.compile("Home in [a-zA-Z]+")
apt_pattern=re.compile("Apartment in [a-zA-Z]+")

links=driver.find_elements(By.TAG_NAME,'a')
for link in links:
    try:
        aria = link.get_attribute("aria-label")
        href = link.get_attribute("href")

        if not aria or not href:
            continue

        if home_pattern.search(aria):
            home_rentals.append(href)

        elif apt_pattern.search(aria):
            apartments.append(href)
    except:
        pass

with open('data/home_rental_links.json','w') as f:
    json.dump(home_rentals, f ,indent=2)

with open('data/apartment_links.json','w') as f:
    json.dump(apartments, f ,indent=2)


time.sleep(6)
driver.close()




