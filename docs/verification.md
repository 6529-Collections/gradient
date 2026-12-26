# Reproduce the Ethereum record

## Source and bytecode

[Sourcify](https://sourcify.dev/server/v2/contract/1/0x0C58Ef43fF3032005e472cB5709f8908aCb00205?fields=all)
reports exact creation and runtime matches for the [mainnet deployment](../deployments/mainnet.json).
The source is one flattened Solidity file. Its path, whitespace and final newlines
affect the metadata hash. Keep [the original bytes](../contracts/6529Gradient.sol)
intact, including the trailing blank lines.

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

At [block 26,710,824](https://etherscan.io/block/26710824), the original token
recipient also held the administrator role. All 101 URI reads succeeded with
the [recorded prefix](../deployments/collection.json) followed by the ID.
All 100 SVGs matched the corresponding on-chain data. ID 50 returned empty data.
These observations say nothing about later ownership or updates.

## Repeat the historical reads

With `ETH_RPC_URL` set to an Ethereum mainnet archive endpoint that supports
batches of ten requests, run `python tools/mainnet.py` after building. The
script compares the Blockscout creation input and every event in order,
then checks the chain ID, block hash, runtime, administrator and 202 token
reads. It makes no transactions. Keep provider credentials out of commits.

If Blockscout restricts the Python client, supply a local export with
`python tools/mainnet.py --events events.json`. The file has two fields.
`tx` holds the unmodified [transaction object](https://eth.blockscout.com/api/v2/transactions/0x51dd94e11a593be96e7be2e41e9c2da4ad9b5a1e4f17ba8541a56644a1f8c264)
and `logs` holds the concatenated `items` arrays from
[the logs endpoint](https://eth.blockscout.com/api/v2/transactions/0x51dd94e11a593be96e7be2e41e9c2da4ad9b5a1e4f17ba8541a56644a1f8c264/logs).
Pass each response's `next_page_params` as the next query until it is null.
The recorded check used this export path. The RPC queries still run live.

The [art manifest](../deployments/art.json) anchors 302 local files to the
[original release](https://github.com/6529-Collections/gradient/tree/ca1ede60dd799bc17c14a4abcdc867fb6914dcb9).
Path and hash checks detect local changes. They do not prove that a gateway
serves those files or that the off-chain files will remain available.
