"""Regression tests for evidence, reader rules and independent reconstruction."""
import csv
import json
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import measure
import recover
import storage
from release import (HERE, READER, SAMPLE, artifact, check_logs, check_runtime, creation,
                     load, parse_object, release)
from verify import gif_code


class VerificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = release()
        cls.codes = gif_code(None)
        cls.manifest = load(HERE / "gradient50.json")

    def test_method_and_test_map(self):
        reference = (HERE.parent / "VERIFICATION.md").read_text(encoding="utf8")
        testing = (HERE.parent / "TESTING.md").read_text(encoding="utf8")
        overview = (HERE.parent / "README.md").read_text(encoding="utf8")
        for name, spec in self.record["contracts"].items():
            self.assertIn(spec["address"], reference)
            self.assertIn(spec["transaction"], reference)
            self.assertIn(spec["runtimeSha256"], testing)
            self.assertIn(f'{spec["gasUsed"]:,}', reference)
            heading = "Renderer interface" if name == READER else "First test contract"
            section = reference.partition(f"### {heading}\n")[2].partition("\n##")[0]
            for method in artifact(name)["methodIdentifiers"]:
                self.assertIn(f"`{method}`", section)
        self.assertIn(self.record["verification"]["hash"], testing)
        self.assertIn(self.manifest["sha256"], overview)
        pattern = r"((?:test|invariant_)\w+)"
        names = [name for path in (HERE / "test").glob("*.t.sol")
                 for name in re.findall(r"function " + pattern + r"\(", path.read_text())]
        self.assertEqual(len(names), 25)
        section = testing.partition("### Rules and regression tests\n")[2].partition("\n##")[0]
        self.assertCountEqual(names, re.findall(r"`" + pattern + r"`", section))

    def test_creation_and_layout(self):
        for key in ("bytecode", "abi", "storageLayout", "metadata"):
            build = artifact(READER)
            if key == "bytecode":
                build[key]["object"] += "00"
            elif key == "abi":
                build[key].pop()
            elif key == "metadata":
                build[key]["settings"]["optimizer"]["runs"] += 1
            else:
                build[key]["storage"].append({"label": "changed"})
            with self.assertRaises(ValueError):
                creation(READER, build, self.record)

    def test_unpatched_immutables_mismatch(self):
        template = artifact(SAMPLE)["deployedBytecode"]["object"]
        with self.assertRaisesRegex(ValueError, "runtime"):
            check_runtime(self.record["contracts"][SAMPLE], template)

    def test_event_receipt_required(self):
        with self.assertRaisesRegex(ValueError, "logs"):
            check_logs([], SAMPLE, self.record)

    def test_invalid_part_ledger(self):
        rows = list(csv.DictReader(storage.CSV.read_text().splitlines()))
        storage.check_rows(rows, self.codes)
        for key in ("address", "runtimeSha256", "offset", "gasUsed"):
            changed = [dict(row) for row in rows]
            changed[50][key] = "1"
            with self.assertRaises(ValueError):
                storage.check_rows(changed, self.codes)

    def test_reject_bad_recovery(self):
        codes = ["0x" + code.hex() for code in self.codes.values()]
        for data in [codes[:-1], ["0x01" + codes[0][4:]] + codes[1:],
                     codes[:-1] + [codes[-1][:-2]], [codes[1], codes[0]] + codes[2:]]:
            with self.assertRaises(ValueError):
                recover.assemble(data, self.manifest)

    def test_recovery_never_overwrites(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "output.gif"
            path.write_bytes(b"existing")
            with patch.object(recover, "recover") as fetch, patch("sys.stderr"):
                with self.assertRaises(SystemExit) as error:
                    recover.main([str(path)])
                self.assertEqual(error.exception.code, 2)
                fetch.assert_not_called()
            self.assertEqual(path.read_bytes(), b"existing")

            def concurrent_write():
                path.write_bytes(b"other writer")
                return b"download"

            path.unlink()
            with patch.object(recover, "recover", side_effect=concurrent_write):
                with self.assertRaises(FileExistsError):
                    recover.main([str(path)])
            self.assertEqual(path.read_bytes(), b"other writer")

    def test_reorg(self):
        header = {"number": "0x1", "hash": "before"}

        def fake(calls):
            method = calls[0][0]
            if method == "eth_chainId":
                return ["0x1", header]
            if method == "eth_getCode":
                return ["0x" + self.codes[params[0]].hex() for _, params in calls]
            return [dict(header, hash="after")]

        with patch.object(recover, "read_batch", side_effect=fake):
            with self.assertRaisesRegex(ValueError, "block hash changed"):
                recover.recover()

    def test_wrong_network(self):
        with patch.object(recover, "read_batch", return_value=["0x7a69", {"number": "0x1"}]):
            with self.assertRaisesRegex(ValueError, "mainnet"):
                recover.recover()

    def test_duplicate_key(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            json.loads('{"image":"a","image":"b"}', object_pairs_hook=parse_object)

    def test_coverage_gate(self):
        def hits(source):
            return {metric: {tuple(k) if isinstance(k, list) else k: 1 for k in keys}
                    for metric, keys in load(HERE / "coverage.json")[source].items()}

        for metric in ("lines", "branches", "functions"):
            def missing(_, source):
                table = hits(source)
                table[metric][next(iter(table[metric]))] = 0
                return table
            with patch.object(measure, "parse", side_effect=missing):
                with self.assertRaisesRegex(ValueError, "missed"):
                    measure.check("")
