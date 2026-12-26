"""Read-only Ethereum cross-check. Run at the repo root with ETH_RPC_URL set."""
import argparse
import json
import os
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
    require(record["raw_input"] == bytecode, "creation bytes")
    require(len(logs) == 102, "deployment event count")
    for i, log in enumerate(logs):
        topics = ([ADMIN, word("0x0"), word(deploy["deployer"]), None] if i == 0
                  else [TRANSFER, word("0x0"), word(first), word(hex(i-1))])
        require(log["address"]["hash"] == contract["address"] and log["transaction_hash"] == tx
                and log["topics"] == topics and log["data"] == "0x", f"deployment log {i}")


def main():
    contract = json.loads(Path("deployments/mainnet.json").read_bytes())
    snap = json.loads(Path("deployments/collection.json").read_bytes())
    artifact = json.loads(Path("out/6529Gradient.sol/Gradient6529.json").read_bytes())
    block = hex(snap["block"])
    address = contract["address"]
    parser = argparse.ArgumentParser()
    parser.add_argument("--events", type=Path, help="saved Blockscout transaction and logs")
    args = parser.parse_args()
    events = (json.loads(args.events.read_text(encoding="utf-8-sig")) if args.events
              else fetch_events(contract["deployment"]["transactionHash"]))
    replay(contract, snap["initialRecipient"], artifact["bytecode"]["object"], events)
    print("Verified creation input and 102 deployment events")

    def call(signature, args=""):
        data = "0x" + artifact["methodIdentifiers"][signature] + args
        return "eth_call", [{"to": address, "data": data}, block]

    chain, header, runtime, admin = read_batch([
        ("eth_chainId", []), ("eth_getBlockByNumber", [block, False]),
        ("eth_getCode", [address, block]), call("owner()")])
    require(chain == "0x1" and header["hash"] == snap["hash"], "chain or block")
    require(runtime == artifact["deployedBytecode"]["object"], "runtime bytes")
    require(admin == word(snap["owner"]), "contract owner")
    print("Verified runtime and owner")
    for start in range(0, 101, 5):
        ids = range(start, min(101, start + 5))
        results = read_batch([call(method, f"{i:064x}") for i in ids
                              for method in ("tokenURI(uint256)", "tokenData(uint256)")])
        for i, uri, data in zip(ids, results[::2], results[1::2], strict=True):
            expected = b"" if i == 50 else Path(f"gradient-svg/{i:03d}.svg").read_bytes()
            require(string_result(uri) == (snap["baseURI"] + str(i)).encode(), f"URI {i}")
            require(string_result(data) == expected, f"data {i}")
    print(f"Verified all 101 token URIs and data at block {snap['block']}")


if __name__ == "__main__":
    main()
