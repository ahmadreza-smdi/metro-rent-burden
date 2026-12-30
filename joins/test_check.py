"""Run in the joins folder with python3 -m unittest -v test_check."""
import csv
import io
import tempfile
from pathlib import Path
import unittest

import check


class Exercise(unittest.TestCase):
    def setUp(self):
        self.db = check.load()
        self.addCleanup(self.db.close)
        self.expected = dict(self.db.execute(check.ELIGIBLE))

    def test_examples(self):
        truth = [(637, 386, 110035760, 38666920, 38677565),
                 (2, 2, 21290, 10645, 21290),
                 (2, 1, 75830, 37915, 37915),
                 (4, 3, 97120, 48560, 59205),
                 (1, 1, 10645, 10645, 10645)]
        for group, values in zip(check.CASES.values(), truth, strict=True):
            with self.subTest(group=group):
                self.assertEqual(check.compare(self.db, group), values)

    def test_coverage(self):
        self.assertEqual(len(self.expected), 386)
        self.assertEqual(self.db.execute('SELECT count(*), count(DISTINCT cbsa) FROM areas').fetchone(),
                         (649, 393))
        self.assertEqual(self.db.execute('SELECT count(*) FROM areas WHERE cbsa NOT IN '
                                         '(SELECT cbsa FROM metros)').fetchone(), (12,))

    def test_published_sql(self):
        sql = (check.HERE / 'example.sql').read_text(encoding='utf-8')
        results = [list(self.db.execute(x)) for x in sql.split(';') if x.strip()]
        self.assertEqual(len(results), 4)
        self.assertEqual(len(results[0]), 141)
        self.assertEqual(results[1], [(637, 386, 110035760, 38666920)])
        self.assertEqual(results[2], [(38677565,)])
        self.assertEqual(results[3], sorted(self.expected.items()))

    def test_one_missing_from_right(self):
        self.db.execute("DELETE FROM areas WHERE cbsa='28100'")
        self.assertEqual(check.compare(self.db)[-1], 38677565 - 10645)
        with self.assertRaises(ValueError):
            check.compare(self.db, ('28100', '29020'))

    def test_extra_area_does_not_change_eligibility(self):
        self.db.execute("INSERT INTO areas VALUES('28100','test')")
        self.assertEqual(check.compare(self.db), (638, 386, 110046405, 38666920, 38677565))

    def test_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            for file in check.DIGESTS:
                (Path(tmp) / file).write_bytes(b'changed')
                with self.assertRaisesRegex(ValueError, 'File changed'):
                    check.frozen(Path(tmp), file)

    def submit(self, items):
        out = io.StringIO(newline='')
        csv.writer(out).writerows([('cbsa', 'units'), *items])
        out.seek(0)
        return check.assess(out, self.expected)

    def test_reorder(self):
        self.assertEqual(self.submit(reversed(list(self.expected.items()))), (386, 38677565))

    def test_swap_preserves_total(self):
        altered = self.expected.copy()
        altered['28100'], altered['11100'] = altered['11100'], altered['28100']
        self.assertEqual(sum(altered.values()), sum(self.expected.values()))
        with self.assertRaisesRegex(ValueError, 'Incorrect units'):
            self.submit(altered.items())

    def test_duplicate_replaces_equal_metro(self):
        altered = list(self.expected.items())
        altered[altered.index(('29020', 10645))] = ('28100', 10645)
        self.assertEqual(len(altered), 386)
        self.assertEqual(sum(u for k, u in altered), 38677565)
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            self.submit(altered)

    def test_missing_and_unknown(self):
        with self.assertRaisesRegex(ValueError, 'Missing'):
            self.submit(list(self.expected.items())[1:])
        with self.assertRaisesRegex(ValueError, 'Unexpected'):
            self.submit([('20580', 1)])

    def test_invalid_rows(self):
        for row in [('28100',), ('28100', 10645, ''), ('28100', '+10645'), ('28100', '=10645'),
                    ('28100', '10,645'), ('28100', ''), ('28100', '10645.0'), ('２８１００', 10645)]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                self.submit([row])

    def test_header(self):
        for s in ('', 'units,cbsa\n', 'cbsa,other\n', 'cbsa,units,extra\n'):
            with self.subTest(s=s), self.assertRaisesRegex(ValueError, 'Header'):
                check.assess(io.StringIO(s), self.expected)


if __name__ == '__main__':
    unittest.main()
