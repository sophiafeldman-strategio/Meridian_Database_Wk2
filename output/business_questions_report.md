# Meridian trades summary

This summary answers five business questions about the trades supplied in the file Meridian_trades_small.csv.

## Snapshot of the data

| Question | Result |
| --- | ---: |
| Rows in the trades table | 1,000 |
| Rows in the reference_data table | 30 |
| Distinct trade IDs | 952 |
| Equity trades | 456 |
| Equity trades over $100,000 | 440 |

Some trade IDs are reused, so the number of distinct IDs is lower than the number of rows.

## How are trades split by instrument type?

Equity is the largest group. ETFs and bonds make up the rest of the book.

![How are trades split by instrument type?](instrument_id_counts.png)

## How large are the equity trades?

Each bar is the number of equity trades in that dollar range (`quantity` × `price`). Amounts are labeled in millions of dollars. The dashed line in the legend marks $100,000, which sits close to zero because most equity trades are much larger. Bars left of zero are trades with a negative price.

![How large are the equity trades?](equity_trade_amounts.png)

## How are all trade sizes distributed?

Same chart as equity trade size, using every trade. Each bar is the number of trades in that dollar range (`quantity` × `price`).

![How are all trade sizes distributed?](trade_size_distribution.png)

## How are trades split by status?

Statuses are close to even across executed, settled, pending, cancelled, and rejected trades.

![How are trades split by status?](trade_status.png)

## How are trades split by trading venue?

Venue comes from the reference_data table, joined on instrument_id. Trades with a blank instrument ID are not included.

![How are trades split by trading venue?](trading_venues.png)
