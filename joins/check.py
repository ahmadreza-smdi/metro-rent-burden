"""Verify the frozen join exercise or a result CSV. Python 3.10+ standard library."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
import re
import sqlite3

HERE = Path(__file__).resolve().parent
DIGESTS = {
    'areas.csv': 'f7af6e09dddedf43409dcb4cd834d55986e6a534ea43290992f3e8d34570999e',
    'metros.csv': 'db94692d06bdbe7b66f300d8a8a8c0128d002711d55349f56d172af3c70f84b7',
}
BASE = 'SELECT m.cbsa,m.units FROM metros m JOIN areas a ON a.cbsa=m.cbsa'
ELIGIBLE = ('SELECT m.cbsa,m.units FROM metros m '
            'WHERE EXISTS (SELECT 1 FROM areas a WHERE a.cbsa=m.cbsa)')
CASES = {
    'all': None,
    'same_amount': ('28100', '29020'),
    'two_areas': ('11100',),
    'three_metros': ('11100', '28100', '29020'),
    'single': ('28100',),
}


def frozen(root, name):
    raw = (root / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGESTS[name]:
        raise ValueError(f'File changed: {name}. Restore the two exercise CSVs.')
    return list(csv.reader(io.StringIO(raw.decode('utf-8'), newline=''), strict=True))[1:]


def load(root=HERE):
    """Use a new in-memory database. Never execute submitted code."""
    metros = frozen(root, 'metros.csv')
    areas = frozen(root, 'areas.csv')
    con = sqlite3.connect(':memory:')
    con.execute('CREATE TABLE metros(cbsa TEXT PRIMARY KEY, metro TEXT, units INTEGER NOT NULL)')
    con.execute('CREATE TABLE areas(cbsa TEXT NOT NULL, hud_area TEXT PRIMARY KEY)')
    con.executemany('INSERT INTO metros VALUES (?,?,?)', metros)
    con.executemany('INSERT INTO areas VALUES (?,?)', areas)
    con.execute('CREATE INDEX area_parent ON areas(cbsa)')
    return con


def compare(con, keys=None):
    if keys is not None and not keys:
        raise ValueError('Empty subset')
    where = '' if keys is None else ' WHERE cbsa IN (' + ','.join('?' for _ in keys) + ')'
    raw = con.execute(
        'SELECT count(*), count(DISTINCT cbsa), sum(units), sum(DISTINCT units) '
        'FROM (' + BASE + ')' + where, keys or ()
    ).fetchone()
    checked = con.execute('SELECT sum(units) FROM (' + ELIGIBLE + ')' + where, keys or ()).fetchone()[0]
    if checked is None or (keys is not None and raw[1] != len(set(keys))):
        raise ValueError('No matching area for one or more requested metro codes')
    return (*raw, checked)


def assess(stream, expected):
    """Check ID, multiplicity and integer value for each row, in any order."""
    rows = csv.reader(stream, strict=True)
    if next(rows, []) != ['cbsa', 'units']:
        raise ValueError('Header must be cbsa,units')
    seen = set()
    for line, row in enumerate(rows, 2):
        if len(row) != 2 or not re.fullmatch(r'[0-9]{5}', row[0]):
            raise ValueError(f'Invalid columns or code at row {line}')
        key, value = row
        if key in seen:
            raise ValueError(f'Duplicate CBSA {key}')
        if key not in expected:
            raise ValueError(f'Unexpected CBSA {key}')
        if not re.fullmatch(r'0|[1-9][0-9]{0,9}', value) or int(value) != expected[key]:
            raise ValueError(f'Incorrect units for CBSA {key}')
        seen.add(key)
    remaining = sorted(set(expected) - seen)
    if remaining:
        raise ValueError(f'Missing {len(remaining)} codes, beginning with {remaining[0]}')
    return len(seen), sum(expected.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', type=Path, help='A local result CSV with columns cbsa,units')
    args = parser.parse_args()
    con = load()
    try:
        if args.check is not None:
            with args.check.open(encoding='utf-8-sig', newline='') as stream:
                count, total = assess(stream, dict(con.execute(ELIGIBLE)))
            print(f'Matched {count} metro rows and {total:,} units on this snapshot.')
        else:
            print('case,joined_rows,metros,sum_after_join,sum_distinct_units,once_per_metro')
            for name, keys in CASES.items():
                print(name, *compare(con, keys), sep=',')
    finally:
        con.close()


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, csv.Error, sqlite3.Error) as error:
        raise SystemExit(f'Check failed. {error}') from None
