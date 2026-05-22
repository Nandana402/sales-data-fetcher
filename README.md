# Sales Data Fetcher

A Python script that fetches daily sales data from the PetPooja API
and stores it in a local SQLite database.

## Project Structure

sales-data-fetcher/
├── fetch_sales.py    # Main script
├── sales_data.db     # SQLite database (auto-generated)
├── .env              # API credentials (not pushed to GitHub)
├── .gitignore        # Git ignore rules
└── README.md         # This file

## Requirements

- Python 3.x
- requests
- python-dotenv

## Installation

1. Clone this repository:
         #git clone https://github.com/YOUR_USERNAME/sales-data-fetcher.git
cd sales-data-fetcher

2. Install dependencies:
        #pip install requests python-dotenv

3. Create a `.env` file in the project folder:
        APP_KEY=your_app_key
        APP_SECRET=your_app_secret
        ACCESS_TOKEN=your_access_token
        REST_ID=your_rest_id

## How to Run
        python fetch_sales.py


The database `sales_data.db` will be created automatically.

## Database Table — `sales_data`

| Column             | Type    | Description              |
|--------------------|---------|--------------------------|
| id                 | INTEGER | Auto increment primary key |
| receipt_number     | TEXT    | Transaction ID           |
| sale_date          | TEXT    | Date of sale             |
| transaction_time   | TEXT    | Time of transaction      |
| sale_amount        | REAL    | Invoice amount           |
| tax_amount         | REAL    | Tax charged              |
| discount_amount    | REAL    | Discount applied         |
| round_off          | REAL    | Round off amount         |
| net_sale           | REAL    | Final sale amount        |
| payment_mode       | TEXT    | Cash / Card / UPI        |
| order_type         | TEXT    | Dine-in / Takeaway       |
| transaction_status | TEXT    | SALE or RETURN           |

## Features

- Fetches data from PetPooja API
- Stores data in SQLite database
- Retry mechanism — retries 3 times on API failure
- Environment variables for secure credential storage