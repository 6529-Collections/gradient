# Reproduce the Ethereum record

## Source and bytecode

[Sourcify](https://sourcify.dev/server/v2/contract/1/0x0C58Ef43fF3032005e472cB5709f8908aCb00205?fields=all)
reports exact creation and runtime matches for the [mainnet deployment](../deployments/mainnet.json).
The source is one flattened Solidity file. Its path, whitespace and final newlines
affect the metadata hash. Keep [the original bytes](../contracts/6529Gradient.sol)
intact, including the trailing blank lines. The [ABI](../abi/Gradient6529.json)
and [storage layout](../abi/storage.json) describe that build.

This verification covers Ethereum mainnet. The original repository also listed
Rinkeby address `0xa423b2c73584312d3f166f827d2d09f0eb63efa5`. This record
makes no bytecode or issuance claim about that testnet address.

| Input or output | Value |
| --- | --- |
| Target | `contracts/6529Gradient.sol:Gradient6529` |
| Compiler | `0.8.4+commit.c7e474f2`, Istanbul, optimizer disabled, runs field 200, IPFS metadata |
| Source SHA-256 | `d3d6748bc0210cefc1c559a09c8f210d63d250a3ae939a5b19ced5469f7a65b0` |
| Creation, 15,481 bytes | `b03202015807b92404b02276443d83fb7930f2697c8e0b0df0b5c271039a7a50` |
| Runtime, 12,401 bytes | `5b4fa617493cc45d34c4a21f8faed9ab1355c0340c7b0fcb224388123be4d0da` |

Run `forge build` and `python tools/check.py`. Both bytecode digests use SHA-256
of decoded bytes, including compiler metadata. The checker also compares the
Keccak-256 source hash from compiler metadata, the ABI and the storage layout.
For an independent source check, read `sources["contracts/6529Gradient.sol"].content`
from the Sourcify response, encode it as UTF-8 and compare it to the local file.

## Creation and later state

The [deployment transaction](https://eth.blockscout.com/tx/0x51dd94e11a593be96e7be2e41e9c2da4ad9b5a1e4f17ba8541a56644a1f8c264)
created the contract at block 13,360,863. The first event assigned administration
to the deployer, `0x5797893B168db34E4f421614d1A539715A4DdD70`. The next 101
events transferred consecutive IDs from zero to
`0xfD22004806A6846EA67ad883356be810F0428793`.

At [block 26,713,879](https://etherscan.io/block/26713879), the original token
recipient also held the administrator role. All 101 URI reads succeeded with
the [recorded prefix](../deployments/collection.json) followed by the ID.
All 100 SVGs matched the corresponding on-chain data. ID 50 returned empty data.
These observations say nothing about later ownership or updates.

## Repeat the historical reads

With `ETH_RPC_URL` set to an Ethereum mainnet archive endpoint that supports
batches of ten requests, run `python tools/mainnet.py` after building. The
script compares the Blockscout creation input and every event in order,
then checks the chain ID, block number, hash, timestamp, runtime and
administrator. It reads `ownerOf`, `tokenURI` and `tokenData` for every ID
and checks `balanceOf` for each distinct holder. It makes no transactions.
Keep provider credentials out of commits.

If Blockscout restricts the Python client, supply a local export with
`python tools/mainnet.py --events events.json`. The file has two fields.
`tx` holds the unmodified [transaction object](https://eth.blockscout.com/api/v2/transactions/0x51dd94e11a593be96e7be2e41e9c2da4ad9b5a1e4f17ba8541a56644a1f8c264)
and `logs` holds the concatenated `items` arrays from
[the logs endpoint](https://eth.blockscout.com/api/v2/transactions/0x51dd94e11a593be96e7be2e41e9c2da4ad9b5a1e4f17ba8541a56644a1f8c264/logs).
Pass each response's `next_page_params` as the next query until it is null.
The recorded check used this export path. The RPC queries still run live.

## Reconstruct the publication history

Save the [Blockscout transaction export](https://eth.blockscout.com/api?module=account&action=txlist&address=0x0C58Ef43fF3032005e472cB5709f8908aCb00205&startblock=13360863&endblock=13373107&sort=asc)
as `txlist.json` outside the repository. From the checkout root, run
`python tools/history.py ../txlist.json` with the path to your copy.
The checker selects successful direct calls to the two setters and
`transferOwnership` in ascending order. It re-encodes the arguments using
the local SVGs, checks every input byte, and follows the administrator
through the three ownership transfers. Its [index](../deployments/publication.csv)
covers blocks 13,360,863 through 13,373,107 inclusive. This comparison relies
on the explorer's transaction history. The separate RPC reads establish the
later state of the collection.

## Compare a newer block

Run `python tools/mainnet.py --finalized` with the same provider and optional
`--events` file. It selects one finalized block, uses that block number for
every read, and prints a candidate timestamp, block hash and supply summary.
It leaves tracked files unchanged. The historical checks expect all 101 IDs
to exist and the administrator, URIs and SVGs to match this record.

The pinned checks reproduce the December 26 record. Keep that snapshot
and the October 2021 transaction index intact. A successful comparison can
accompany a dated observation with the new block number, hash and holder count.
A failed RPC call provides no evidence of a burn or an ownership change.

If the comparison stops because the contract state changed, document the
change in a separate dated record. The current checker cannot validate a
post-burn or new-administrator snapshot.

- For a burn, verify the Transfer event to zero and the ID's absence with
  another provider at the same block. Record the ID and transaction. A new
  checker must reconcile the original 101 mints with confirmed burns and
  outstanding IDs, then check ownership, balances and metadata for surviving
  tokens. Keep the zero-burn checks for the original block.
- For an administrator change, trace subsequent OwnershipTransferred events
  from the last indexed administrator and compare the result with owner() at
  the later block. Keep these events outside the original publication window.
  A new checker must verify that chain of events before accepting a changed
  administrator.

## Scope of the file checks

The [art manifest](../deployments/art.json) anchors 302 local files to the
[original release](https://github.com/6529-Collections/6529-gradient/tree/ca1ede60dd799bc17c14a4abcdc867fb6914dcb9).
From the repository root, run `python tools/inventory.py` with Python 3.12.
The [verifier](../tools/inventory.py) checks each file against the manifest
and rebuilds the four IPFS directory identifiers (CIDv0) from the local bytes.
It uses the original UnixFS layout with 256 KiB chunks and DAG-PB nodes.
It compares the metadata directory with the recorded base URI and the PNG,
SVG and GIF directories with the addresses in the metadata.

The command also checks the [token inventory](../deployments/gradient-inventory.csv)
byte for byte. ID 50 has two empty SVG fields because its only image is a GIF.
Use `python tools/inventory.py --write` to regenerate the CSV after the file
and CID checks pass. These offline checks cannot confirm gateway availability.
