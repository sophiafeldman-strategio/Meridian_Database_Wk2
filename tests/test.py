import sqlite3


def test_table_creation():
    ''' 
    Test the creation of the trades table by checking first row and printing the count of rows
    '''
    conn = sqlite3.connect('meridian_trades.db')
    cursor = conn.cursor()
    cursor.execute('''
       SELECT * FROM trades
        ''')
    print(cursor.fetchone())
    cursor.execute('''
        SELECT COUNT(*) FROM trades
    ''')
    print(cursor.fetchone()[0])
    conn.close()


if __name__ == "__main__":
    test_table_creation()