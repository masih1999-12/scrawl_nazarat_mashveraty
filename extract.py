import os
import time
from collections import OrderedDict
import random
import sqlite3
from pathlib import Path
from tqdm import tqdm
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
import jdatetime


def random_time() -> float:
    """Generate a random short sleep interval.

    The returned value is a random float between 1/15 and 10/15 (inclusive).
    This is produced by selecting a random integer from 1 to 10 and dividing by 15.

    Returns:
        float: A random interval in seconds between 1/15 and 10/15.
    """
    return float(random.randint(1, 10) / 15)


def check_id_exists(id_value: str, cursor: sqlite3.Cursor) -> bool:
    """Check whether a row with the given id exists in `nazarat_mashveraty`.

    Args:
        id_value (str): The id value to check for existence.
        cursor (sqlite3.Cursor): A database cursor to execute the query.

    Returns:
        bool: True if a row with `id = id_value` exists, otherwise False.

    Raises:
        sqlite3.Error: If a database error occurs during query execution.
    """
    try:
        sql = "SELECT 1 FROM nazarat_mashveraty WHERE id = ? LIMIT 1"
        cursor.execute(sql, (id_value,))
        result = cursor.fetchone()
        return bool(result)
    except sqlite3.Error as err:
        print(f"Database error in check_id_exists: {err}")
        return False


def ensure_files_exist(*paths: str) -> None:
    """Ensure each path exists on disk; create parent directories if needed.

    Args:
        *paths: One or more file path strings to ensure exist.
    """
    for p in paths:
        path = Path(p)
        if not path.exists():
            # create parent directories (if any) and the empty file
            if path.parent and not path.parent.exists():
                path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
            print(f"Created missing file: {path}")


load_dotenv()

DB_PATH = os.environ.get('DB_PATH', 'iran_laws.db')

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

# Create table if it doesn't exist
cursor.execute("""
    CREATE TABLE IF NOT EXISTS nazarat_mashveraty (
        id INTEGER PRIMARY KEY,
        date TEXT,
        case_number TEXT,
        opinion_number TEXT,
        inquiry TEXT,
        opinion TEXT
    )
""")

connection.commit()

FILE = 'links.txt'
FAILED_FILE = 'link_failes.txt'
COUNTER_FILE = 'counter.txt'
LINKS = None

ensure_files_exist(FILE, FAILED_FILE, COUNTER_FILE)

with open(FILE, 'r', encoding='utf-8') as f:
    # Strip lines and remove empty lines
    LINKS = tuple(line.strip() for line in f if line.strip())

TOTAL = len(LINKS)

options = webdriver.ChromeOptions()
options.add_argument("--no-sandbox")
driver = webdriver.Chrome(options=options)

query = """
    INSERT OR IGNORE INTO nazarat_mashveraty
        (id, date, case_number, opinion_number, inquiry, opinion)
    VALUES (?, ?, ?, ?, ?, ?)
"""

start = 0
for i, link in enumerate(tqdm(LINKS, total=TOTAL, desc="Scraping links", unit="link", dynamic_ncols=True)):
    # Track current iteration in a counter file
    with open(COUNTER_FILE, 'a', encoding='utf-8') as f:
        f.write(str(i) + '\n')

    try:
        # Extract ID safely
        link_id = link.split('=')[1].strip()
        if not link or check_id_exists(link_id, cursor):
            tqdm.write(f"[SKIP] Exists: {link_id}")
            continue
    except Exception as e:
        tqdm.write(f"[ERROR] Extract/check: {e}")
        continue

    try:
        data = OrderedDict()
        data['id'] = link_id
        error = False

        # Retry 3 times in case of driver or network issues
        for attempt in range(3):
            try:
                time.sleep(random_time())
                driver.get(link)
            except Exception as e:
                error = True
                tqdm.write(
                    f"[RETRY {attempt+1}/3] driver.get() failed for ID {link_id}: {e}")
            else:
                error = False
                break
            finally:
                if error:
                    with open(FAILED_FILE, 'a', encoding='utf-8') as f:
                        f.write(link_id + '\n')
        if error:
            continue

        # Wait until content appears
        WebDriverWait(driver, 6).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.well"))
        )

        # Extract info blocks
        elements = driver.find_elements(
            By.CSS_SELECTOR, 'div.col-md-4.pull-right[style="border-color: none"]'
        )
        data['opinion_number'] = elements[0].text.split(':', 1)[1].strip()
        data['case_number'] = elements[1].text.split(':', 1)[1].strip()
        data['date'] = elements[2].text.split(':', 1)[1].strip()

        elements = driver.find_elements(By.CSS_SELECTOR, 'div.well')
        data['inquiry'] = elements[0].text.strip()
        data['opinion'] = elements[1].text.strip()

        # Convert Jalali to Gregorian (ISO format)
        date_parts = data['date'].split('/')
        data['date'] = jdatetime.date(
            year=int(date_parts[0]), month=int(date_parts[1]), day=int(date_parts[2])
        ).togregorian().isoformat()

        # Save to database
        cursor.execute(query, (
            data['id'],
            data['date'],
            data['case_number'],
            data['opinion_number'],
            data['inquiry'],
            data['opinion'],
        ))
        connection.commit()

        # Short pause to avoid overloading the site
        time.sleep(0.1)

    except Exception as e:
        tqdm.write(f"[EXCEPTION] {link_id}: {e}")
        with open(FAILED_FILE, 'a', encoding='utf-8') as f:
            f.write(link_id + '\n')


driver.quit()
cursor.close()
connection.close()
