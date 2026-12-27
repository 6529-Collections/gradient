import unittest

from check import check_history, publication_rows, read
from distribution import ALL, FIRST, check_distribution, check_sale, replay, rows


class RecordTests(unittest.TestCase):
    def test_published_records(self):
        check_distribution()

    def test_publication_edits(self):
        deployment = read("deployments/mainnet.json")["deployment"]
        for key, value in (("utc", "2021-10-07T17:20:43Z"), ("block", "20000000"),
                           ("hash", "0x" + "1" * 64), ("index", "17")):
            with self.subTest(field=key):
                records = publication_rows()
                records[-1][key] = value
                with self.assertRaises(ValueError):
                    check_history(records, deployment, read("deployments/collection.json"))

    def test_transfer_chain(self):
        for key, value in (("sender", "0x" + "1" * 40), ("block", "26722320")):
            events = rows(ALL)
            events[-1][key] = value
            with self.assertRaises(ValueError):
                replay(events, rows(FIRST))
        first = rows(FIRST)
        first[0]["owner_at_block_26722319"] = first[0]["sender"]
        with self.assertRaisesRegex(ValueError, "final holder"):
            replay(rows(ALL), first)

    def test_dutch_refund_and_order(self):
        row = next(row for row in rows(FIRST) if row["token"] == "35")
        self.assertEqual(check_sale(row), 1224169907307609399)
        for key in ("refund_eth", "fee_amount", "dutch_floor", "price_wei"):
            with self.subTest(field=key), self.assertRaises(ValueError):
                check_sale({**row, key: "0"})
        with self.assertRaisesRegex(ValueError, "Dutch window"):
            check_sale({**row, "utc": row["sell_expiration_utc"]})
