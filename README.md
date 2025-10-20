# 🏛️ Nazarat Mashveraty Scraper

A Python-based web scraper that automatically collects and stores _Nazarat Mashveraty_ (consultative opinions) from a list of URLs into an SQLite database.

## 🚀 Features

- Extracts opinion details (case number, date, inquiry, opinion text, etc.)
- Converts Persian (Jalali) dates to Gregorian
- Saves data in a local **SQLite database**
- Automatically skips duplicate entries
- Gracefully handles failed pages and logs them
- Random delays between requests to prevent server blocking
- Writes progress (`counter.txt`) and failed links (`link_failes.txt`)

## 🧩 Requirements

- Python **3.12+**
- Google Chrome or Chromium browser
- Pipenv (recommended for managing dependencies)

## 📦 Installation

Clone this repository and install dependencies using **Pipenv**:

```bash
git clone https://github.com/masih1999-12/scrawl_nazarat_mashveraty.git
cd scrawl_nazarat_mashveraty
pipenv install
```

If you don’t have Pipenv installed:

```bash
pip install pipenv
```

## ⚙️ Environment Configuration

Create a `.env` file in the project root:

```env
DB_PATH=iran_laws.db
```

> 💡 By default, the script will create an `iran_laws.db` SQLite database file in the current directory if it doesn’t exist.

## 🧭 Usage

The scraper runs in **two stages**:

### 1️⃣ Step 1 — Extract all opinion links

Before scraping data, you must first collect all opinion URLs using the **`extract_links.py`** script.
This script navigates the official site, loads all pages, and writes URLs into `links.txt`.

Run it inside your Pipenv environment:

```bash
pipenv run python extract_links.py
```

After completion, you should have a file named **`links.txt`** containing all the links.

### 2️⃣ Step 2 — Scrape and store the data

Once the `links.txt` file is ready, run the main scraper to extract and store opinion details in the database:

```bash
pipenv run python extract.py
```

The scraper will:

- Process each link in `links.txt`
- Skip entries that already exist in the database
- Save new opinions to `iran_laws.db`
- Log failed attempts in `link_failes.txt`
- Track progress in `counter.txt`

You can safely stop and restart the process at any time — the script will automatically resume where it left off.
