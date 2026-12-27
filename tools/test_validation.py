import unittest
from pathlib import Path

import campaign
import coverage_gate as gate
from check import SOURCE, read


class EvidenceTests(unittest.TestCase):
    def test_inventory(self):
        rows = campaign.generate(Path(SOURCE).read_bytes())
        self.assertEqual(rows, read(campaign.INVENTORY))
        self.assertEqual(len({row["id"] for row in rows}), 33)
        for row in rows:
            line = int(row["id"].split("-")[0])
            self.assertEqual(sum(line in ns for ns in campaign.WITNESSES.values()), 1)

    def test_malformed_results_do_not_score(self):
        test = "test_GenesisAndLogs"

        def result(status, reason, name=test):
            return {"suite": {"test_results": {name + "()": dict(status=status, reason=reason)}}}

        for data in [{}, result("Failure", None), result("Success", None),
                     result("Failure", "test runner timeout"), result("Skipped", None),
                     result("Failure", "EvmError: Revert", "setUp")]:
            with self.assertRaises(ValueError):
                campaign.results(data, 1, {test})
        self.assertEqual(campaign.results(result("Failure", "event"), 1, {test}), [test])

    def test_lcov_requires_one_complete_source(self):
        sample = (f"TN:\nSF:{SOURCE}\nDA:17,5\nFN:17,f\nFNDA:1,f\nBRDA:65,0,1,1\n"
                  "FNF:1\nFNH:1\nLF:1\nLH:1\nBRF:1\nBRH:1\nend_of_record\n")
        self.assertEqual(gate.parse(sample)["lines"], {17: 5})
        for invalid in ["", sample + sample, sample[:-4], sample.replace("LH:1", "LH:0"),
                        sample.replace("DA:17,5", "DA:17,5\nDA:17,5"),
                        sample.replace("FNDA:1,f", "FNDA:1,g"),
                        sample.replace("BRDA:65,0,1,1", "BRDA:65,0,1,-")]:
            with self.assertRaises(ValueError):
                gate.parse(invalid)

    def test_every_required_item_matters(self):
        items = {k: {tuple(x) if isinstance(x, list) else x: 1 for x in values}
                 for k, values in read("tools/coverage.json").items()}
        gate.check(items)
        for kind, key in [("lines", 825), ("branches", (956, 1)),
                          ("functions", (994, "Gradient6529.tokenData"))]:
            table = items[kind]
            table[key] = 0
            with self.assertRaisesRegex(ValueError, "missed " + kind):
                gate.check(items)
            del table[key]
            with self.assertRaisesRegex(ValueError, "inventory"):
                gate.check(items)
            table[key] = 1
