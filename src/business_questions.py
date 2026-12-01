import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

OUTPUT_DIR = Path("output")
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

def count_reference_rows():
    ''' Count of rows in the reference_data table. '''
    conn = sqlite3.connect('meridian_trades.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT COUNT(*) FROM reference_data
    ''')
    return cursor.fetchone()[0]

def count_duplicate_trade_ids():
    ''' Count of duplicate trade ids in the trades table. '''
    conn = sqlite3.connect('meridian_trades.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT COUNT(DISTINCT trade_id) FROM trades
    ''')
    return cursor.fetchone()[0] # return the count of duplicate trade ids

def count_equity_entries():
    ''' Count of equity entries in the trades table. '''
    conn = sqlite3.connect('meridian_trades.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT COUNT(*)FROM trades as equity_count
        WHERE instrument_type = 'Equity'
        ''')
    return cursor.fetchone()[0] # return the count of equity entries

def count_equity_traded_greater_than_100000():
    ''' Count of equity trades greater than $100,000 in the trades table. '''
    conn = sqlite3.connect('meridian_trades.db')
    cursor = conn.cursor()
    cursor.execute('''
    SELECT COUNT(trade_id) FROM trades as equity_traded
    WHERE equity_traded.instrument_type = 'Equity'
    AND equity_traded.quantity * equity_traded.price > 100000
    ''')
    return cursor.fetchone()[0] # return the count of equity traded greater than $100,000

def _dollars_in_millions(value, _position):
    ''' Helper function: Convert dollars to millions instead of scientific notation '''
    millions = value / 1_000_000 # convert dollars to millions
    if abs(millions) < 0.05:
        return "$0" # if the value is less than $50,000, return $0
    return f"${millions:.0f}M"

def plot_trade_size_distribution(amounts, title, filename):
    ''' Histogram of trade amounts (quantity × price). The dashed line marks $100,000. '''
    figure, axis = plt.subplots(figsize=(9, 5))
    counts, _bins, patches = axis.hist(
        amounts,
        bins=14,
        color="#1a5269",
        edgecolor="white",
        linewidth=0.9,
    )
    axis.axvline(
        100_000,
        color="#c44536",
        linestyle="--",
        linewidth=1.6,
        label="$100,000",
    )
    for count, patch in zip(counts, patches):
        height = patch.get_height()
        if height <= 0:
            continue
        axis.text(
            patch.get_x() + patch.get_width() / 2,
            height,
            f"{int(count)}",
            ha="center",
            va="bottom",
            fontsize=8,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.4, "alpha": 0.85},
        )
    axis.set_ylim(0, max(counts) * 1.18)
    axis.set_title(title)
    axis.set_xlabel("Trade amount (quantity × price)")
    axis.set_ylabel("Number of trades")
    axis.xaxis.set_major_formatter(FuncFormatter(_dollars_in_millions))
    axis.yaxis.grid(True, linestyle="-", linewidth=0.6, color="#d0d0d0")
    axis.set_axisbelow(True)
    axis.legend()
    figure.tight_layout()
    figure.savefig(OUTPUT_DIR / filename)
    plt.close(figure)

def create_business_question_charts():
    ''' Creates charts for the business questions. Uses matplotlib to create the charts. '''
    OUTPUT_DIR.mkdir(exist_ok=True) # First run creates output dir, ok if exists already
    conn = sqlite3.connect("meridian_trades.db")
    cursor = conn.cursor()

#----- Count of rades by instrument type: Bar chart -----
    cursor.execute("""
        SELECT instrument_type, COUNT(*)
        FROM trades 
        GROUP BY instrument_type
    """)
    # instrument types can be "Equity", "ETF", "Bond", store in dict
    get_instrument_types = dict(cursor.fetchall())
    labels_instrument_types = ["Equity", "ETF", "Bond"]
    figure, axis = plt.subplots()
    trade_counts = [get_instrument_types.get(label) for label in labels_instrument_types]
    bars = axis.bar(
        labels_instrument_types,
        trade_counts,
        color=["#60b4bf", "#8f88c2", "#cc9756"],
        edgecolor="#2c2c2c",
        linewidth=0.8,
    )
    axis.bar_label(bars, fmt="%d", padding=4)
    axis.set_ylim(0, max(trade_counts) * 1.15)
    axis.set_title("How are trades split by instrument type?")
    axis.set_xlabel("Instrument type")
    axis.set_ylabel("Number of trades")
    axis.yaxis.grid(True, linestyle="-", linewidth=0.6, color="#d0d0d0")
    axis.set_axisbelow(True)
    axis.legend(bars, labels_instrument_types)
    figure.tight_layout()
    figure.savefig(OUTPUT_DIR / "instrument_id_counts.png")
    plt.close(figure)

# ----- Equity trade size: Histogram -----
    cursor.execute("""
        SELECT quantity * price
        FROM trades
        WHERE instrument_type = 'Equity'
    """)
    equity_amounts = [row[0] for row in cursor.fetchall()]
    plot_trade_size_distribution(equity_amounts, "How large are the equity trades?", "equity_trade_amounts.png")

# ----- All trade sizes: same histogram, every trade -----
    cursor.execute("""
        SELECT quantity * price
        FROM trades
    """)
    all_amounts = [row[0] for row in cursor.fetchall()]
    plot_trade_size_distribution(all_amounts, "How are all trade sizes distributed?", "trade_size_distribution.png")

# ----- Trade status: Bar chart -----
    cursor.execute("""
        SELECT trade_status, COUNT(*)
        FROM trades
        GROUP BY trade_status
    """)
    status_counts = dict(cursor.fetchall())
    status_labels = ["EXECUTED", "SETTLED", "PENDING", "CANCELLED", "REJECTED"]
    status_values = [status_counts.get(label, 0) for label in status_labels]
    figure, axis = plt.subplots()
    status_bars = axis.bar(
        status_labels,
        status_values,
        color="#1a5269",
        edgecolor="white",
        linewidth=0.9,
    )
    axis.bar_label(status_bars, fmt="%d", padding=4)
    axis.set_ylim(0, max(status_values) * 1.15)
    axis.set_title("How are trades split by status?")
    axis.set_xlabel("Trade status")
    axis.set_ylabel("Number of trades")
    axis.yaxis.grid(True, linestyle="-", linewidth=0.6, color="#d0d0d0")
    axis.set_axisbelow(True)
    figure.tight_layout()
    figure.savefig(OUTPUT_DIR / "trade_status.png")
    plt.close(figure)

# ----- Trading venue: Pie chart -------------
    venue_labels = ["NYSE", "NASDAQ", "NYSE Arca", "OTC"]
    cursor.execute("""
        SELECT reference_data.trading_venue, COUNT(*)
        FROM trades
        JOIN reference_data ON trades.instrument_id = reference_data.instrument_id
        GROUP BY reference_data.trading_venue
    """)
    venue_counts = dict(cursor.fetchall())
    venue_values = [venue_counts.get(label, 0) for label in venue_labels]
    conn.close()
    figure, axis = plt.subplots()
    axis.pie(
        venue_values,
        labels=venue_labels,
        autopct="%1.1f%%",
        colors=["#796691", "#669191", "#691023", "#deab68"],
    )
    axis.set_title("How are trades split by trading venue?")
    figure.tight_layout()
    figure.savefig(OUTPUT_DIR / "trading_venues.png")
    plt.close(figure)

# ----- Create business questions report -----------
def create_business_questions_report():
    ''' Uses generated charts and writes to a markdown file in the output directory.'''
    create_business_question_charts()
    rows = count_rows()
    reference_rows = count_reference_rows()
    distinct_trade_ids = count_duplicate_trade_ids()
    equity_entries = count_equity_entries()
    large_equity_trades = count_equity_traded_greater_than_100000()
    report_path = OUTPUT_DIR / "business_questions_report.md"
    with open(report_path, "w") as file:
        file.write("# Meridian trades summary\n\n")
        file.write("This summary answers five business questions about the trades supplied in the file Meridian_trades_small.csv.\n\n")
        file.write("## Snapshot of the data\n\n")
        file.write("| Question | Result |\n")
        file.write("| --- | ---: |\n")
        file.write(f"| Rows in the trades table | {rows:,} |\n")
        file.write(f"| Rows in the reference_data table | {reference_rows:,} |\n")
        file.write(f"| Distinct trade IDs | {distinct_trade_ids:,} |\n")
        file.write(f"| Equity trades | {equity_entries:,} |\n")
        file.write(f"| Equity trades over $100,000 | {large_equity_trades:,} |\n\n")
        file.write("Some trade IDs are reused, so the number of distinct IDs is lower than the number of rows.\n\n")
        file.write("## How are trades split by instrument type?\n\n")
        file.write("Equity is the largest group. ETFs and bonds make up the rest of the book.\n\n")
        file.write("![How are trades split by instrument type?](instrument_id_counts.png)\n\n")
        file.write("## How large are the equity trades?\n\n")
        file.write("Each bar is the number of equity trades in that dollar range (`quantity` × `price`). Amounts are labeled in millions of dollars. The dashed line in the legend marks $100,000, which sits close to zero because most equity trades are much larger. Bars left of zero are trades with a negative price.\n\n")
        file.write("![How large are the equity trades?](equity_trade_amounts.png)\n\n")
        file.write("## How are all trade sizes distributed?\n\n")
        file.write("Same chart as equity trade size, using every trade. Each bar is the number of trades in that dollar range (`quantity` × `price`).\n\n")
        file.write("![How are all trade sizes distributed?](trade_size_distribution.png)\n\n")
        file.write("## How are trades split by status?\n\n")
        file.write("Statuses are close to even across executed, settled, pending, cancelled, and rejected trades.\n\n")
        file.write("![How are trades split by status?](trade_status.png)\n\n")
        file.write("## How are trades split by trading venue?\n\n")
        file.write("Venue comes from the reference_data table, joined on instrument_id. Trades with a blank instrument ID are not included.\n\n")
        file.write("![How are trades split by trading venue?](trading_venues.png)\n")
    print(f"Report saved to {report_path}")

if __name__ == "__main__":
    create_business_questions_report()