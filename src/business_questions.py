import sqlite3
# How many data points are there?
# How many duplicate trade ids are there?
# How many equity entries are there?
# How are they split?

def count_rows():
    conn = sqlite3.connect('meridian_trades.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT COUNT(*) FROM trades
    ''')
    return cursor.fetchone()[0] # return the count of data points

def count_duplicate_trade_ids():
    conn = sqlite3.connect('meridian_trades.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT COUNT(DISTINCT trade_id) FROM trades
    ''')
    return cursor.fetchone()[0] # return the count of duplicate trade ids

def count_equity_entries():
    conn = sqlite3.connect('meridian_trades.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT COUNT(*)FROM trades as equity_count
        WHERE instrument_type = 'Equity'
        ''')
    return cursor.fetchone()[0] # return the count of equity entries

def count_equity_traded_greater_than_100000():
    conn = sqlite3.connect('meridian_trades.db')
    cursor = conn.cursor()
    cursor.execute('''
    SELECT COUNT(trade_id) FROM trades as equity_traded
    WHERE equity_traded.instrument_type = 'Equity'
    AND equity_traded.quantity * equity_traded.price > 100000
    ''')
    return cursor.fetchone()[0] # return the count of equity traded greater than $100,000

def create_business_questions_report():
    with open('business_questions_report.md', 'w') as file:
        file.write("## Business Questions Report from Meridian Trades Database \n")
        file.write(f"## How many rows are in the trades table: `{count_rows()}`\n")
        file.write(f"## How many duplicate trade ids are there: `{count_duplicate_trade_ids()}`\n")
        file.write(f"## How many equity entries are there: `{count_equity_entries()}`\n")
        file.write(f"## How many equity entries have a total amount traded (quantity * price) greater than $100,000: `{count_equity_traded_greater_than_100000()}`\n")
        print("Buisiness questions report created and saved to business_questions_report.md")

if __name__ == "__main__":
    print(count_rows())
    print(count_duplicate_trade_ids())
    print(count_equity_entries())
    print(count_equity_traded_greater_than_100000())