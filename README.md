# Flipkart Monitor Web Scraper

A robust Python-based web scraping tool designed to extract product information for monitors from Flipkart and store it in a MySQL database.

## 📝 Description

This project automates the process of gathering data about monitors available on Flipkart. It navigates the product listing pages, parses the HTML content to extract key details, and saves this structured data into a local MySQL database for further analysis or usage.

## ✨ Features

- **Comprehensive Data Extraction**: Scrapes product name, brand, current price, original price, ratings, rating counts, review counts, discount percentage, image URLs, and product links.
- **Adaptive Parsing**: Handles multiple HTML structures to ensure reliable data extraction even if Flipkart's layout varies slightly.
- **Database Integration**: Automatically creates a table and inserts scraped data into a MySQL database.
- **Robust Logging**: Detailed logging for both the scraping process (`web_scraper.log`) and database operations (`data_base.log`) to help with debugging and monitoring.
- **Anti-Bot Detection**: Uses `fake_useragent` and custom headers to mimic a real browser and avoid being blocked.

## 🛠️ Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.x**: The programming language used for the script.
- **MySQL Server**: A local or remote MySQL instance to store the data.

## 📦 Installation

1.  **Clone the Repository** (if applicable) or download the source code.

2.  **Install Dependencies**
    Navigate to the project directory and run:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure Database**
    Open `Database.py` and update the database connection details in the `SqlLogger` class:
    ```python
    self.connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="YOUR_PASSWORD",  # <--- Update this
        database="web_scraper"     # <--- Ensure this database exists or update the name
    )
    ```
    *Note: You may need to create the database `web_scraper` manually in your MySQL server before running the script, or update the code to create it if it doesn't exist.*

## 🚀 Usage

To start the scraper, simply run the main script:

```bash
python Web_scraper.py
```

The script will:
1.  Fetch the monitor listing page from Flipkart.
2.  Save the raw HTML to `soup.html` (for debugging).
3.  Parse the HTML to extract product details.
4.  Connect to the MySQL database.
5.  Insert the scraped data into the `flip_kart_data` table.
6.  Log progress and errors to the console and log files.

## 📂 Project Structure

-   `Web_scraper.py`: The main script handling the HTTP request, HTML parsing, and orchestration.
-   `Database.py`: Handles the MySQL database connection, table creation, and data insertion.
-   `requirements.txt`: Lists all Python libraries required for the project.
-   `soup.html`: A cached copy of the last scraped HTML page.
-   `web_scraper.log`: Log file for scraping activities.
-   `data_base.log`: Log file for database activities.

## ⚠️ Disclaimer

This tool is intended for **educational purposes only**. Web scraping may violate the Terms of Service of the target website. The author is not responsible for any misuse of this tool or any consequences resulting from its use. Please scrape responsibly and respect `robots.txt`.
