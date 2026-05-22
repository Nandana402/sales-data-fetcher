# fetch_sales.py
# Description : Fetches sales data from PetPooja API and stores it in SQLite

import requests
import sqlite3
import time
import os
from dotenv import load_dotenv

# Load credentials from .env 
load_dotenv()

#API Configuration
API_URL = (
    "http://api.petpooja.com/V1/orders/get_sales_data/"
    "?app_key={}&app_secret={}&access_token={}&restID={}"
    "&from_date=2025-01-20 00:00:00&to_date=2025-01-20 23:59:59"
).format(
    os.getenv("APP_KEY", "srd2neaq1xg7bzc6uyk5jmwv98o4tpfh"),
    os.getenv("APP_SECRET", "fd08934c5224af4c975015e599d60a74bf857b4a"),
    os.getenv("ACCESS_TOKEN", "0442e1ee9899bc3806f1a40be490af4ec5c6602a"),
    os.getenv("REST_ID", "51wok2zxnsad"),
)

DB_NAME      = "sales_data.db"  # SQLite database filename
MAX_RETRIES  = 3                # Max retry attempts on API failure 
RETRY_DELAY  = 2                # Seconds to wait between retries


#Create Database Table 
def create_table(conn):
    """
    Creates the sales_data table in SQLite if it does not already exist.
    Table structure matches exactly what is required in the assessment.
    """
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sales_data (
            id                 INTEGER PRIMARY KEY AUTOINCREMENT,
            receipt_number     TEXT,
            sale_date          TEXT,
            transaction_time   TEXT,
            sale_amount        REAL,
            tax_amount         REAL,
            discount_amount    REAL,
            round_off          REAL,
            net_sale           REAL,
            payment_mode       TEXT,
            order_type         TEXT,
            transaction_status TEXT
        )
    """)
    conn.commit()
    print("[DB] Table 'sales_data' is ready.")


#Fetch Data from API 
def fetch_sales_data():
    """
    Fetches sales data from the PetPooja API.
    Implements a retry mechanism for handling API failures. (Bonus Point 2)
    Returns parsed JSON data on success, or None if all retries fail.
    """
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(f"[API] Fetching data (attempt {attempt}/{MAX_RETRIES})...")
            response = requests.get(API_URL, timeout=10)
            response.raise_for_status()  # Raises error for 4xx/5xx status codes
            data = response.json()
            print("[API] Data fetched successfully.")
            return data

        except requests.exceptions.ConnectionError:
            print("[ERROR] Connection failed. Check your internet connection.")
        except requests.exceptions.Timeout:
            print("[ERROR] Request timed out.")
        except requests.exceptions.HTTPError as e:
            print(f"[ERROR] HTTP error occurred: {e}")
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Unexpected API error: {e}")

        # Wait before retrying
        if attempt < MAX_RETRIES:
            print(f"[API] Retrying in {RETRY_DELAY} seconds...")
            time.sleep(RETRY_DELAY)
        else:
            print("[ERROR] All retry attempts failed. Exiting.")
            return None


#Insert Data into SQLite 
def insert_data(conn, records):
    """
    Parses and inserts each sales record into the sales_data table.
    Maps API field names to database column names as per assessment requirement.
    Skips invalid records and logs errors without stopping the whole process.
    """
    inserted = 0
    skipped  = 0

    for record in records:
        try:
            conn.execute("""
                INSERT INTO sales_data (
                    receipt_number,
                    sale_date,
                    transaction_time,
                    sale_amount,
                    tax_amount,
                    discount_amount,
                    round_off,
                    net_sale,
                    payment_mode,
                    order_type,
                    transaction_status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                record.get("Receipt number"),               # Transaction ID
                record.get("Receipt Date"),                 # Sale Date
                record.get("Transaction Time"),             # Transaction Time
                float(record.get("Invoice amount")  or 0), # Sale Amount
                float(record.get("Tax amount")      or 0), # Tax Amount
                float(record.get("Discount amount") or 0), # Discount Amount
                float(record.get("Round Off")       or 0), # Round Off
                float(record.get("Net sale")        or 0), # Final Sale Amount
                record.get("Payment Mode"),                 # Payment Mode
                record.get("Order Type"),                   # Order Type
                record.get("Transaction status"),           # SALE or RETURN
            ))
            inserted += 1

        except Exception as e:
            print(f"[DB] Skipped a record due to error: {e}")
            skipped += 1

    conn.commit()
    print(f"[DB] {inserted} records inserted successfully.")
    if skipped > 0:
        print(f"[DB] {skipped} records skipped due to errors.")


#Main
def main():
    """
    Main function that coordinates:
    1. Fetching data from the API
    2. Extracting records from the response
    3. Storing records into the SQLite database
    """

    #Fetch from API
    raw_data = fetch_sales_data()
    if not raw_data:
        print("[MAIN] No data received. Exiting.")
        return

    #Extract list of records from API response
    records = None
    for key, value in raw_data.items():
        if isinstance(value, list):
            records = value
            break

    if not records:
        print("[MAIN] No records found in API response.")
        return

    print(f"[MAIN] Total records fetched: {len(records)}")

    #Store into SQLite database
    try:
        with sqlite3.connect(DB_NAME) as conn:
            create_table(conn)
            insert_data(conn, records)
        print(f"[MAIN] Done! Data saved to '{DB_NAME}'")

    except sqlite3.Error as e:
        print(f"[ERROR] Database error: {e}")

if __name__ == "__main__":
    main()