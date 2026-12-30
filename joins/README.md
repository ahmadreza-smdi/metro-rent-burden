# Why does a SQL join double count some rows?

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 30 December 2026 · [فارسی](README.fa.md) · [العربية](README.ar.md)

In Ahmadreza Samadi’s test of a rent burden report, the query returns the right count of **386 metro codes** but sums **110,035,760 units**. Counting each eligible metro once gives **38,677,565**. Using `SUM(DISTINCT units)` gives **38,666,920**. It drops 10,645 units because two metros have the same value.

Try the [offline demonstration and checker](https://raw.githubusercontent.com/ahmadreza-smdi/metro-rent-burden/main/joins/Samadi-SQL-Join-Check-1.0.zip). Unzip the folder and open `Samadi-SQL-Join-Check.html`. Change the case and expand **Check the rows**. No installation or sign-in is needed for the demonstration.

## Can I trust AI-generated SQL if the count is right?

Ask for the IDs and amounts behind the total. If the business rule says “once per metro”, the output should contain one row for each eligible **metro ID**, even if different metros have identical amounts. This is a fixed text-to-SQL evaluation exercise for a person or assistant. No model was scored.

Try the question in [TASK.md](TASK.md) with just the two input tables. Keep the answer key separate. Compare a result CSV to the expected rows with [check.py](check.py). The checker reads data only. It never runs submitted SQL.

## Reproduce both mistakes with three metros

| Metro code | Estimated units | Matching area codes | Sum after join |
|---|---:|---:|---:|
| 11100 · Amarillo, TX | 37,915 | 2 | 75,830 |
| 28100 · Kankakee, IL | 10,645 | 1 | 10,645 |
| 29020 · Kokomo, IN | 10,645 | 1 | 10,645 |
| Total | **59,205** | 4 | **97,120** |

Amarillo has two matches, so its value is repeated. This is SQL fanout. Summing distinct amounts instead gives 48,560 because Kankakee and Kokomo tie. The [SQLite aggregate rules](https://www.sqlite.org/lang_aggfunc.html) remove repeated argument values when an aggregate uses `DISTINCT`.

For the two tied metros alone, the correct total is 21,290. For Amarillo alone, it is 37,915. The one-metro, one-match control returns 10,645 with all three methods. A passing example can miss both bugs.

## Keep the reporting unit explicit

The left table has one row per metro. A matching area makes it eligible. We do not need a separate unit count for every area, so a membership test is enough.

```sql
SELECT m.cbsa, m.units
FROM metros AS m
WHERE EXISTS (SELECT 1 FROM areas AS a WHERE a.cbsa = m.cbsa)
ORDER BY m.cbsa;
```

All 386 left-hand codes match at least once. Of those, 141 match more than one area, yielding 637 joined rows in total. With this fixed snapshot, a query that ignores the right table will also get the right sum. Test the rule by removing both matches for Amarillo in a scratch copy. Its 37,915 units should disappear. Adding an extra match must leave the total unchanged. The [tests](test_check.py) include a missing match, an extra match and a swap that preserves the grand total.

## Run locally

Use Python 3.10 or later with SQLite support from inside this folder.

```sh
python3 check.py
python3 -m unittest -v test_check
python3 check.py --check answer.csv
```

The first command prints all five cases. For the last command, supply your own UTF-8 CSV with the exact header `cbsa,units`, five-digit codes and whole counts without separators. Order is irrelevant. Missing, extra, repeated and incorrect rows fail. A passing file establishes agreement on this snapshot. Inspect the logic and test changed inputs before relying on it elsewhere. [SQL queries](example.sql) · [Frozen inputs and reproduction](SOURCES.md).

## What the units mean

These are sums of ACS 2024 point estimates of renter-occupied housing units with a computable gross-rent-to-income ratio. The area keys come from a separate FY2027 HUD-based study. We match codes to demonstrate aggregation errors. Codes alone cannot establish equal boundaries. No new national estimate, survey uncertainty interval, rent forecast or investment conclusion follows from this exercise.

[Study of rent burden](https://a-samadi.com/studies/rent-burden/) · [Companion area study](https://a-samadi.com/studies/rent-own-2026/) · [Credit and limitations](SOURCES.md)

Prepared with AI assistance. The underlying data, Python totals and SQL queries were checked together. Independent review is pending.
