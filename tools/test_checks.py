import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from check import (ARTIFACT, check_build, check_catalogue, check_collection, check_history,
                   check_links, digest, publication_rows, read)
from distribution import FIRST, rows
from history import abi_string, calldata, compare
from inventory import INVENTORY, verify_inventory, verify_roots
from mainnet import ADMIN, TRANSFER, census, read_batch, replay, string_result, word


class InventoryTests(unittest.TestCase):
    def test_catalogue_matches_the_ledger(self):
        doc = Path("CATALOGUE.md").read_text(encoding="utf8")
        transfers = rows(FIRST)
        check_catalogue(doc, transfers)
        for original, changed in [("gradient-gif/050.gif", "gradient-image/049.png"),
                                  ("9.69 WETH", "9.69 ETH"),
                                  ("gradient-json/49)", "gradient-json/50)"),
                                  ("2021-10-30", "2021-10-31")]:
            with self.subTest(original=original), self.assertRaisesRegex(ValueError, "catalogue"):
                check_catalogue(doc.replace(original, changed, 1), transfers)

    def test_link_to_missing_section(self):
        with TemporaryDirectory() as directory:
            page = Path(directory) / "README.md"
            page.write_text("## First section\n\n[Read](#first-section)")
            check_links(page)
            page.write_text("[Read](#first-section)")
            with self.assertRaisesRegex(ValueError, "first-section"):
                check_links(page)

    def test_committed_inventory(self):
        verify_inventory()

    def test_stale_csv_requires_explicit_write(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "inventory.csv"
            path.write_bytes(b"stale")
            with patch("inventory.INVENTORY", path):
                with self.assertRaisesRegex(ValueError, "differs"):
                    verify_inventory()
                self.assertEqual(path.read_bytes(), b"stale")
                verify_inventory(write=True)
                self.assertEqual(path.read_bytes(), INVENTORY.read_bytes())

    def test_wrong_metadata_root(self):
        with patch("inventory.read", return_value={"baseURI": "https://example.invalid/ipfs/wrong/"}):
            with self.assertRaisesRegex(ValueError, "gradient-json CID mismatch"):
                verify_roots()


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


class CollectionTests(unittest.TestCase):
    def setUp(self):
        self.contract = read("deployments/mainnet.json")
        self.snapshot = read("deployments/collection.json")

    def test_deployment_replay_compares_instants(self):
        deploy = self.contract["deployment"]
        address = {"hash": self.contract["address"]}
        first = self.snapshot["initialRecipient"]
        tx = {"status": "ok", "hash": deploy["transactionHash"], "created_contract": address,
              "from": {"hash": deploy["deployer"]}, "block_number": int(deploy["blockNumber"]),
              "position": int(deploy["transactionIndex"]), "raw_input": "0x1234"}
        topics = [[ADMIN, word("0x0"), word(deploy["deployer"]), None]]
        topics.extend([TRANSFER, word("0x0"), word(first), word(hex(i))] for i in range(101))
        logs = [{"address": address, "topics": entry, "data": "0x", "transaction_hash": tx["hash"]}
                for entry in topics]
        events = {"tx": tx, "logs": logs}
        for timestamp in ("2021-10-05T19:14:56Z", "2021-10-05T19:14:56.000000Z"):
            tx["timestamp"] = timestamp
            replay(self.contract, first, "0x1234", events)
        tx["timestamp"] = "2021-10-05T19:14:56.000001Z"
        with self.assertRaisesRegex(ValueError, "issuance time"):
            replay(self.contract, first, "0x1234", events)

    def test_census_counts_balances_for_each_distinct_holder(self):
        def batch(calls):
            results = []
            for method, arg in calls:
                value = int(arg, 16)
                if method == "ownerOf(uint256)":
                    results.append(word(hex(1 + value % 2)))
                else:
                    self.assertEqual(method, "balanceOf(address)")
                    results.append(word(hex({1: 51, 2: 50}[value])))
            return results

        with patch("mainnet.read_batch", side_effect=batch):
            self.assertEqual(census(lambda method, arg: (method, arg)),
                             dict(issued=101, outstanding=101, burned=0, holderAddresses=2))

    def test_zero_holder_and_wrong_balance_stop_census(self):
        with patch("mainnet.read_batch", side_effect=lambda calls: [word("0x0")] * len(calls)):
            with self.assertRaisesRegex(ValueError, "invalid holder"):
                census(lambda method, arg: None)
        with patch("mainnet.read_batch", side_effect=lambda calls: [word("0x1")] * len(calls)):
            with self.assertRaisesRegex(ValueError, "balance differs"):
                census(lambda method, arg: None)

    def test_missing_range(self):
        self.snapshot["groups"].pop(1)
        with self.assertRaisesRegex(ValueError, "catalogue ranges"):
            check_collection(self.snapshot, self.contract)

    def test_wrong_burn_count(self):
        self.snapshot["supply"]["burned"] = 1
        with self.assertRaisesRegex(ValueError, "collection supply"):
            check_collection(self.snapshot, self.contract)

    def test_missing_or_reordered_transactions(self):
        records = publication_rows()
        deployment = self.contract["deployment"]
        with self.assertRaisesRegex(ValueError, "SVG publication counts"):
            check_history(records[:3] + records[4:], deployment, self.snapshot)
        records[3], records[4] = records[4], records[3]
        with self.assertRaisesRegex(ValueError, "transaction order"):
            check_history(records, deployment, self.snapshot)

    def test_string_payload_boundaries(self):
        self.assertEqual(abi_string(b""), bytes(32))
        self.assertEqual(abi_string(b"a" * 32), bytes(31) + bytes([32]) + b"a" * 32)
        self.assertEqual(abi_string(b"a" * 33), bytes(31) + bytes([33]) + b"a" * 33 + bytes(31))

    def test_published_setter_inputs(self):
        # SHA-256 of the full transaction inputs from Blockscout, including selectors.
        methods = read(ARTIFACT)["methodIdentifiers"]
        rows = publication_rows()
        for index, expected in [
            (1, "2face7372ef37c2cf40688fa18f5f1ec5e06c5a1b6b2f2146675d75b2a0b1df0"),
            (3, "c2b75f23524deb57b5972c0302afc45c0fcd270503c7a9b3d701d1b9e43a49ac"),
        ]:
            data = bytes.fromhex(calldata(rows[index], methods)[2:])
            self.assertEqual(digest(data), expected, rows[index]["hash"])

    def test_exact_call_data(self):
        row, second = publication_rows()[:2]
        tx = {"hash": row["hash"], "blockNumber": row["block"], "transactionIndex": row["index"],
              "from": self.contract["deployment"]["deployer"], "to": self.contract["address"],
              "timeStamp": "1633462811", "txreceipt_status": "1",
              "input": "0xf2fde38b" + word(self.snapshot["initialRecipient"])[2:]}
        methods = read(ARTIFACT)["methodIdentifiers"]
        prefix = second["value"].encode()
        payload = (32).to_bytes(32) + len(prefix).to_bytes(32) + prefix + bytes(-len(prefix) % 32)
        update = {**tx, "hash": second["hash"], "blockNumber": second["block"],
                  "transactionIndex": second["index"], "timeStamp": "1633543997",
                  "from": self.snapshot["initialRecipient"], "input": "0x55f804b3" + payload.hex()}
        compare({"result": [tx, update]}, [row, second], self.contract, methods)
        with self.assertRaisesRegex(ValueError, "transaction"):
            wrong_sender = {**update, "from": tx["from"]}
            compare({"result": [tx, wrong_sender]}, [row, second], self.contract, methods)
        tx["input"] = tx["input"][:-1] + "0"
        with self.assertRaisesRegex(ValueError, "transaction"):
            compare({"result": [tx]}, [row], self.contract, methods)
