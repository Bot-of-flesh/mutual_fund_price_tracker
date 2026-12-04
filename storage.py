import sqlite3


def init_db(db_path):
    conn = sqlite3.connect(db_path)
    
    try:
        cur = conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS fund_prices(
            fund_code TEXT  NOT NULL,
            valuation_date TEXT  NOT NULL,
            price INTEGER NOT NULL,
            fetch_date TEXT NOT NULL,
            UNIQUE(fund_code, valuation_date)
            )        
        """)
        conn.commit()
    finally:
        conn.close()

def save_price(db_path, fund_code, price_record, fetch_date):
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        cur.execute("""INSERT INTO fund_prices(fund_code, valuation_date, price, fetch_date) 
        VALUES(?, ?, ?, ?) 
        ON CONFLICT(fund_code, valuation_date)
        DO UPDATE SET
        price = excluded.price,
        fetch_date = excluded.fetch_date
        """,                
        (fund_code, price_record["valuation_date"], price_record["price"], fetch_date))
        conn.commit()
    finally:
        conn.close()

def load_price_history(db_path, fund_code):
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        cur.execute("""SELECT valuation_date, price, fetch_date 
        FROM fund_prices
        WHERE fund_code == ?
        ORDER BY valuation_date ASC
        """,
        (fund_code,))
        rows = cur.fetchall()
        price_records = []
        for row in rows:
            price_record= {"valuation_date": row[0], "price": row[1], "fetch_date": row[2]}
            price_records.append(price_record)
        return price_records
    finally:
        conn.close()

if __name__ == "__main__":
    init_db('data/runtime/fund_prices.db')
    

