import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

TOTAL=11770

BASE_URL= "https://eadl.ir/nazarmashverati"
FILE = 'links.txt'
options = webdriver.ChromeOptions()
driver = webdriver.Chrome(options=options)
try:
    links = []
    links_mansokh = []
    try:
        driver.get(BASE_URL)
    except Exception as e :
        print(e)
    time.sleep(0.5)
    
    wait_obj = WebDriverWait(driver, 15)
    
    element = wait_obj.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, ".InputLeftBox a[data-bind='click:all']"))
    )
    print('wiat to load')
    
    dropdown = driver.find_element(By.CSS_SELECTOR, 'div.styled-select'
                    ).find_element(By.TAG_NAME, 'select')
    select = Select(dropdown)
    select.select_by_visible_text('30')
    print("page size changed")
    
    element.click()
    wait_obj.until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div.CommentBox"))
    )
    print('clicked on show all')
    while True:
        link_boxes = driver.find_elements(By.CSS_SELECTOR, "div.LinkBox")
        print(f'{len(link_boxes) = }')
        for i in link_boxes:
            print(f'{i = }')
            for j in range(3):
                try:
                    link = i.find_element(By.TAG_NAME, "a")
                    links.append(link.get_attribute('href'))
                    break
                except:
                    time.sleep(1)
                    link_boxes = driver.find_elements(By.CSS_SELECTOR, "div.LinkBox")
                    
        with open(FILE, 'r') as file:
            links = list(set(links + file.readlines()))
        
        with open(FILE, 'w') as file:
            for link in links:
                if link:
                    file.writelines(link + '\n')
        print('link writed')
        element = wait_obj.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR,"span.NextPage"))
        )
        element.click()
        print('click on next page')
        time.sleep(5)
        
finally:
    # Close the browser when finished
    driver.quit()
    