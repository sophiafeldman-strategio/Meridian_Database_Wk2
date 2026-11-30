# Database for Meridian trades data
This repository builds a SQLite database from `src/data/meridian_trades_small.csv` and answers a few questions about that data with SQL.

# Setup
From the project folder, create and activate a virtual environment, then install dependencies:

```bash
python3 -m venv .env
source .env/bin/activate
pip install -r requirements.txt
```

`sqlite3` is part of Python, so `requirements.txt` does not install any third-party packages.

# Usage
Create the database, load the CSV, and write the report:

```bash
python src/main.py
```

That creates `meridian_trades.db` in the project folder, loads the trades, and writes `business_questions_report.md`. The script prints how many rows were added. Run it again and it adds `0` rows, because a trade that is already stored is skipped.

To see the table in DBeaver, open `meridian_trades.db`, then open the `trades` table. In a SQL editor you can run:

```sql
SELECT COUNT(*) FROM trades;
```

Run the questions on their own with:

```bash
python src/business_questions.py
```

The report answers:

- How many rows are in the trades table
- How many duplicate trade ids are there
- How many equity entries are there
- How many equity entries have a total amount traded (`quantity * price`) greater than $100,000

# Tests
With the database already created, run:

```bash
python tests/test.py
```

It prints the first trade and the number of rows in `trades`.

# Author
Sophia Feldman [![GitHub](https://img.shields.io/badge/GitHub-181717?style=flat&logo=github&logoColor=white)](https://github.com/sophiafeldman-strategio)
