"""Replay Gradient ownership and settlement amounts without a provider."""
import argparse
import csv
from collections import Counter
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from check import digest, read, require

FIRST = Path("deployments/first-transfers.csv")
ALL = Path("deployments/all-transfers.csv")
BLOCK = 26722319
ZERO = "0x" + "0" * 40
MUSEUM = "0xc6400a5584db71e41b0e5dfbdc769b54b91256cd"
WEI = 10**18
TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
MATCH = "0xc4109843e0b7d514e4c093114b863f8e7d8d9a458c372cd51bfe526b588006c9"
PINS = {
    FIRST: "836fb165d64f5f2fbe370fb59081b2a463eef77618b997a737464efffb616847",
    ALL: "a3f1c1550320b8c860d965eb78f4e0dd29cf1a93cfe13ec006a05e448d354eaf",
    Path("deployments/collection.json"): "d2ccaf0e89d89bfcb3090ab54e4cd3a09b211609b0d51621005f0dbc690aa114",
    Path("deployments/mainnet.json"): "4468a50d28734398aaf3cd6b33d5af6e415917912317e1f2598ce74d9cc06b9e",
}


def rows(path):
    with path.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def wei(amount):
    value = Decimal(amount) * WEI
    require(value >= 0 and value == int(value), "invalid amount")
    return int(value)


def check_sale(row):
    kind = row["type"]
    sent = wei(row["tx_value_eth"])
    if kind in ("Museum transfer", "Other transfer"):
        require(not sent and not any(row[k] for k in ("price", "price_wei", "currency", "order_log")),
                "unexpected sale")
        return 0
    price = int(row["price_wei"])
    require(price == wei(row["price"]) > 0 and row["method"] == "atomicMatch_", "sale price")
    require(wei(row["fee_amount"]) == price // 8 and
            wei(row["seller_after_fee"]) == price - price // 8, "fee split")
    base, refund = wei(row["sell_base"]), wei(row["refund_eth"])
    if kind == "English-style":
        require(row["currency"] == "WETH" and sent == refund == 0 and price >= base, "WETH match")
    else:
        require(row["currency"] == "ETH" and sent == price + refund, "ETH refund")
        if kind == "Dutch":
            start, end, settled = (datetime.fromisoformat(row[k]) for k in
                                   ("sell_listing_time_utc", "sell_expiration_utc", "utc"))
            require(start < settled < end, "Dutch window")
            drop = base - wei(row["dutch_floor"])
            elapsed = int((settled - start).total_seconds())
            duration = int((end - start).total_seconds())
            require(drop > 0 and price == base - drop * elapsed // duration, "Dutch price")
        else:
            require(kind == "Fixed price" and price == base and not refund, "fixed price")
    return price


def replay(events, first):
    initial = read("deployments/collection.json")["initialRecipient"].lower()
    deploy = read("deployments/mainnet.json")["deployment"]
    owners, counts, departures = {}, Counter(), []
    last = (0, -1)
    for event in events:
        token = int(event["token"])
        src, dst = event["sender"], event["recipient"]
        pos = int(event["block"]), int(event["log_index"])
        require(last < pos and pos[0] <= BLOCK, "transfer order")
        last = pos
        require(src == owners.get(token, ZERO) and dst != ZERO, f"ownership chain {token}")
        owners[token] = dst
        if src == ZERO:
            require(event["transaction"] == deploy["transactionHash"] and dst == initial
                    and token == len(owners) - 1 and event["stage"] == "Mint", "mint")
        elif not counts[token]:
            departures.append(event)
            counts[token] += 1
        else:
            require(event["stage"] == "Later transfer", "transfer stage")
            counts[token] += 1
    require(len(events) == 537 and set(counts) == set(owners) == set(range(101))
            and len(set(owners.values())) == 68, "transfer census")
    totals = Counter()
    for event, row in zip(departures, first, strict=True):
        token = int(row["token"])
        require(all(row[k] == v for k, v in event.items() if k != "stage")
                and event["stage"] == row["type"], "first transfer")
        require(int(row["later_transfers"]) == counts[token] - 1
                and row[f"owner_at_block_{BLOCK}"] == owners[token], "final holder")
        require((row["recipient"] == MUSEUM) == (token % 10 == 0)
                and (row["type"] == "Museum transfer") == (token % 10 == 0), "museum allocation")
        totals[row["type"]] += check_sale(row)
    require(Counter(r["type"] for r in first) == {
        "English-style": 60, "Dutch": 13, "Fixed price": 8,
        "Museum transfer": 11, "Other transfer": 9}, "distribution counts")
    require(totals == Counter({"English-style": wei("286.3059107675"),
                               "Dutch": wei("29.856208802166103313"),
                               "Fixed price": wei("20.2232")}), "settlement totals")


def check_export(events, export):
    contract = read("deployments/mainnet.json")["address"].lower()
    raw = sorted(export["result"], key=lambda e: (int(e["blockNumber"], 16), int(e["logIndex"], 16)))
    for row, log in zip(events, raw, strict=True):
        topics = [TRANSFER, *("0x" + row[k][2:].zfill(64) for k in ("sender", "recipient")),
                  f"0x{int(row['token']):064x}"]
        require(log["address"].lower() == contract and log["topics"] == topics
                and log["transactionHash"] == row["transaction"] and log["data"] == "0x"
                and int(log["timeStamp"], 16) == datetime.fromisoformat(row["utc"]).timestamp()
                and all(int(log[key], 16) == int(row[field]) for key, field in
                        (("logIndex", "log_index"), ("blockNumber", "block"),
                         ("transactionIndex", "tx_index"))), f"transfer {row['transaction']}")


def check_receipts(first, directory):
    contract = read("deployments/mainnet.json")["address"].lower()
    for row in first:
        tx = row["transaction"]
        page = read(directory / f"logs-{tx}.json")
        require(not page["next_page_params"], "incomplete transaction logs")
        transfer = [TRANSFER, *("0x" + row[k][2:].zfill(64) for k in ("sender", "recipient")),
                    f"0x{int(row['token']):064x}"]
        require(any(log["address"]["hash"].lower() == contract
                    and log["transaction_hash"] == tx and log["block_hash"] == row["block_hash"]
                    and log["index"] == int(row["log_index"]) and log["topics"] == transfer
                    for log in page["items"]), f"missing first transfer {tx}")
        matches = [log for log in page["items"] if log["topics"][0] == MATCH]
        if not row["price"]:
            require(not matches, f"unexpected match {tx}")
            continue
        require(len(matches) == 1, f"match count {tx}")
        log = matches[0]
        data = row["buy_order_hash"] + row["sell_order_hash"][2:] + f"{int(row['price_wei']):064x}"
        require(log["transaction_hash"] == tx and log["block_hash"] == row["block_hash"]
                and log["address"]["hash"].lower() == row["called_contract"]
                and log["index"] == int(row["order_log"]) and log["data"] == data
                and {"0x" + t[-40:] for t in log["topics"][1:3]} == {row["sender"], row["recipient"]},
                f"order match {tx}")


def check_distribution():
    for path, expected in PINS.items():
        require(digest(path.read_bytes()) == expected, f"historical record changed: {path}")
    replay(rows(ALL), rows(FIRST))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--logs", type=Path)
    parser.add_argument("--receipts", type=Path)
    args = parser.parse_args()
    check_distribution()
    if args.logs:
        check_export(rows(ALL), read(args.logs))
    if args.receipts:
        check_receipts(rows(FIRST), args.receipts)
    print("Verified 537 transfers, 101 first departures, 81 prices and 68 final holders")
