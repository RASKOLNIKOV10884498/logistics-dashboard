import unittest
from decimal import Decimal

import duckdb

from build import FLAGS, ROOT, build, load


class FreightTests(unittest.TestCase):
    def test_source(self):
        rows = load()
        self.assertEqual(len(rows), 2000)
        self.assertEqual(sum(r["status"] == "Delayed" for r in rows), 199)
        self.assertEqual(sum(bool(r["flags"]) for r in rows), 88)
        self.assertEqual([sum(f in r["flags"] for r in rows) for f in FLAGS], [41, 32, 16, 1])
        priced = [r for r in rows if r["cents"] is not None]
        self.assertEqual(sum(r["cents"] for r in priced), 40191157)
        self.assertEqual(sum(r["miles"] for r in priced), 2504749)

    def test_sql(self):
        with duckdb.connect() as db:
            statements = db.extract_statements((ROOT / "analysis.sql").read_text())
            db.execute(statements[0])
            self.assertEqual(db.execute(statements[1]).fetchone(),
                             (2000, 1959, Decimal("401911.57"), 2504749, 0.16, 199, 88))
            self.assertEqual(db.execute(statements[2]).fetchone()[:4], ("DHL", 281, 39, 13.88))
            self.assertEqual(len(db.execute(statements[3]).fetchall()), 10)

    def test_published_snapshot(self):
        page = build()
        self.assertEqual(page, (ROOT / "docs/index.html").read_text())
        self.assertNotIn("<script src=", page)
        self.assertNotIn("SHP-", page)
