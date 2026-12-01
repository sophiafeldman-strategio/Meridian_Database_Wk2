import csv
import sqlite3


def create_trades_table(cursor):
    ''' To create the trades table in the database. '''
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            trade_id TEXT,
            instrument_id TEXT,
            instrument_type TEXT CHECK (instrument_type IN ('Equity', 'ETF', 'Bond')),
            trade_date DATE,
            buyer TEXT,
            seller TEXT,
            quantity FLOAT,
            price FLOAT,
            trade_status TEXT CHECK (trade_status IN ('EXECUTED', 'SETTLED', 'CANCELLED', 'PENDING', 'REJECTED'))
        )
    ''')
    # trade_id repeats so it can't be the primary key for the database
    # To ensure duplicate trades are not added to the database, unique key is created on the trade_id, instrument_id, instrument_type, trade_date, buyer, seller, quantity, price, trade_status (whole trade row is unique)
    # Prevents csv from being uploaded twice
    cursor.execute('''
        CREATE UNIQUE INDEX IF NOT EXISTS trades_row_unique ON trades (
            trade_id,
            instrument_id,
            instrument_type,
            trade_date,
            buyer,
            seller,
            quantity,
            price,
            trade_status
        )
    ''')

def create_reference_table(cursor):
    ''' Meridian reference for instrument_id table from data_info/meridian_reference_data.csv. Primary key instrument_id matches trades.instrument_id. '''
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reference_data (
            instrument_id TEXT PRIMARY KEY REFERENCES trades(instrument_id),
            instrument_name TEXT,
            asset_class TEXT,
            instrument_type TEXT,
            trading_venue TEXT,
            issuer TEXT,
            currency TEXT,
            status TEXT
        )
    ''')

def import_reference_data(cursor, file_path):
    ''' Load meridian_reference_data.csv. Skips an instrument_id that is already stored. '''
    inserted = 0
    with open(file_path, 'r') as file:
        for row in csv.DictReader(file):
            try:
                cursor.execute('''
                    INSERT INTO reference_data (
                        instrument_id, instrument_name, asset_class, instrument_type,
                        trading_venue, issuer, currency, status
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    row["instrument_id"],
                    row["instrument_name"],
                    row["asset_class"],
                    row["instrument_type"],
                    row["trading_venue"],
                    row["issuer"],
                    row["currency"],
                    row["status"],
                ))
                inserted += 1
            except sqlite3.IntegrityError as error:
                if "UNIQUE constraint failed" in str(error):
                    continue
                raise
    return inserted

def import_trades_from_csv(cursor, file_path):
    ''' To import trades from a CSV file into the database.
    Args:
        cursor: The cursor object to execute the SQL commands.
        file_path: The path to the CSV file to import.
    Returns:
        int: The number of trades added to the database.
    '''
    inserted = 0 # for user printing purposes
    with open(file_path, 'r') as file:
        reader = csv.reader(file)
        next(reader) # skip header row
        for row in reader:
            if add_trade(cursor, row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8]):
                inserted += 1
    return inserted 

def add_trade(cursor, trade_id, instrument_id, instrument_type, trade_date, buyer, seller, quantity, price, trade_status):
    ''' To add a trade to the database. Checks if the trade already exists before adding to database. (For later implementation, not used yet)'''
    try:
        cursor.execute('''
            INSERT INTO trades (trade_id, instrument_id, instrument_type, trade_date, buyer, seller, quantity, price, trade_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (trade_id, instrument_id, instrument_type, trade_date, buyer, seller, quantity, price, trade_status))
        return True
    except sqlite3.IntegrityError as error:
        if "UNIQUE constraint failed" in str(error):
            return False
        raise

def delete_table(cursor):
    cursor.execute('DROP TABLE IF EXISTS trades')