import sqlite3

from database import create_table, import_trades_from_csv
from business_questions import create_business_questions_report
import pathlib
csv_file = pathlib.Path('src/data/meridian_trades_small.csv')

def main():
    conn = sqlite3.connect('meridian_trades.db')
    cursor = conn.cursor()
    try:
        create_table(cursor)
        conn.commit()
        print("Table created successfully")
    except sqlite3.Error as e:
        print(f"Error creating table: {e}")
    try:
        if csv_file.exists():
            inserted = import_trades_from_csv(cursor, csv_file)
            conn.commit()
            print(f"Added {inserted} rows.")
        else:
            print(f"CSV file {csv_file.name} does not exist")
    except sqlite3.Error as e:
        print(f"Error importing trades: {e}")
    try:
        create_business_questions_report()
    except Exception as e:
        print(f"Error creating business questions report: {e}")
        conn.close()

if __name__ == "__main__":
    main()
