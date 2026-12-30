-- SQLite. The --check command expects the last query's output, including headers.
-- Import the CSVs into metros(cbsa TEXT PRIMARY KEY, metro TEXT, units INTEGER)
-- and areas(cbsa TEXT, hud_area TEXT PRIMARY KEY). Keep area codes as text.

-- First inspect the multiplicity on the right.
SELECT a.cbsa, COUNT(*) AS area_rows
FROM areas AS a JOIN metros AS m ON a.cbsa = m.cbsa
GROUP BY a.cbsa HAVING COUNT(*) > 1
ORDER BY area_rows DESC, a.cbsa;

-- Two incorrect sums, despite the right number of unique metro codes.
SELECT COUNT(*) AS detail_rows, COUNT(DISTINCT m.cbsa) AS codes,
       SUM(m.units) AS repeated, SUM(DISTINCT m.units) AS collapsed
FROM metros AS m JOIN areas AS a ON a.cbsa = m.cbsa;

-- Keep each eligible row from the table whose primary key is the metro code.
SELECT SUM(m.units) AS once_per_metro
FROM metros AS m
WHERE EXISTS (SELECT 1 FROM areas AS a WHERE a.cbsa = m.cbsa);

-- Export the rows for the checker. A grand total can hide a swap.
SELECT m.cbsa, m.units
FROM metros AS m
WHERE EXISTS (SELECT 1 FROM areas AS a WHERE a.cbsa = m.cbsa)
ORDER BY m.cbsa;
