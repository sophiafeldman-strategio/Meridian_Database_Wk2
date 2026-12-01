import sqlite3
from pathlib import Path

from create_populate_tables import (
    create_trades_table,
    create_reference_table,
    import_trades_from_csv,
    import_reference_data,
)
from business_questions import create_business_questions_report

csv_file = Path('src/data/meridian_trades_small.csv')
reference_file = Path('src/data/data_info/meridian_reference_data.csv')


def main():
    conn = sqlite3.connect('meridian_trades.db')
    cursor = conn.cursor()
    try:
        create_trades_table(cursor)
        create_reference_table(cursor)
        conn.commit()
        print("Tables created successfully")
        if csv_file.exists():
            inserted = import_trades_from_csv(cursor, csv_file)
            conn.commit()
            print(f"Added {inserted} trade rows.")
        else:
            print(f"CSV file {csv_file.name} does not exist")
        if reference_file.exists():
            reference_rows = import_reference_data(cursor, reference_file)
            conn.commit()
            print(f"Added {reference_rows} reference rows.")
        else:
            print(f"CSV file {reference_file.name} does not exist")
        try: 
            create_business_questions_report()
            print(f"Business questions report created successfully at output/business_questions_report.md")
        except Exception as e:
            print(f"Error creating business questions report: {e}")

    except sqlite3.Error as e:
        print(f"Error loading database: {e} line {e.__traceback__.tb_lineno}")
    except Exception as e:
        print(f"Error creating business questions report: {e} line {e.__traceback__.tb_lineno}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
