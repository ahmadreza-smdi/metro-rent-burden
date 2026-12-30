"""Recreate and compare the two projections in memory from the published snapshots."""
import argparse
from collections import Counter
import csv
import hashlib
import io
from pathlib import Path

from check import DIGESTS, HERE

INPUTS = {
    'metro-rent-burden-2024.csv': '53dd8b93c8b464c8bd7623b464dfea70589cc67837cbe2fe1043d5a52fadf9e4',
    'hud-area-scenarios.csv': '197ca1b421fbe9a0d3860c9cb551f982b4e1515e92458381eefb39e96019c7b0',
    'metro-scenarios.csv': 'd98caa754bc820597b8bcfb6ba91d02955004289881368d56fc0ade584e379e4',
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def project(folder):
    def read(name):
        raw = (folder / name).read_bytes().replace(b'\r\n', b'\n')
        require(hashlib.sha256(raw).hexdigest() == INPUTS[name], 'Unexpected input ' + name)
        return list(csv.DictReader(io.StringIO(raw.decode('utf-8'), newline=''), strict=True))

    population, detail, coverage = map(read, INPUTS)
    rows = []
    for row in population:
        count = int(row['B25070_E001']) - int(row['B25070_E011'])
        require(row['status'] == 'ok' and count == int(row['computable_units']), 'Recheck denominator')
        rows.append((row['cbsa_code'], row['metro_name'], count))
    keys = {(r['cbsa'], r['hud_area_code']) for r in detail}
    counts = Counter(k for k, _ in keys)
    for scenario in ('illustrative-cash', 'illustrative-financed', 'illustrative-stress'):
        group = [(r['cbsa'], r['hud_area_code']) for r in detail if r['scenario'] == scenario]
        require(set(group) == keys and len(group) == len(keys) == 649, 'Different area lists')
        control = {r['cbsa']: int(r['hud_area_count']) for r in coverage if r['scenario'] == scenario}
        require(counts == control and len(counts) == 393, 'Different metro counts')
    require(len(rows) == len({row[0] for row in rows}) == 386, 'Check source IDs')
    require(all(row[0] in counts for row in rows), 'Expected a matching code')
    return {'metros.csv': [('cbsa', 'metro', 'units'), *sorted(rows)],
            'areas.csv': [('cbsa', 'hud_area'), *sorted(keys)]}


def verify(folder):
    for name, content in project(folder).items():
        raw = io.StringIO(newline='')
        csv.writer(raw, lineterminator='\n').writerows(content)
        actual = raw.getvalue().encode('utf-8')
        require(hashlib.sha256(actual).hexdigest() == DIGESTS[name], 'Unexpected projection ' + name)
        require(actual == (HERE / name).read_bytes(), 'Exercise copy changed ' + name)
        print(f'{name} matched {len(content)-1} records.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source_folder', type=Path)
    try:
        verify(parser.parse_args().source_folder)
    except (OSError, ValueError, csv.Error) as exc:
        raise SystemExit(f'Check failed. {exc}') from None
