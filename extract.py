from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
import mysql.connector
import os
import time
from collections import OrderedDict
import random
import jdatetime

load_dotenv()

connection = mysql.connector.connect(
    host="localhost",
    port=3306,
    user=os.environ.get('DB_USER', 'root'), 
    password=os.environ.get('DB_PASS', ''), 
    database="iran_laws" 
)

cursor = connection.cursor()

def random_time()->float:
    return float(random.randint(1,10)/15)

def check_id_exists(id_value, cursor):
    """
    Checks if a given ID exists in a specified table.
    Returns True if the ID exists, False otherwise.
    """
    try:
        # The SQL query to check for existence
        sql = "SELECT 1 FROM nazarat_mashveraty WHERE id = %s LIMIT 1"
        
        # Execute the query with the ID value
        cursor.execute(sql, (id_value,))
        
        # Fetch one row
        result = cursor.fetchone()
        
        # If a row is returned, the ID exists
        if result:
            return True
        else:
            return False

    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return False

FILE = 'links.txt'
FAILED_FILE = 'link_failes.txt'
COUNTER_FILE = 'counter.txt'
LINKS=None

with open(FILE, 'r')as f:
    LINKS=tuple(f.readlines())
    
TOTAL=len(LINKS)

options = webdriver.ChromeOptions()
driver = webdriver.Chrome(options=options)

query = """
            INSERT IGNORE INTO nazarat_mashveraty
                (id,date,case_number,opinion_number,inquiry,opinion)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

start = 0

for i in range(start, len(LINKS)):
    print('*************************************')
    print(f'*********{i = }***************')
    print(f'*********{round((i / TOTAL)*100, 2)}***************')
    print('*************************************')
    with open(COUNTER_FILE, 'a') as f:
        f.write(str(i)+'\n')
        
    link=LINKS[i]
    try:
        if not link or check_id_exists(link.split('=')[1].strip(), cursor):
            print(f'exists : {link}')
            continue
    except Exception as e:
        print(f"{e}")
        continue
    
    try:
        data = OrderedDict()
        data['id'] = link.split('=')[1].strip()
        
        error=False
        text=None
        
        for j in range(3):
            try:
                time.sleep(random_time())
                driver.get(link)
                
            except Exception as e:
                error=True
                print(f"{e}")
            else:
                error=False
                break
            finally:
                if error:
                    with open(FAILED_FILE, 'a') as f:
                        f.write(link.split('=')[1])
        if error:
            continue
        print(f'get {link}')
        
        # TEXT
        WebDriverWait(driver, 6).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.well")))
        
        elements = driver.find_elements(By.CSS_SELECTOR, 'div.col-md-4.pull-right[style="border-color: none"]')
        data['opinion_number'] = elements[0].text.split(':')[1].strip()
        data['case_number'] = elements[1].text.split(':')[1].strip()
        data['date'] = elements[2].text.split(':')[1].strip()

        elements = driver.find_elements(By.CSS_SELECTOR, 'div.well')
        
        data['inquiry'] = elements[0].text.strip()
        data['opinion'] = elements[1].text.strip()
        date_parts = data['date'].split('/')
        # conver date
        data['date'] = jdatetime.date(
                year=int(date_parts[0]), month=int(date_parts[1]), day=int(date_parts[2])).togregorian()
        cursor.execute(query, [
                data['id'], data['date'],
                data['case_number'], data['opinion_number'],
                data['inquiry'], data['opinion'],]
                )
        connection.commit()
        
        time.sleep(0.1)
    except Exception as e:
        print(f"{e}")
        with open(FAILED_FILE, 'a') as f:
            f.writelines(link.split('=')[1])
driver.quit()
cursor.close()
connection.close()
    