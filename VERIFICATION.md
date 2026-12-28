# Verify 6529 Gradient

Use the [specification](README.md) for expected behavior and the [catalogue](CATALOGUE.md) for individual transfers. The examples use a POSIX shell, Foundry 1.7.1 and Python 3.12. Start each section at the repository root. Ethereum reads require no signing key. Keep provider credentials out of the checkout.

1. [Read a token](#read-a-token)
2. [Recover the artwork](#recover-the-artwork)
3. [Verify local files](#verify-local-files)
4. [Verify the collection on Ethereum](#verify-the-collection-on-ethereum)
5. [Verify transfers and settlements](#verify-transfers-and-settlements)
6. [Verify the renderer](#verify-the-renderer)
7. [Client observations](#client-observations)
8. [Network rates](#network-rates)

## Read a token

Use Foundry and set `ETH_RPC_URL` to an Ethereum mainnet archive endpoint. These calls require no wallet. Pin all reads to the same block. The examples use [block 26,724,616](https://etherscan.io/block/26724616), after deployment of the renderer.

```sh
collection=0x0C58Ef43fF3032005e472cB5709f8908aCb00205
reader=0xb1730D9BEC5DC18C52A0c425A7bC7e499c1Deb4F
block=26724616

cast call "$collection" 'tokenURI(uint256)(string)' 50 --block "$block"
cast call "$collection" 'tokenData(uint256)(string)' 50 --block "$block"
cast call "$reader" 'originalJSON(uint256)(string)' 50 --block "$block"
cast call "$reader" 'tokenJSON(uint256)(string)' 50 --block "$block"
```

Compare the [expected results](README.md#read-results) with the decoded values. Cast quotes strings and escapes embedded quotes. The [original metadata](gradient-json/50) contains 459 bytes before that display formatting.

### Compare the documents

| Field | Historical JSON | Renderer display JSON |
| --- | --- | --- |
| `name`, `description`, `attributes` | Numbered name, empty description and three traits | Same values |
| `svg` | Gateway URL for stills, absent for #50 | Same value or omission |
| `image` | Gateway URL for a PNG or the GIF | `onchain:image/svg+xml` or `onchain:image/gif` |
| `metadata_contract` | Absent | Renderer address |

Read [#49](gradient-json/49) and [#50](gradient-json/50) side by side. The historical JSON also contains `platform`, `collection_name` and `external_url`. The display document preserves those fields.

### Inspect a holder and a still

Set `ETH_RPC_URL` to a mainnet provider with historical state access. These Foundry commands read the December 26 collection snapshot. They require no signing key.

```sh
contract=0x0C58Ef43fF3032005e472cB5709f8908aCb00205
cast call "$contract" 'ownerOf(uint256)(address)' 9 --block 26713879
cast call "$contract" 'tokenURI(uint256)(string)' 9 --block 26713879
cast call "$contract" 'tokenData(uint256)(string)' 9 --block 26713879
cast call "$contract" 'tokenData(uint256)(string)' 50 --block 26713879
```

At the recorded block, the second call returns `https://6529.mypinata.cloud/ipfs/QmVEAjABzeCG7nSQCc5T6E25ENt8UdgC6JGDTSRzkkTygu/9`. The third returns SVG text and the last returns `""`. Cast quotes strings for display. The [verification tool](tools/mainnet.py) compares decoded bytes before display formatting.

For another client, use the [ABI array](abi/Gradient6529.json) with chain ID 1. Read all fields at the same block. A successful call returning empty data differs from a revert for an absent token and from an RPC error. If every read fails, check whether the provider supports historical state at that block.

## Recover the artwork

The SVG for #49 fits in a single call. From the checkout root, read the bytes, verify their SHA-256 against the archive and save them to a new file.

```sh
reader=0xb1730D9BEC5DC18C52A0c425A7bC7e499c1Deb4F
cast call "$reader" 'metadata(uint256,string)(bytes)' 49 image --block 26724616 |
python -c '
import hashlib, json, sys
from pathlib import Path
result = sys.stdin.read().strip()
if not result:
    raise SystemExit("No RPC output. Check the endpoint and archive access.")
data = bytes.fromhex(result.removeprefix("0x"))
expected = json.loads(Path("deployments/art.json").read_text())["gradient-svg/049.svg"]
if hashlib.sha256(data).hexdigest() != expected:
    raise SystemExit("Unexpected SVG bytes")
with open("recovered-049.svg", "xb") as output:
    output.write(data)
'
```

Use a mainnet endpoint that accepts batched reads. The GIF for #50 can exceed an RPC provider’s response limit. Run the next command from the repository root. It retrieves the data contracts in small batches at one finalized block and verifies the assembled GIF before writing it.

```sh
python renderer/recover.py recovered-050.gif
```

The SHA-256 of #49 is `25bf2f19b1479befde3668cf6a8ffad5e7574ded62663c0dff13f2bfe193c931`. The expected GIF digest appears under [Reconstructing #50](README.md#reconstructing-50). Both commands leave existing files intact.

[Recovery](renderer/recover.py) checks the [manifest](renderer/gradient50.json) against the pinned record. It needs neither a compiler nor a local copy of the artwork. It reads the 112 code bodies at one finalized block, checks the block hash, removes the STOP bytes and verifies the complete file before writing. It never overwrites an existing file.

## Verify local files

Foundry downloads both pinned compilers on first use. After that, these commands need no network access. The renderer check uses a disposable local Anvil node. See [Testing](TESTING.md) for the full behavior and coverage suites.

```sh
forge build
python tools/check.py
python tools/inventory.py
python tools/distribution.py
(
  cd renderer
  forge build
  python verify.py
)
```

### Source and bytecode

[Sourcify](https://sourcify.dev/server/v2/contract/1/0x0C58Ef43fF3032005e472cB5709f8908aCb00205?fields=all) reports exact creation and runtime matches for the [mainnet deployment](deployments/mainnet.json). The source is one flattened Solidity file. Its path, whitespace and final newlines affect the metadata hash. Keep [the original bytes](contracts/6529Gradient.sol) intact, including the trailing blank lines. The [ABI](abi/Gradient6529.json) and [storage layout](abi/storage.json) describe that build.

This verification covers Ethereum mainnet. The original repository also listed Rinkeby address `0xa423b2c73584312d3f166f827d2d09f0eb63efa5`. This record makes no bytecode or issuance claim about that testnet address.

| Input or output | Value |
| --- | --- |
| Target | `contracts/6529Gradient.sol:Gradient6529` |
| Compiler | `0.8.4+commit.c7e474f2`, Istanbul, optimizer disabled, runs field 200, IPFS metadata |
| Source SHA-256 | `d3d6748bc0210cefc1c559a09c8f210d63d250a3ae939a5b19ced5469f7a65b0` |
| Creation, 15,481 bytes | `b03202015807b92404b02276443d83fb7930f2697c8e0b0df0b5c271039a7a50` |
| Runtime, 12,401 bytes | `5b4fa617493cc45d34c4a21f8faed9ab1355c0340c7b0fcb224388123be4d0da` |

Run `forge build` and `python tools/check.py`. Both bytecode digests use SHA-256 of decoded bytes, including compiler metadata. The checker also compares the Keccak-256 source hash from compiler metadata, the ABI and the storage layout. For an independent source check, read `sources["contracts/6529Gradient.sol"].content` from the Sourcify response, encode it as UTF-8 and compare it to the local file.

### Function selectors

Each selector identifies one call in the [compiled ABI](abi/Gradient6529.json). The two `safeTransferFrom` overloads have distinct selectors. Use `forge inspect Gradient6529 methodIdentifiers` from the repository root to reproduce the table.

| Call | Selector |
| --- | --- |
| `approve(address,uint256)` | `0x095ea7b3` |
| `balanceOf(address)` | `0x70a08231` |
| `burn(uint256)` | `0x42966c68` |
| `getApproved(uint256)` | `0x081812fc` |
| `isApprovedForAll(address,address)` | `0xe985e9c5` |
| `name()` | `0x06fdde03` |
| `owner()` | `0x8da5cb5b` |
| `ownerOf(uint256)` | `0x6352211e` |
| `renounceOwnership()` | `0x715018a6` |
| `safeTransferFrom(address,address,uint256)` | `0x42842e0e` |
| `safeTransferFrom(address,address,uint256,bytes)` | `0xb88d4fde` |
| `setApprovalForAll(address,bool)` | `0xa22cb465` |
| `setBaseURI(string)` | `0x55f804b3` |
| `setTokenData(uint256,string)` | `0xf61a2699` |
| `supportsInterface(bytes4)` | `0x01ffc9a7` |
| `symbol()` | `0x95d89b41` |
| `tokenData(uint256)` | `0xb4b5b48f` |
| `tokenURI(uint256)` | `0xc87b56dd` |
| `transferFrom(address,address,uint256)` | `0x23b872dd` |
| `transferOwnership(address)` | `0xf2fde38b` |

### Scope of the file checks

The [art manifest](deployments/art.json) anchors 302 local files to the [original release](https://github.com/6529-Collections/6529-gradient/tree/ca1ede60dd799bc17c14a4abcdc867fb6914dcb9). From the repository root, run `python tools/inventory.py` with Python 3.12. The [verifier](tools/inventory.py) checks each file against the manifest and rebuilds the four IPFS directory identifiers (CIDv0) from the local bytes. It uses the original UnixFS layout with 256 KiB chunks and DAG-PB nodes. It compares the metadata directory with the recorded base URI and the PNG, SVG and GIF directories with the addresses in the metadata.

The command also checks the [token inventory](deployments/gradient-inventory.csv) byte for byte. ID 50 has two empty SVG fields because its only image is a GIF. Use `python tools/inventory.py --write` to regenerate the CSV after the file and CID checks pass. These offline checks cannot confirm gateway availability.

## Verify the collection on Ethereum

### Creation and later state

The [deployment transaction](https://eth.blockscout.com/tx/0x51dd94e11a593be96e7be2e41e9c2da4ad9b5a1e4f17ba8541a56644a1f8c264) created the contract at block 13,360,863. The first event assigned administration to the deployer, `0x5797893B168db34E4f421614d1A539715A4DdD70`. The next 101 events transferred consecutive IDs from zero to `0xfD22004806A6846EA67ad883356be810F0428793`.

At [block 26,713,879](https://etherscan.io/block/26713879), the original token recipient also held the administrator role. All 101 URI reads succeeded with the [recorded prefix](deployments/collection.json) followed by the ID. All 100 SVGs matched the corresponding on-chain data. ID 50 returned empty data. These observations say nothing about later ownership or updates.

### Repeat the historical reads

With `ETH_RPC_URL` set to an Ethereum mainnet archive endpoint that supports batches of ten requests, run `python tools/mainnet.py` after building. The script compares the Blockscout creation input and every event in order, then checks the chain ID, block number, hash, timestamp, runtime and administrator. It reads `ownerOf`, `tokenURI` and `tokenData` for every ID and checks `balanceOf` for each distinct holder. It makes no transactions. Keep provider credentials out of commits.

If Blockscout restricts the Python client, supply a local export with `python tools/mainnet.py --events events.json`. The file has two fields. `tx` holds the unmodified [transaction object](https://eth.blockscout.com/api/v2/transactions/0x51dd94e11a593be96e7be2e41e9c2da4ad9b5a1e4f17ba8541a56644a1f8c264) and `logs` holds the concatenated `items` arrays from [the logs endpoint](https://eth.blockscout.com/api/v2/transactions/0x51dd94e11a593be96e7be2e41e9c2da4ad9b5a1e4f17ba8541a56644a1f8c264/logs). Pass each response's `next_page_params` as the next query until it is null. The recorded check used this export path. The RPC queries still run live.

### Reconstruct the publication history

Save the [Blockscout transaction export](https://eth.blockscout.com/api?module=account&action=txlist&address=0x0C58Ef43fF3032005e472cB5709f8908aCb00205&startblock=13360863&endblock=13373107&sort=asc) as `txlist.json` outside the repository. From the checkout root, run `python tools/history.py ../txlist.json` with the path to your copy. The checker selects successful direct calls to the two setters and `transferOwnership` in ascending order. It re-encodes the arguments using the local SVGs, checks every input byte, and follows the administrator through the three ownership transfers. Its [index](deployments/publication.csv) covers blocks 13,360,863 through 13,373,107 inclusive. This comparison relies on the explorer's transaction history. The separate RPC reads establish the later state of the collection.

### Compare a newer block

Run `python tools/mainnet.py --finalized` with the same provider and optional `--events` file. It selects one finalized block, uses that block number for every read, and prints a candidate timestamp, block hash and supply summary. It leaves tracked files unchanged. The historical checks expect all 101 IDs to exist and the administrator, URIs and SVGs to match this record.

The pinned checks reproduce the December 26 record. Keep that snapshot and the October 2021 transaction index intact. A successful comparison can accompany a dated observation with the new block number, hash and holder count. A failed RPC call provides no evidence of a burn or an ownership change.

If the comparison stops because the contract state changed, document the change in a separate dated record. The current checker cannot validate a post-burn or new-administrator snapshot.

- For a burn, verify the Transfer event to zero and the ID's absence with another provider at the same block. Record the ID and transaction. A new checker must reconcile the original 101 mints with confirmed burns and outstanding IDs, then check ownership, balances and metadata for surviving tokens. Keep the zero-burn checks for the original block.
- For an administrator change, trace subsequent OwnershipTransferred events from the last indexed administrator and compare the result with owner() at the later block. Keep these events outside the original publication window. A new checker must verify that chain of events before accepting a changed administrator.

## Verify transfers and settlements

### Interpret Wyvern orders

Each price comes from the matching OpenSea Wyvern `OrdersMatched` event. The ledger separates the gross price, the exchange deduction of 12.5% and the amount left to the seller. It excludes gas and any later fee distribution. Read decimal strings as exact amounts. The `price_wei` column gives integer units.

- The 60 WETH matches share a submitter, a seven-day settlement window, a zero sell fee recipient and the same static validator. These features and the contemporary auction announcements support the English-style classification. Wyvern records the final match as a fixed order. The sell order timestamps describe contract parameters. They cannot establish the public listing time or reconstruct losing bids.
- The 13 Dutch orders carry the declining-price flag. Each price starts at `sell_base` and falls toward 0.6529 ETH. Subtract the elapsed fraction of the full price drop, rounding the drop down to whole wei. The [worked example](README.md#auction-settlements) reconciles #35 with the receipt.
- Eight native ETH matches used constant prices. For all 21 ETH sales, the original comparison checked the seller, fee and refund amounts against internal transfers. For WETH it used the token transfer logs.

### Check the receipts

Run `python tools/distribution.py` offline. It checks the recorded files, replays the ownership chain, reconciles the two ledgers and checks settlement arithmetic. A digest detects edits to the reviewed record. Independent verification requires external evidence.

Save the [Blockscout transfer export](https://eth.blockscout.com/api?module=logs&action=getLogs&fromBlock=13360863&toBlock=26722319&address=0x0c58ef43ff3032005e472cb5709f8908acb00205&topic0=0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef) as `logs.json` outside the checkout. For each distinct first transfer hash, save the [transaction logs](https://eth.blockscout.com/api/v2/transactions/0x58eb6a17b75e4ce39b5d329621a877d819430fe47c0bf05eca6a1f2c23aad2c5/logs) as `logs-HASH.json` in the same directory, including the `0x` prefix. Use the following command with the paths to those exports.

```sh
python tools/distribution.py --logs ../exports/logs.json --receipts ../exports
```

This compares all transfer events and the 81 order matches. To check order terms separately, inspect the transaction's `atomicMatch_` input on Etherscan. The sell order uses `uints[13..16]` for base price, drop, start and expiry. Compare the payment traces and WETH logs with the price and fee columns. Keep the original record when adding a later observation. Include the new block number, hash, UTC time and a comparison of every final owner.

## Verify the renderer

| Ethereum mainnet contract | Purpose |
| --- | --- |
| [`0x0C58Ef43fF3032005e472cB5709f8908aCb00205`](https://etherscan.io/address/0x0C58Ef43fF3032005e472cB5709f8908aCb00205) | Original collection, ownership and live token URIs |
| [`0xb1730D9BEC5DC18C52A0c425A7bC7e499c1Deb4F`](https://etherscan.io/address/0xb1730D9BEC5DC18C52A0c425A7bC7e499c1Deb4F) | [Reader ABI](renderer/deployments/GradientRenderer.abi.json), IDs 0–100 |
| [`0x280284B22547A05AEdFCd52f11fFA893364b480A`](https://etherscan.io/address/0x280284B22547A05AEdFCd52f11fFA893364b480A) | [Test collection ABI](renderer/deployments/RenderCompatibilityTest.abi.json), two retired samples |
| [`0xeD05a625EB18b99e7e87d333161760EA22280f9c`](https://etherscan.io/address/0xeD05a625EB18b99e7e87d333161760EA22280f9c) | [Metadata Path Test - No Value](#what-opensea-displayed), two retired samples |

### Renderer interface

| Method | Result |
| --- | --- |
| `resolveMode()` | The bytes32 value `auto` |
| `supportsInterface(bytes4)` | ERC-165 (`0x01ffc9a7`) and ERC-8048 (`0xdf670be1`) |
| `originalJSON(uint256)` | Exact bytes of the [historical JSON](gradient-json), returned as a string |
| `tokenJSON(uint256)` | Historical fields with the display image and this reader's address. Keeps the historical SVG link where one exists. |
| `metadata(uint256,string)` | Original file bytes for `image`. An unset key returns empty bytes. |
| `gifPart(uint256)` | Address for a zero-based part index, even if its code is missing |
| `gifChunk(uint256)` | Verified payload for that index without its STOP byte |

IDs above 100 revert with `InvalidToken(id)` even for an unknown key. The reader covers the original issuance. It cannot attest to ownership, existence after a burn or the active metadata pointer. It rejects ETH and unknown selectors and emits no events. The ABI includes the ERC-8048 event declaration for compatibility.

### Verify the GIF parts

[GradientGIF](renderer/src/GradientGIF.sol) embeds 112 ordered rows. Each holds a 20-byte address and a 32-byte Keccak-256 hash of the complete runtime. For each part, read its code with `eth_getCode` at the same block. Check the leading zero byte and remove it once. Concatenate payloads in order. Parts 0–110 each supply 24,575 bytes. Part 111 supplies 13,611.

The [ledger](renderer/deployments/parts.csv) records each code hash as SHA-256 for verification outside the EVM. The CREATE2 factory is [`0x4e59b44847b379578588920cA78FbF26c0B4956C`](https://etherscan.io/address/0x4e59b44847b379578588920cA78FbF26c0B4956C). Its input is the recorded salt followed by `0x61`, a two-byte big-endian runtime length, `0x80600a5f395ff3` and the full runtime. The [independent address test](renderer/test/GIFBase.sol) derives the salt from the title, original file digest and decimal index. Storage used 599,985,591 gas in blocks 26,723,642 through 26,724,269 and cost 0.058743049043785810 ETH.

The reader returns `InvalidPart(index)` above 111 and `PartUnavailable(index)` when a code hash differs. A full read also checks the assembled digest and reverts with `ImageMismatch()` on a mismatch. A failed part leaves other chunks and static works readable.

The full ABI response contains 5,483,010 hex characters including `0x`. The [local replay](TESTING.md) measured 16,067,919 gas for a direct call to `metadata(50, "image")` on Anvil. The receipt includes intrinsic gas. An RPC simulation costs no ETH. Providers can limit call gas or response size. Use [chunk recovery](#recover-the-artwork) in that case. A client that requires a single call must accept the full response. Contracts that copy the result into memory pay for the copy and memory expansion too. Use `gifChunk` across separate calls to bound that cost.

### Deployment record

The renderer and the first test collection used Solidity `0.8.30+commit.73712a01`, Cancun, the optimizer at 200 runs and IPFS metadata hashes. The [record](renderer/deployments/mainnet.json) pins compiler settings, source hashes, constructor inputs, runtimes, fees and storage. Run `forge build` in `renderer/`. Changing Solidity comments or source paths can change the compiler metadata and the resulting bytes.

| Deployment on December 27, 2026 | Block | Runtime | Gas |
| --- | ---: | ---: | ---: |
| [Renderer](https://etherscan.io/tx/0x033c2a13afea12fa650eab57bf56286dde1ab2f3511952fe8e89711dc62fed82) | 26,724,607 | 11,636 bytes | 2,569,097 |
| [Test collection](https://etherscan.io/tx/0x6fdb3cd76fe821313c974826c35b0ee350388e50d752c95be59648abfa286c86) | 26,724,609 | 3,256 bytes | 792,572 |

The renderer takes no constructor arguments. The test constructor takes the renderer address. Both that address and the deploying holder appear inside the deployed test runtime. [Replaying creation](TESTING.md#reproduce-locally) resolves both immutable values before comparing bytes. The two deployments together cost 0.000185300324593835 ETH, separate from GIF storage.

### Compare against Ethereum

Both commands check the compiled artifacts before making any network calls. Run them from the repository root after the [local builds](#verify-local-files). To recover the file without a build, use [recover.py](renderer/recover.py).

Set `ETH_RPC_URL` to a trusted Ethereum mainnet endpoint. The release comparison needs historical state, batch requests and a response of about 5.5 MB. The finality check needs only recent state and small batches. Both modes issue reads only. Neither changes a URI or starts Anvil.

```sh
(
  cd renderer
  python verify.py --mainnet
  python verify.py --mainnet-parts
)
```

The first run checks creation transactions, receipts, code, archive, display metadata, all artwork and the sample documents against the pinned block. The [storage check](renderer/storage.py) compares all 112 factory inputs and receipts. The second run independently recovers the GIF at finality. Use `--mainnet-parts --block 26724616` for a particular block. A provider error alone says nothing about whether a file is intact. See [limits and recovery](SECURITY.md#preservation-and-recovery) and [reporting](SECURITY.md).

## Client observations

On December 27, 2026, two Ethereum test collections each issued a still sample (#49) and an animated sample (#50). The tests used separate ERC-721 addresses. Neither changed the [original collection](README.md).

At block 26,724,616 the first [test collection](renderer/src/RenderCompatibilityTest.sol) returned `web3://0x280284b22547a05aedfcd52f11ffa893364b480a/tokenJSON/50` for its animated sample. The document names the reader in the top-level `metadata_contract` field. Both paths then use the same call on the reader. The second experiment also tested a URI that fetched the entire document from the reader. The holder has since burned both pairs of samples.

### What OpenSea displayed

| Test | Source of the JSON | Source of the image |
| --- | --- | --- |
| [Render Compatibility Test](https://etherscan.io/address/0x280284B22547A05AEdFCd52f11fFA893364b480A) | The test contract supplied a neutral document. | The renderer supplied the file. |
| [Metadata Path Test - No Value](https://etherscan.io/address/0xeD05a625EB18b99e7e87d333161760EA22280f9c) | The token URI pointed directly to the renderer’s `tokenJSON` method. | The renderer supplied the file. |

OpenSea displayed the still and played the animation in both tests. In the second test, the pages also showed the original Gradient names and three traits for each work. The second contract returned this exact URI for #50.

```text
web3://0xb1730d9bec5dc18c52a0c425a7bc7e499c1deb4f/tokenJSON/50
```

These were browser observations before the burns. Transaction receipts establish issuance and burns. They cannot establish what a particular website displayed. The [release replay](TESTING.md) covers the renderer and the first sample contract. It excludes the second sample contract.

### Sample transactions

| Collection | Mint both | Burn #49 | Burn #50 |
| --- | --- | --- | --- |
| Render Compatibility Test | [26,724,609](https://etherscan.io/tx/0x6fdb3cd76fe821313c974826c35b0ee350388e50d752c95be59648abfa286c86) | [26,724,816](https://etherscan.io/tx/0x3f2ec489298657a33b02991f717a3cdbe005239f81405a650c7426b97c1cac95) | [26,724,818](https://etherscan.io/tx/0x393e2e34c2c8682e7964ebc4843bcc64099c95da15ff1c600cdb3314394b8b30) |
| Metadata Path Test - No Value | [26,724,803](https://etherscan.io/tx/0xb9bf07eb54e7678eefa227fbae73b552130ae116fcc10c7c013e6ff131ca89c2) | [26,724,812](https://etherscan.io/tx/0x88875aee7f0898afecf37e62fd62aa24dce985682161428e64c07fb811c7c5f7) | [26,724,814](https://etherscan.io/tx/0x01707c68286aa8d401170160c66b1390122c4874c3300638295d0fba3a801801) |

Both test collections had zero outstanding supply at [block 26,724,836](https://etherscan.io/block/26724836), hash `0xa9e8fdbd0c546e32869dd6a402bf40a22258d9e6c9e51c83209f6244a18b950a`. To reproduce the second URI read, call `tokenURI(50)` on the second test collection at block 26,724,810. A read after the burn reverts.

### What 6529 tested

A local replay substituted the reader URI for each of the 101 IDs. The 6529 workers read the documents, verified the image hashes and produced four files per ID. A second audit requested no repairs. A browser decoded all 101 thumbnails and showed the animation on both the gallery and detail pages. The replay used local storage.

On December 28, 2026, 6529 deployed [support for the fixed reader](https://github.com/6529-Collections/6529seize-backend/pull/3079). The release updated the [image worker](https://github.com/6529-Collections/6529seize-backend/actions/runs/52192252571) and then the [NFT indexer](https://github.com/6529-Collections/6529seize-backend/actions/runs/52192533715). The [implementation](https://github.com/6529-Collections/6529seize-backend/blob/80c320a853c4dfe397433b0e0370ab1744cde3a3/src/media/gradient-renderer.ts) checks the original collection address, exact reader path and matching decimal token ID. It compares each image with a pinned SHA-256 before upload.

The original collection still returned gateway URLs at the [December 28 census](CATALOGUE.md#supply). The release therefore did not exercise a production reindex of the original tokens through the renderer. Other clients can lack a `web3://` resolver or impose response limits on the [full GIF read](#verify-the-gif-parts).

### First test contract

The first test ERC-721 issued two IDs, 49 and 50. Its outstanding supply fell to zero at block 26,724,818. Its constructor sets the holder and renderer permanently and emits `Transfer` from zero and `Locked` for each sample. Both samples follow [ERC-5192](https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/ERCS/erc-5192.md). There are no further mints or metadata setters.

| Methods | Behavior |
| --- | --- |
| `name()`, `symbol()`, `contractURI()` | Render Compatibility Test, RCTEST and a Base64 JSON collection document |
| `renderer()`, `resolveMode()`, `tokenURI(uint256)`, `tokenJSON(uint256)` | Fixed reader address, automatic mode, URI and neutral sample document |
| `supportsInterface(bytes4)` | ERC-165, ERC-721, ERC-721 metadata and ERC-5192 |
| `totalSupply()`, `balanceOf(address)`, `ownerOf(uint256)`, `locked(uint256)` | Current sample count, balances, holder and permanent lock |
| `getApproved(uint256)`, `isApprovedForAll(address,address)` | Zero address and false |
| `approve(address,uint256)`, `setApprovalForAll(address,bool)` | Revert with `Nontransferable()` |
| `transferFrom(address,address,uint256)`, `safeTransferFrom(address,address,uint256)`, `safeTransferFrom(address,address,uint256,bytes)` | Revert with `Nontransferable()` |
| `burn(uint256)` | Only the holder can retire a sample. It emits `Transfer` to zero. The reader and original collection remain unchanged. |

The only storage word is the active mask in slot 0. Bits 0 and 1 represent 49 and 50. A burn clears one bit. Unknown or retired IDs revert with `UnknownSample()` on per-ID reads. Other callers attempting to burn get `NotHolder()`. A zero balance-query address or a reader without code at construction gives `InvalidAddress()`.

## Network rates

The December 28 comparison covered 101 Gradients and 592 Meme Cards in the [NFT index](https://api.6529.io/api/nfts?page_size=101&page=1). The [NextGen index](https://api.6529.io/api/nextgen/collections) listed one collection, Pebbles, with 1,000 tokens. For a later comparison, follow every page in both indexes, check distinct IDs and compare the `hodl_rate` values rounded to two decimals. Record the date and rules alongside the result. These API links return current data.

The [dated TDH table](README.md#gradient-in-the-6529-protocol) uses three sources.

- [Gradient records](https://api.6529.io/api/nfts/gradients?page_size=101)
- [NakamotoFreedom](https://api.6529.io/api/nfts?id=4&contract=0x33fd426905f149f8376e227d0c9d3340aad17af1)
- [Pebbles](https://api.6529.io/api/nextgen/collections/1/tokens)

Check `gradients` in the [multiplier rules](https://api.6529.io/api/tdh/rules) separately. The Ethereum reads cannot verify these network policies.
