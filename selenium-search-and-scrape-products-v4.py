import csv
import time
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Set up options to interact with an already opened Chrome session
chrome_options = Options()
chrome_options.add_experimental_option("debuggerAddress", "localhost:9222")  # assuming Chrome was started with --remote-debugging-port=9222

driver = webdriver.Chrome(options=chrome_options)

# Define a function to fetch the <li> elements text from specific <ul> positions
def fetch_facet_options(ul_index):
    try:
        ul_elements = WebDriverWait(driver, 1).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'ul.facets-faceted-navigation-item-facet-optionlist'))
        )
        if ul_index < len(ul_elements):
            li_texts = [li.text for li in ul_elements[ul_index].find_elements(By.TAG_NAME, "li")]
            return ", ".join(li_texts) if li_texts else "not found"
        else:
            return "not found"
    except:
        return "not found"

# Define a function to extract the main image link
def fetch_image_link():
    try:
        image_element = WebDriverWait(driver, 1).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".center-block"))
        )
        image_src = image_element.get_attribute("src")
        main_image_link = re.search(r'(https://www\.kalalou\.com/Images/[^\?]+)', image_src).group(1)
        return main_image_link
    except:
        return "not found"

# Define a function to extract all image links in the gallery
def fetch_image_gallery_links():
    try:
        gallery_elements = driver.find_elements(By.CSS_SELECTOR, ".bx-pager img")
        gallery_links = [re.search(r'(https://www\.kalalou\.com/Images/[^\?]+)', img.get_attribute("src")).group(1) for img in gallery_elements]
        return ", ".join(gallery_links) if gallery_links else "not found"
    except:
        return "not found"

# Define a function to fetch the element inner HTML or return "not found"
def fetch_element_html(by, identifier):
    try:
        element = WebDriverWait(driver, 1).until(
            EC.presence_of_element_located((by, identifier))
        )
        return element.get_attribute("innerHTML")
    except:
        return "not found"

# Open the input CSV
with open('input.csv', newline='', encoding='utf-8') as csvfile:
    reader = csv.reader(csvfile)
    urls = [row[0] for row in reader]

# Open the output CSV in append mode
with open('output.csv', 'a', newline='', encoding='utf-8') as csvfile:
    writer = csv.writer(csvfile)
    
    # Write headers
    writer.writerow([
        "URL", "Product Type", "Color", "Material", "Style", 
        "First Result URL", "Title", "SKU", "Main Image", "Image Gallery", "Description Tab 1", 
        "Description Tab 2", "Description Tab 3", "Catalog Issue Page"
    ])
    
    for url in urls:
        driver.get(url)
        
        # Wait for page to load
        time.sleep(1)

        # Fetch facet options
        product_type = fetch_facet_options(0)  # 1st <ul>
        color = fetch_facet_options(2)         # 3rd <ul>
        material = fetch_facet_options(3)      # 4th <ul>
        style = fetch_facet_options(4)         # 5th <ul>

        # Click on the first search result
        try:
            first_result = WebDriverWait(driver, 1).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, '.facets-item-cell-grid-title > span'))
            )
            first_result.click()
        except:
            writer.writerow([url, product_type, color, material, style, "not found", "not found", "not found", "not found", "not found", "not found", "not found", "not found"])
            continue

        # Wait for product details page to load
        time.sleep(1)

        # Fetch the current URL after the page loads
        first_result_url = driver.current_url

        # Fetch product details
        title = fetch_element_html(By.CSS_SELECTOR, ".product-details-full-content-header-title")
        sku = fetch_element_html(By.CSS_SELECTOR, ".product-line-sku-value")
        main_image = fetch_image_link()
        image_gallery = fetch_image_gallery_links()

        # Fetch description tabs
        description_tab_1 = fetch_element_html(By.ID, "product-details-information-tab-content-container-0")
        description_tab_2 = fetch_element_html(By.ID, "product-details-information-tab-content-container-1")
        description_tab_3 = fetch_element_html(By.ID, "product-details-information-tab-content-container-2")
        catalog_issue_page = fetch_element_html(By.CSS_SELECTOR, ".product-details-full-catalog-issue-page")

        # Write the results to CSV
        writer.writerow([
            url, product_type, color, material, style, 
            first_result_url, title, sku, main_image, image_gallery, description_tab_1, 
            description_tab_2, description_tab_3, catalog_issue_page
        ])

        # Ensure data is written after each iteration
        csvfile.flush()

# Notify when the script has finished
print("Script finished processing all URLs.")

# Close the browser once done
driver.quit()
