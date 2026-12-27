# The first distribution of 6529 Gradient

The [first transfer ledger](../deployments/first-transfers.csv) follows each
work out of the wallet that received all 101 tokens at mint. The
[full ledger](../deployments/all-transfers.csv) includes 101 mint events,
101 first transfers and 335 later transfers. Each row links to its transaction.
The transaction hash and log index distinguish multiple works in one transaction.

## How the works left the original wallet

| First transfer | Works | Gross settlement |
| --- | ---: | ---: |
| English-style auction | 60 | 286.3059107675 WETH |
| Dutch auction | 13 | 29.856208802166103313 ETH |
| Fixed price | 8 | 20.2232 ETH |
| Museum transfer | 11 | No payment in the transaction |
| Other transfer | 9 | No payment in the transaction |

The 81 sales went to 67 distinct addresses. A wallet can represent several
people, and one person can use several wallets. The ledger leaves prices
blank when the transaction shows no payment. The logs cannot rule out a separate arrangement.
It records later transfers without assigning sale prices.

| Period (UTC) | Sales | Other transfers | Milestone |
| --- | ---: | ---: | --- |
| 2021-10 | 13 | 3 | [#1](https://etherscan.io/tx/0x4279af3a758c4280b18ff844fc78838a27fa9f50845389368419760d75961e71) sold first for 9.69 WETH on October 8. [#98](https://etherscan.io/tx/0x371a7c5b4e758a60d3fcdd1553bde2c5dd0773b548c948aef4e38d6e89885a6e) set the highest first sale at 29 WETH. |
| 2021-11 | 43 | 0 | [Four simultaneous auctions](https://threadreaderapp.com/thread/1462526408425627650.html) settled on November 22. All 13 Dutch sales followed that month. |
| 2022-05 | 25 | 13 | #69 and #42 settled three seconds apart on the 28th for 16.6 and 14.7 WETH. |
| 2022-06 | 0 | 2 | #25 and #79 went to the same wallet. |
| 2022-07 | 0 | 1 | #29 followed in July to another address. |
| 2024-08 | 0 | 1 | [#26](https://etherscan.io/tx/0xa9735d3a9c6b799d89e20cad4f2ab843e0d002570664c3bb43d88da3bcbcf105) left last, on August 8. |

Every multiple of ten went to [6529museum.eth](https://etherscan.io/address/0xc6400a5584db71e41b0e5dfbdc769b54b91256cd).
The museum received [#0, #50 and #100 together](https://etherscan.io/tx/0x1fe569321ba8130d3bb7b2fd1132464b43e00f07cc74512fcb3a32ed1a98352a)
on October 30, 2021 and the other eight on May 26, 2022. It retained all eleven
through the end of this record. The nine other transfers without visible payment
were #18, #24, #25, #26, #29, #75, #77, #79 and #82.

## Reading a settlement

Each price comes from the matching OpenSea Wyvern `OrdersMatched` event.
The ledger separates the gross price, the exchange deduction of 12.5% and
the amount left to the seller. It excludes gas and any later fee distribution.
Read decimal strings as exact amounts. The `price_wei` column gives integer units.

- The 60 WETH matches share a submitter, a seven-day settlement window, a
  zero sell fee recipient and the same static validator. These features and the
  contemporary auction announcements support the English-style classification.
  Wyvern records the final match as a fixed order. The sell order timestamps
  describe contract parameters. They cannot establish the public listing time
  or reconstruct losing bids.
- The 13 Dutch orders carry the declining-price flag. Each price starts at
  `sell_base` and falls toward 0.6529 ETH. Subtract the elapsed fraction of
  the full price drop, rounding the drop down to whole wei. For
  [#35](https://etherscan.io/tx/0x58eb6a17b75e4ce39b5d329621a877d819430fe47c0bf05eca6a1f2c23aad2c5),
  the buyer sent 2.492110433283035137 ETH. The exchange returned
  1.267940525975425738 ETH, leaving a price of 1.224169907307609399 ETH.
  Across the 13 transactions the refunds total 1.414617656358122939 ETH.
- Eight native ETH matches used constant prices. For all 21 ETH sales,
  the original comparison checked the seller, fee and refund amounts against
  internal transfers. For WETH it used the token transfer logs.

## Reproduction and limits

The record spans Ethereum blocks 13,360,863 through
[26,722,319](https://etherscan.io/block/26722319) on December 27, 2026 at
14:40:23 UTC. Block hash
`0xa20859392b1eb37cf06fa7d08504011daf0d2e35699332b0d866d6d03219aad3`.
All 101 final owners matched `ownerOf` at that block, with 68 distinct
addresses. This observation supplements the [December 26 snapshot](collection.md).

Run `python tools/distribution.py` offline. It checks the recorded files,
replays the ownership chain, reconciles the two ledgers and checks settlement
arithmetic. A digest detects edits to the reviewed record. Independent
verification requires external evidence.

Save the [Blockscout transfer export](https://eth.blockscout.com/api?module=logs&action=getLogs&fromBlock=13360863&toBlock=26722319&address=0x0c58ef43ff3032005e472cb5709f8908acb00205&topic0=0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef)
as `logs.json` outside the checkout. For each distinct first transfer hash,
save the [transaction logs](https://eth.blockscout.com/api/v2/transactions/0x58eb6a17b75e4ce39b5d329621a877d819430fe47c0bf05eca6a1f2c23aad2c5/logs)
as `logs-HASH.json` in the same directory, including the `0x` prefix.
Use the following command with the paths to those exports.

```sh
python tools/distribution.py --logs ../exports/logs.json --receipts ../exports
```

This compares all transfer events and the 81 order matches. To check order
terms separately, inspect the transaction's `atomicMatch_` input on Etherscan.
The sell order uses `uints[13..16]` for base price, drop, start and expiry.
Compare the payment traces and WETH logs with the price and fee columns.
Keep the original record when adding a later observation. Include the new
block number, hash, UTC time and a comparison of every final owner.
