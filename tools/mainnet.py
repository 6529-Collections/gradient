"""Read-only Ethereum cross-check. Run at the repo root with ETH_RPC_URL set."""
import argparse
import json
import os
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
ADMIN = "0x8be0079c531659141344cd1fd0a4f28419497f9722a3daafe3b4186f6b6457e0"


def require(condition, label):
    if not condition:
        raise ValueError(label)


def read_batch(calls):
    requests = [dict(jsonrpc="2.0", id=i, method=m, params=p)
                for i, (m, p) in enumerate(calls)]
    try:
        request = Request(os.environ["ETH_RPC_URL"], json.dumps(requests).encode(),
                          {"Content-Type": "application/json"})
        with urlopen(request, timeout=30) as response:
            replies = json.load(response)
    except (OSError, ValueError):
        raise RuntimeError("RPC unavailable or invalid response") from None
    require(isinstance(replies, list), "RPC must support batch requests")
    results = {r["id"]: r["result"] for r in replies if "result" in r}
    require(len(replies) == len(calls) and set(results) == set(range(len(calls))),
            "missing or failed RPC calls")
    return [results[i] for i in range(len(calls))]


def word(value):
    return "0x" + value.lower()[2:].zfill(64)


def string_result(raw):
    require(raw.startswith("0x"), "RPC hex prefix")
    data = bytes.fromhex(raw[2:])
    require(len(data) >= 64 and int.from_bytes(data[:32]) == 32, "string offset")
    size = int.from_bytes(data[32:64])
    require(len(data) == 64 + (size + 31) // 32 * 32, "string length")
    require(not any(data[64+size:]), "nonzero padding")
    return data[64:64+size]


def fetch_events(tx):
    base = "https://eth.blockscout.com/api/v2/transactions/" + tx
    headers = {"User-Agent": "6529-Gradient/1.0", "Accept": "application/json"}
    with urlopen(Request(base, headers=headers), timeout=30) as response:
        record = json.load(response)
    logs = []
    query = ""
    for _ in range(5):
        with urlopen(Request(base + "/logs" + query, headers=headers), timeout=30) as response:
            page = json.load(response)
        logs.extend(page["items"])
        if not page["next_page_params"]:
            break
        query = "?" + urlencode(page["next_page_params"])
    else:
        raise ValueError("incomplete log pagination")
    return {"tx": record, "logs": logs}


def replay(contract, first, bytecode, events):
    record, logs = events["tx"], events["logs"]
    deploy = contract["deployment"]
    tx = deploy["transactionHash"]
    require(record["status"] == "ok" and record["hash"] == tx, "deployment record")
    require(record["created_contract"]["hash"] == contract["address"], "contract address")
    require(record["from"]["hash"] == deploy["deployer"], "deployer")
    require(record["block_number"] == int(deploy["blockNumber"]), "deployment block")
    require(record["position"] == int(deploy["transactionIndex"]), "transaction index")
    require(datetime.fromisoformat(record["timestamp"]) == datetime.fromisoformat(deploy["timestamp"]),
            "issuance time")
    require(record["raw_input"] == bytecode, "creation bytes")
    require(len(logs) == 102, "deployment event count")
    for i, log in enumerate(logs):
        topics = ([ADMIN, word("0x0"), word(deploy["deployer"]), None] if i == 0
                  else [TRANSFER, word("0x0"), word(first), word(hex(i-1))])
        require(log["address"]["hash"] == contract["address"] and log["transaction_hash"] == tx
                and log["topics"] == topics and log["data"] == "0x", f"deployment log {i}")


def census(call):
    """Every original ID must still exist to reproduce this no-burn snapshot."""
    balances = Counter()
    for start in range(0, 101, 10):
        ids = range(start, min(start + 10, 101))
        results = read_batch([call("ownerOf(uint256)", f"{i:064x}") for i in ids])
        for i, raw in zip(ids, results, strict=True):
            require(len(raw) == 66 and raw.startswith("0x") and 0 < int(raw, 16) < 2**160,
                    f"invalid holder for {i}")
            balances[raw.lower()] += 1

    holders = sorted(balances)
    for start in range(0, len(holders), 10):
        group = holders[start:start + 10]
        results = read_batch([call("balanceOf(address)", holder[2:]) for holder in group])
        for holder, raw in zip(group, results, strict=True):
            require(raw == word(hex(balances[holder])), "balance differs from owner count")

    # With no mint path after construction, each missing ID would require a burn.
    # Any failed read above stops the census. Never classify RPC errors as burns.
    return {"issued": 101, "burned": 101 - balances.total(), "outstanding": balances.total(),
            "holderAddresses": len(holders)}


def main():
    contract = json.loads(Path("deployments/mainnet.json").read_bytes())
    snap = json.loads(Path("deployments/collection.json").read_bytes())
    artifact = json.loads(Path("out/6529Gradient.sol/Gradient6529.json").read_bytes())
    address = contract["address"]
    parser = argparse.ArgumentParser()
    parser.add_argument("--events", type=Path, help="saved Blockscout transaction and logs")
    parser.add_argument("--finalized", action="store_true",
                        help="compare the same collection at a new finalized block")
    args = parser.parse_args()
    events = (json.loads(args.events.read_text(encoding="utf-8-sig")) if args.events
              else fetch_events(contract["deployment"]["transactionHash"]))
    replay(contract, snap["initialRecipient"], artifact["bytecode"]["object"], events)
    print("Verified creation input and 102 deployment events")

    tag = "finalized" if args.finalized else hex(snap["block"])
    chain, header = read_batch([("eth_chainId", []), ("eth_getBlockByNumber", [tag, False])])
    require(chain == "0x1" and header, "missing Ethereum mainnet header")
    block = header["number"]
    timestamp = datetime.fromtimestamp(int(header["timestamp"], 16), UTC)
    observed = {"block": int(block, 16), "hash": header["hash"],
                "timestamp": timestamp.strftime("%Y-%m-%dT%H:%M:%SZ")}
    if not args.finalized:
        require(all(snap[k] == v for k, v in observed.items()), "snapshot block")

    def call(signature, args=""):
        data = "0x" + artifact["methodIdentifiers"][signature] + args
        return "eth_call", [{"to": address, "data": data}, block]

    runtime, admin = read_batch([("eth_getCode", [address, block]), call("owner()")])
    require(runtime == artifact["deployedBytecode"]["object"], "runtime bytes")
    require(admin == word(snap["owner"]), "contract owner")
    print("Verified runtime and administrator")
    observed["supply"] = census(call)
    if not args.finalized:
        require(observed["supply"] == snap["supply"], "supply or holder count")
    for start in range(0, 101, 5):
        ids = range(start, min(101, start + 5))
        results = read_batch([call(method, f"{i:064x}") for i in ids
                              for method in ("tokenURI(uint256)", "tokenData(uint256)")])
        for i, uri, data in zip(ids, results[::2], results[1::2], strict=True):
            expected = b"" if i == 50 else Path(f"gradient-svg/{i:03d}.svg").read_bytes()
            require(string_result(uri) == (snap["baseURI"] + str(i)).encode(), f"URI {i}")
            require(string_result(data) == expected, f"data {i}")
    print("Verified all 101 token URIs, data, owners and holder balances")
    print(json.dumps(observed, indent=2))


if __name__ == "__main__":
    main()
