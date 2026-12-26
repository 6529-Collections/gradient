"""Compare the October 2021 publication record to a Blockscout txlist export."""
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from check import ARTIFACT, check_history, publication_rows, read, require

SET_DATA = "setTokenData(uint256,string)"
SET_BASE = "setBaseURI(string)"
TRANSFER = "transferOwnership(address)"


def abi_string(data):
    return len(data).to_bytes(32) + data + bytes(-len(data) % 32)


def calldata(row, methods):
    value = row["value"]
    if row["method"] == "transferOwnership":
        return "0x" + methods[TRANSFER] + value[2:].zfill(64)
    if row["method"] == "setBaseURI":
        encoded = (32).to_bytes(32) + abi_string(value.encode())
        return "0x" + methods[SET_BASE] + encoded.hex()
    token = int(value)
    svg = Path(f"gradient-svg/{token:03d}.svg").read_bytes()
    encoded = token.to_bytes(32) + (64).to_bytes(32) + abi_string(svg)
    return "0x" + methods[SET_DATA] + encoded.hex()


def compare(export, records, contract, methods):
    owner = contract["deployment"]["deployer"].lower()
    selectors = {"0x" + methods[s] for s in (SET_DATA, SET_BASE, TRANSFER)}
    calls = [tx for tx in export["result"] if tx["to"].lower() == contract["address"].lower()
             and tx["txreceipt_status"] == "1" and tx["input"][:10] in selectors]
    require(len(calls) == len(records), "publication transaction count")
    for tx, row in zip(calls, records, strict=True):
        date = datetime.fromtimestamp(int(tx["timeStamp"]), UTC)
        require(tx["hash"] == row["hash"] and tx["from"].lower() == owner
                and tx["blockNumber"] == row["block"] and tx["transactionIndex"] == row["index"]
                and date.strftime("%Y-%m-%dT%H:%M:%SZ") == row["utc"]
                and tx["input"] == calldata(row, methods), f"transaction {row['hash']}")
        if row["method"] == "transferOwnership":
            owner = row["value"]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python tools/history.py txlist.json")
    contract = read("deployments/mainnet.json")
    records = publication_rows()
    check_history(records, contract["deployment"], read("deployments/collection.json"))
    compare(json.loads(Path(sys.argv[1]).read_bytes()), records, contract,
            read(ARTIFACT)["methodIdentifiers"])
    print("Verified 108 publication transactions, including 103 exact SVG payloads")
