"""Match the ordered storage ledger to the original bytes and optional Ethereum reads."""
import csv
from io import StringIO

from release import HERE, read_batch, require, sha

CSV = HERE / "deployments/parts.csv"
PIN = "59d66c9e0a79ee4959ae1316bc1187e639e0ba970c57fa902df99a293a9d0495"
FACTORY = "0x4e59b44847b379578588920ca78fbf26c0b4956c"


def check_rows(rows, codes):
    require(len(rows) == len(codes) == len({r["transaction"] for r in rows}) == 112,
            "storage count")
    previous = 0
    for i, (row, (address, code)) in enumerate(zip(rows, codes.items(), strict=True)):
        require(int(row["index"]) == i and int(row["offset"]) == i * 24575
                and int(row["length"]) + 1 == len(code) and row["address"] == address
                and row["runtimeSha256"] == sha(code), f"storage row {i}")
        require(previous <= int(row["block"]) <= 26724269, f"storage order {i}")
        previous = int(row["block"])
    gas = sum(int(r["gasUsed"]) for r in rows)
    fee = sum(int(r["gasUsed"]) * int(r["effectiveGasPriceWei"]) for r in rows)
    require(gas == 599985591 and fee == 58743049043785810, "storage totals")


def check_transactions(rows, codes, sender):
    for start in range(0, len(rows), 5):
        group = rows[start:start+5]
        calls = [(method, [r["transaction"]]) for r in group
                 for method in ("eth_getTransactionByHash", "eth_getTransactionReceipt")]
        results = iter(read_batch(calls))
        for row in group:
            tx, receipt = next(results), next(results)
            code = codes[row["address"]]
            init = b"\x61" + len(code).to_bytes(2, "big") + bytes.fromhex("80600a5f395ff3") + code
            require(tx["from"].lower() == sender.lower() and int(tx["nonce"], 16) == int(row["index"])
                    and tx["to"].lower() == FACTORY and int(tx["value"], 16) == 0
                    and tx["hash"] == receipt["transactionHash"] == row["transaction"]
                    and receipt["status"] == "0x1" and receipt["blockHash"] == row["blockHash"]
                    and int(receipt["blockNumber"], 16) == int(row["block"])
                    and int(receipt["gasUsed"], 16) == int(row["gasUsed"])
                    and int(receipt["effectiveGasPrice"], 16) == int(row["effectiveGasPriceWei"])
                    and tx["input"] == row["salt"] + init.hex(), f"part {row['index']} receipt")


def storage(codes, sender=None):
    data = CSV.read_bytes()
    require(sha(data) == PIN, "storage history")
    rows = list(csv.DictReader(StringIO(data.decode("ascii"))))
    check_rows(rows, codes)
    if sender:
        check_transactions(rows, codes, sender)
        print("Matched 112 storage transaction inputs and all receipts")
