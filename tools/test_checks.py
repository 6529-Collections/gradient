import unittest
from unittest.mock import patch

from check import ARTIFACT, check_build, read
from mainnet import read_batch, string_result


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.build = read(ARTIFACT)
        self.record = read("deployments/mainnet.json")

    def test_abi_order_is_insignificant_but_duplicates_fail(self):
        self.build["abi"].reverse()
        check_build(self.build, self.record)
        self.build["abi"].append(self.build["abi"][0])
        with self.assertRaisesRegex(ValueError, "ABI"):
            check_build(self.build, self.record)

    def test_bytecode_change_same_size(self):
        for field in ("bytecode", "deployedBytecode"):
            with self.subTest(field=field):
                build = read(ARTIFACT)
                build[field]["object"] = "0xff" + build[field]["object"][4:]
                with self.assertRaisesRegex(ValueError, "bytecode"):
                    check_build(build, self.record)

    def test_layout_change(self):
        self.build["storageLayout"]["storage"][0]["slot"] = "9"
        with self.assertRaisesRegex(ValueError, "storage layout"):
            check_build(self.build, self.record)


class ReadTests(unittest.TestCase):
    def test_string_and_empty_data(self):
        header = "0x" + (32).to_bytes(32).hex()
        self.assertEqual(string_result(header + "00" * 32), b"")
        data = header + (1).to_bytes(32).hex() + "61" + "00" * 31
        self.assertEqual(string_result(data), b"a")
        for bad in [data[:-2], data + "00", data[:-2] + "01", "0x", "0x" + "00" * 64]:
            with self.assertRaises(ValueError):
                string_result(bad)

    @patch.dict("os.environ", ETH_RPC_URL="https://example.invalid")
    @patch("mainnet.urlopen")
    @patch("mainnet.json.load")
    def test_batch_order_and_missing_result(self, load, _open):
        calls = [("eth_chainId", []), ("eth_blockNumber", [])]
        replies = [{"id": 1, "result": "0xff"}, {"id": 0, "result": "0x1"}]
        load.return_value = replies
        self.assertEqual(read_batch(calls), ["0x1", "0xff"])
        for bad in [replies[:1], [replies[0]] * 2, [replies[0], {"id": 0, "error": {}}]]:
            load.return_value = bad
            with self.assertRaises(ValueError):
                read_batch(calls)
