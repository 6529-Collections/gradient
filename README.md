# 6529 Gradient

**6529 Gradient was the original 6529 NFT.**

| Property | Value |
| --- | --- |
| Network | Ethereum mainnet · chain ID 1 |
| Collection | [`0x0C58Ef43fF3032005e472cB5709f8908aCb00205`](https://etherscan.io/address/0x0C58Ef43fF3032005e472cB5709f8908aCb00205#code) |
| Standard | [ERC-721](https://eips.ethereum.org/EIPS/eip-721) · `6529 Gradient` · `6529G` |
| Artist | 6529er |
| Created | October 5, 2021 · [block 13,360,863](https://etherscan.io/block/13360863) |
| Issuance | Complete · 101 works · IDs 0 through 100 |
| Renderer | [`0xb1730D9BEC5DC18C52A0c425A7bC7e499c1Deb4F`](https://etherscan.io/address/0xb1730D9BEC5DC18C52A0c425A7bC7e499c1Deb4F#code) · December 27, 2026 |

## Abstract

6529er designed the 6529 symbol. For Gradient, he made 101 variations of it. The first is black on white. The last is white on black. The one in the middle moves.

| [#0](gradient-json/0) | [#33](gradient-json/33) | [#49](gradient-json/49) | [#50](gradient-json/50) | [#51](gradient-json/51) | [#67](gradient-json/67) | [#100](gradient-json/100) |
| --- | --- | --- | --- | --- | --- | --- |
| ![Black on white](gradient-image/000.png) | ![Dark grey on white](gradient-image/033.png) | ![Last grey on white](gradient-image/049.png) | ![The animated midpoint](gradient-gif/050.gif) | ![First grey on black](gradient-image/051.png) | ![Light grey on black](gradient-image/067.png) | ![White on black](gradient-image/100.png) |

One Ethereum transaction minted the entire collection. The contract permits transfers and permanent burns. It has no further mint function. The administrator can change the metadata for every live token.

**All 101 works can be recovered from Ethereum.** A separate renderer reproduces the original metadata and 100 SVGs. It also assembles the animated GIF for #50.

At [block 26,728,840](https://etherscan.io/block/26728840) on December 28, 2026, the original contract held 100 SVGs and an empty string for #50. All 101 token URIs still directed clients to IPFS through an HTTPS gateway.

## Table of contents

1. [Motivation][motivation]
2. [The collection][collection] · [All 101 works][catalogue]
3. [Specification][spec] · [Initial state][initial] · [State transitions][transitions] · [Invariants][invariants]
4. [Metadata and rendering][metadata] · [Reconstructing #50][gif]
5. [Rationale][rationale]
6. [Genesis and distribution][history] · [Auction settlements][sales] · [Supply and ownership][census]
7. [Gradient in the 6529 protocol][protocol]
8. [Backwards compatibility][compatibility]
9. [Test cases][cases] · [Read a token][read] · [Recover the artwork][recovery]
10. [Reference implementations and verification][verification]
11. [Security considerations][security]
12. [Corrections and licensing][licensing]

## Motivation

The idea was to give the earliest believers in 6529 a [flag to fly](https://fatesensation.com/wp-content/uploads/2025/11/20251105-The-Memes-SZN13-Artist-Brief.pdf#page=14).

On October 5, 2021, three minutes after the [mint](https://etherscan.io/tx/0x51dd94e11a593be96e7be2e41e9c2da4ad9b5a1e4f17ba8541a56644a1f8c264), punk6529 began a [100-post thread](https://x.com/punk6529/status/1445468399656595456). Gradient first appeared by name in post 84. The four examples were #0, #33, #67 and #100.

There was no roadmap, no governance token and no promise of future benefits. [Post 87](https://threadreaderapp.com/thread/1445468399656595456.html) gave the entire case for buying one.

> Should you buy it? Only if you like @6529er's art at a price you can afford.

The description field in [every Gradient](gradient-json) is blank.

Total Days Held (TDH) came later. By December 2026, a Gradient carried the [highest base TDH rate][protocol] of any NFT in the 6529 network.

## The collection

The [launch thread](docs/collection.md) described 100 shades. Post 89 singled out #50. It moves. The mint receipt records 101 IDs. The original metadata identifies 100 still works and one animation.

| ID | Count | Background | Original display file | Original contract data at block 26,728,840 |
| --- | ---: | --- | --- | --- |
| 0–49 | 50 | White | PNG | SVG |
| 50 | 1 | Black and white | GIF | Empty string |
| 51–100 | 50 | Black | PNG | SVG |

For a still work with ID `i`, the red, green and blue channels of the symbol have the same value.

```text
channel(i) = floor((255 × i + 50) / 100)
```

The symbol gets lighter at each step. [#49](gradient-svg/049.svg) uses `#7d7d7d` on white. [#51](gradient-svg/051.svg) uses `#828282` on black. The background changes between them.

### All 101 works

<details>
<summary>Show the full sequence, from #0 through #100</summary>

Select a number to read the original metadata for that work. The [standalone catalogue](docs/catalogue.md) shows the same sequence.

#### White ground · #0–49

| [#0](gradient-json/0) | [#1](gradient-json/1) | [#2](gradient-json/2) | [#3](gradient-json/3) | [#4](gradient-json/4) |
| --- | --- | --- | --- | --- |
| ![Gradient 0](gradient-image/000.png) | ![Gradient 1](gradient-image/001.png) | ![Gradient 2](gradient-image/002.png) | ![Gradient 3](gradient-image/003.png) | ![Gradient 4](gradient-image/004.png) |

| [#5](gradient-json/5) | [#6](gradient-json/6) | [#7](gradient-json/7) | [#8](gradient-json/8) | [#9](gradient-json/9) |
| --- | --- | --- | --- | --- |
| ![Gradient 5](gradient-image/005.png) | ![Gradient 6](gradient-image/006.png) | ![Gradient 7](gradient-image/007.png) | ![Gradient 8](gradient-image/008.png) | ![Gradient 9](gradient-image/009.png) |

| [#10](gradient-json/10) | [#11](gradient-json/11) | [#12](gradient-json/12) | [#13](gradient-json/13) | [#14](gradient-json/14) |
| --- | --- | --- | --- | --- |
| ![Gradient 10](gradient-image/010.png) | ![Gradient 11](gradient-image/011.png) | ![Gradient 12](gradient-image/012.png) | ![Gradient 13](gradient-image/013.png) | ![Gradient 14](gradient-image/014.png) |

| [#15](gradient-json/15) | [#16](gradient-json/16) | [#17](gradient-json/17) | [#18](gradient-json/18) | [#19](gradient-json/19) |
| --- | --- | --- | --- | --- |
| ![Gradient 15](gradient-image/015.png) | ![Gradient 16](gradient-image/016.png) | ![Gradient 17](gradient-image/017.png) | ![Gradient 18](gradient-image/018.png) | ![Gradient 19](gradient-image/019.png) |

| [#20](gradient-json/20) | [#21](gradient-json/21) | [#22](gradient-json/22) | [#23](gradient-json/23) | [#24](gradient-json/24) |
| --- | --- | --- | --- | --- |
| ![Gradient 20](gradient-image/020.png) | ![Gradient 21](gradient-image/021.png) | ![Gradient 22](gradient-image/022.png) | ![Gradient 23](gradient-image/023.png) | ![Gradient 24](gradient-image/024.png) |

| [#25](gradient-json/25) | [#26](gradient-json/26) | [#27](gradient-json/27) | [#28](gradient-json/28) | [#29](gradient-json/29) |
| --- | --- | --- | --- | --- |
| ![Gradient 25](gradient-image/025.png) | ![Gradient 26](gradient-image/026.png) | ![Gradient 27](gradient-image/027.png) | ![Gradient 28](gradient-image/028.png) | ![Gradient 29](gradient-image/029.png) |

| [#30](gradient-json/30) | [#31](gradient-json/31) | [#32](gradient-json/32) | [#33](gradient-json/33) | [#34](gradient-json/34) |
| --- | --- | --- | --- | --- |
| ![Gradient 30](gradient-image/030.png) | ![Gradient 31](gradient-image/031.png) | ![Gradient 32](gradient-image/032.png) | ![Gradient 33](gradient-image/033.png) | ![Gradient 34](gradient-image/034.png) |

| [#35](gradient-json/35) | [#36](gradient-json/36) | [#37](gradient-json/37) | [#38](gradient-json/38) | [#39](gradient-json/39) |
| --- | --- | --- | --- | --- |
| ![Gradient 35](gradient-image/035.png) | ![Gradient 36](gradient-image/036.png) | ![Gradient 37](gradient-image/037.png) | ![Gradient 38](gradient-image/038.png) | ![Gradient 39](gradient-image/039.png) |

| [#40](gradient-json/40) | [#41](gradient-json/41) | [#42](gradient-json/42) | [#43](gradient-json/43) | [#44](gradient-json/44) |
| --- | --- | --- | --- | --- |
| ![Gradient 40](gradient-image/040.png) | ![Gradient 41](gradient-image/041.png) | ![Gradient 42](gradient-image/042.png) | ![Gradient 43](gradient-image/043.png) | ![Gradient 44](gradient-image/044.png) |

| [#45](gradient-json/45) | [#46](gradient-json/46) | [#47](gradient-json/47) | [#48](gradient-json/48) | [#49](gradient-json/49) |
| --- | --- | --- | --- | --- |
| ![Gradient 45](gradient-image/045.png) | ![Gradient 46](gradient-image/046.png) | ![Gradient 47](gradient-image/047.png) | ![Gradient 48](gradient-image/048.png) | ![Gradient 49](gradient-image/049.png) |

#### The midpoint · #50

[Gradient #50](gradient-json/50)

![Gradient 50 in motion](gradient-gif/050.gif)

#### Black ground · #51–100

| [#51](gradient-json/51) | [#52](gradient-json/52) | [#53](gradient-json/53) | [#54](gradient-json/54) | [#55](gradient-json/55) |
| --- | --- | --- | --- | --- |
| ![Gradient 51](gradient-image/051.png) | ![Gradient 52](gradient-image/052.png) | ![Gradient 53](gradient-image/053.png) | ![Gradient 54](gradient-image/054.png) | ![Gradient 55](gradient-image/055.png) |

| [#56](gradient-json/56) | [#57](gradient-json/57) | [#58](gradient-json/58) | [#59](gradient-json/59) | [#60](gradient-json/60) |
| --- | --- | --- | --- | --- |
| ![Gradient 56](gradient-image/056.png) | ![Gradient 57](gradient-image/057.png) | ![Gradient 58](gradient-image/058.png) | ![Gradient 59](gradient-image/059.png) | ![Gradient 60](gradient-image/060.png) |

| [#61](gradient-json/61) | [#62](gradient-json/62) | [#63](gradient-json/63) | [#64](gradient-json/64) | [#65](gradient-json/65) |
| --- | --- | --- | --- | --- |
| ![Gradient 61](gradient-image/061.png) | ![Gradient 62](gradient-image/062.png) | ![Gradient 63](gradient-image/063.png) | ![Gradient 64](gradient-image/064.png) | ![Gradient 65](gradient-image/065.png) |

| [#66](gradient-json/66) | [#67](gradient-json/67) | [#68](gradient-json/68) | [#69](gradient-json/69) | [#70](gradient-json/70) |
| --- | --- | --- | --- | --- |
| ![Gradient 66](gradient-image/066.png) | ![Gradient 67](gradient-image/067.png) | ![Gradient 68](gradient-image/068.png) | ![Gradient 69](gradient-image/069.png) | ![Gradient 70](gradient-image/070.png) |

| [#71](gradient-json/71) | [#72](gradient-json/72) | [#73](gradient-json/73) | [#74](gradient-json/74) | [#75](gradient-json/75) |
| --- | --- | --- | --- | --- |
| ![Gradient 71](gradient-image/071.png) | ![Gradient 72](gradient-image/072.png) | ![Gradient 73](gradient-image/073.png) | ![Gradient 74](gradient-image/074.png) | ![Gradient 75](gradient-image/075.png) |

| [#76](gradient-json/76) | [#77](gradient-json/77) | [#78](gradient-json/78) | [#79](gradient-json/79) | [#80](gradient-json/80) |
| --- | --- | --- | --- | --- |
| ![Gradient 76](gradient-image/076.png) | ![Gradient 77](gradient-image/077.png) | ![Gradient 78](gradient-image/078.png) | ![Gradient 79](gradient-image/079.png) | ![Gradient 80](gradient-image/080.png) |

| [#81](gradient-json/81) | [#82](gradient-json/82) | [#83](gradient-json/83) | [#84](gradient-json/84) | [#85](gradient-json/85) |
| --- | --- | --- | --- | --- |
| ![Gradient 81](gradient-image/081.png) | ![Gradient 82](gradient-image/082.png) | ![Gradient 83](gradient-image/083.png) | ![Gradient 84](gradient-image/084.png) | ![Gradient 85](gradient-image/085.png) |

| [#86](gradient-json/86) | [#87](gradient-json/87) | [#88](gradient-json/88) | [#89](gradient-json/89) | [#90](gradient-json/90) |
| --- | --- | --- | --- | --- |
| ![Gradient 86](gradient-image/086.png) | ![Gradient 87](gradient-image/087.png) | ![Gradient 88](gradient-image/088.png) | ![Gradient 89](gradient-image/089.png) | ![Gradient 90](gradient-image/090.png) |

| [#91](gradient-json/91) | [#92](gradient-json/92) | [#93](gradient-json/93) | [#94](gradient-json/94) | [#95](gradient-json/95) |
| --- | --- | --- | --- | --- |
| ![Gradient 91](gradient-image/091.png) | ![Gradient 92](gradient-image/092.png) | ![Gradient 93](gradient-image/093.png) | ![Gradient 94](gradient-image/094.png) | ![Gradient 95](gradient-image/095.png) |

| [#96](gradient-json/96) | [#97](gradient-json/97) | [#98](gradient-json/98) | [#99](gradient-json/99) | [#100](gradient-json/100) |
| --- | --- | --- | --- | --- |
| ![Gradient 96](gradient-image/096.png) | ![Gradient 97](gradient-image/097.png) | ![Gradient 98](gradient-image/098.png) | ![Gradient 99](gradient-image/099.png) | ![Gradient 100](gradient-image/100.png) |

</details>

## Specification

The rules below describe the deployed `Gradient6529` contract. A **holder** owns a token. The **administrator** owns the contract. The roles are independent. A holder can authorize another address for one ID or appoint an operator for all of that holder’s IDs.

### Initial state

The [constructor](contracts/6529Gradient.sol) set the deployer as administrator. It then minted each integer ID from 0 through 100 to the same recipient, in ascending order.

| Parameter | Value immediately after deployment |
| --- | --- |
| Administrator | [`0x5797893B168db34E4f421614d1A539715A4DdD70`](https://etherscan.io/address/0x5797893B168db34E4f421614d1A539715A4DdD70) |
| Holder of every ID | [`0xfD22004806A6846EA67ad883356be810F0428793`](https://etherscan.io/address/0xfD22004806A6846EA67ad883356be810F0428793) |
| Recipient balance | 101 |
| Other balances | 0 |
| Individual approvals | Zero address for every ID |
| Operator approvals | False for every pair |
| Base URI | Empty string |
| Token data | Empty string for every ID |

The receipt contains one `OwnershipTransferred` event followed by 101 `Transfer` events from the zero address. The initial recipient acquired all 101 tokens before it acquired administrative control.

### State transitions

For a live ID `i`, let `h = ownerOf(i)`. The following predicate determines who can transfer or burn it. The caller is the address presented to the contract as `msg.sender`.

```text
authorized(caller, i) =
    caller == h
    or caller == getApproved(i)
    or isApprovedForAll(h, caller)
```

| Operation | Preconditions | Effect on success |
| --- | --- | --- |
| `approve(a, i)` | Holder or operator calls. `a` differs from the holder. | Replace the individual approval. Zero clears it. Emit `Approval`. |
| `setApprovalForAll(a, enabled)` | Caller differs from `a`. | Set the caller’s operator flag for `a`. Emit `ApprovalForAll`. |
| `transferFrom(from, to, i)` | Authorized caller, `from == h`, nonzero `to`. | Clear approval, update balances and holder, emit `Approval` then `Transfer`. |
| `safeTransferFrom` (both overloads) | Same transfer checks. A destination with code must accept the callback. | Transfer first, then call the receiver if it has code. A rejection reverts the entire operation. |
| `burn(i)` | Authorized caller. | Clear approval, decrease the holder’s balance and remove the ID. Emit `Approval` then `Transfer` to zero. |

A transfer to the same address still clears the individual approval. Revoking an operator leaves any individual approvals in place. The short `safeTransferFrom` overload supplies empty bytes. A contract receiver observes the new ownership and can transfer the token again during the callback. It must return `0x150b7a02` from `onERC721Received` for the transfer to succeed.

### Administration

Only the address returned by `owner()` can make these calls.

| Operation | Effect |
| --- | --- |
| `setBaseURI(prefix)` | Replace the common prefix for every live token. An empty prefix clears all live token URIs. |
| `setTokenData(i, value)` | Replace the string for one live ID. The contract accepts arbitrary string contents. |
| `transferOwnership(a)` | Transfer administration immediately to a nonzero address. |
| `renounceOwnership()` | Set the administrator to zero. No public method restores the role. |

Both ownership changes emit `OwnershipTransferred`. Neither metadata setter emits an event. Contract ownership alone gives no authority to move a collector’s token. The [contract reference](docs/contract.md) lists all 20 function selectors.

### Invariants

Let `L` be the set of live IDs and `B` the set of burned IDs after any successful transaction.

```text
L ∪ B = {0, 1, …, 100}
L ∩ B = ∅
|L| + |B| = 101
sum(balanceOf(a) for every nonzero address a) = |L|
```

Each live ID has exactly one nonzero holder. Only a burn can reduce supply. A burned ID can never return to circulation. Reads of `ownerOf`, `getApproved`, `tokenURI` and `tokenData` revert for an absent ID. The renderer can still reproduce its artwork.

The contract exposes no `totalSupply()` or enumeration method. To reconstruct supply, replay mint and burn events in block, transaction and log order. Check each surviving ID against `ownerOf` at the same block and reconcile the counts with `balanceOf` for each holder.

## Metadata and rendering

### Original contract

For a live ID, the collection returns two independent strings. `tokenData(i)` reads that ID’s stored value directly. `tokenURI(i)` follows this rule.

```text
if prefix == "":
    return ""
return prefix + decimal(i)
```

The decimal ID has no leading zeros. The contract inserts no slash or extension. At block 26,728,840 the contract used this prefix.

```text
https://6529.mypinata.cloud/ipfs/QmVEAjABzeCG7nSQCc5T6E25ENt8UdgC6JGDTSRzkkTygu/
```

For example, the URI for #9 ends in `/9`. Its [metadata](gradient-json/9) points to `009.png` and `009.svg` in separate IPFS directories. The [metadata for #50](gradient-json/50) has no `svg` field. Its `image` points to `050.gif` and its moving trait reads `Moving: Yes`.

### Renderer

The renderer accepts every original ID, including an ID that a holder later burns. It has no administrator, storage variables or upgrade mechanism. Neither the collection nor the renderer calls the other. The [architecture notes](docs/architecture.md) compare what each path preserves if the gateway stops responding.

| Renderer call | Result |
| --- | --- |
| `originalJSON(i)` | The exact original JSON string, including the historical gateway URLs. |
| `tokenJSON(i)` | A display document with the original name and traits. It adds `metadata_contract` and changes `image` to `onchain:image/svg+xml` or `onchain:image/gif`. |
| `metadata(i, "image")` | The original SVG bytes for a still or the original GIF bytes for #50. No Base64 decoding is necessary. |
| `gifPart(j)` | Address of the data contract for part `j`. |
| `gifChunk(j)` | Verified payload of part `j`, excluding the leading byte. |

The first three calls revert with `InvalidToken(i)` for IDs above 100. For a valid ID, any metadata key other than the exact string `image` returns empty bytes. Part indices run from 0 through 111.

The [drawing code](renderer/src/GradientSVG.sol) reproduces the source bytes, including the short colour codes and the duplicate background rectangles in #0 through #3 and #51. A visually identical SVG can have a different hash.

### Reconstructing #50

The original animation contains **2,741,436 bytes**. Between blocks 26,723,642 and 26,724,269, 112 deployments stored the uncompressed file in contract code. Each runtime begins with a single `STOP` byte. The rest is file data.

| Part indices | Parts | Payload per part | Total bytes |
| --- | ---: | ---: | ---: |
| 0–110 | 111 | 24,575 | 2,727,825 |
| 111 | 1 | 13,611 | 13,611 |
| **All** | **112** | | **2,741,436** |

For each entry in the [ordered part ledger](renderer/deployments/parts.csv), read the runtime at one common Ethereum block. Verify its SHA-256 against `runtimeSha256` before removing the first byte. Require that byte to be `0x00`. Append the remaining bytes in ascending index order. Preserve any subsequent zero bytes.

The renderer checks each runtime with Keccak-256. A mismatched part causes `PartUnavailable(j)`. A full read also verifies the assembled file. The recovered GIF has the SHA-256 digest below.

```text
4dd234cbbf86852b983e05b9fc21caf0d12be2699d558d1cdfb89bbb81f5d2f2
```

## Rationale

### Why keep a separate renderer?

The 2021 contract can store an arbitrary string for a token. Its URI function never reads that string. Writing data for #50 would therefore leave the address that wallets follow unchanged.

A separate reader makes the historical files available without changing the original tokens. It also lets a client ask two distinct questions. What did the artist publish? What does the collection’s administrator direct clients to today? The answers can differ.

### Why 112 contracts?

[EIP-170](https://eips.ethereum.org/EIPS/eip-170) set the runtime code limit at 24,576 bytes per contract. Reserving one byte for `STOP` leaves 24,575 bytes per full part. Dividing the GIF length by that capacity and rounding up gives 112.

The uncompressed layout lets anyone recover the GIF with ordinary `eth_getCode` reads. No decompressor or execution of the renderer is necessary. The storage transactions used 599,985,591 gas and cost 0.058743049043785810 ETH. The renderer deployment was separate.

## Genesis and distribution

### Mint and publication

The mint and the publication of the images happened on different days. All dates and times below are UTC.

| Date in 2021 | Ethereum record |
| --- | --- |
| October 5, 19:14:56 | The [deployment](https://etherscan.io/tx/0x51dd94e11a593be96e7be2e41e9c2da4ad9b5a1e4f17ba8541a56644a1f8c264) created all 101 tokens. Both metadata strings were empty. |
| October 5, 19:40:11 | The deployer [transferred administration](https://etherscan.io/tx/0xfdeef28af17f048eea9c1b3d409f798855865a28c9423d86e7bc6529cacc6416) to the initial recipient. |
| October 6 | The administrator [set the first gateway prefix](https://etherscan.io/tx/0xe3a3a44ecbbddb7435a847141269dc1349cee3284b26cdfec3a8753b890d1b6e) and [handed administration](https://etherscan.io/tx/0x566eeec4a145ed0411cae1ecd42f2e02314abf5b6ec3c096e8d26e75ac44827b) to the account that wrote the SVGs. |
| October 7, 09:09–13:10 | The administrator made 103 SVG writes for 100 distinct IDs. The repeated writes for #17, #18 and #80 contained identical bytes. No write targeted #50. |
| October 7, 14:35–17:20 | [Administration returned](https://etherscan.io/tx/0xfaddd7087b419bcf91bec0db1878cd0eab3ea7e94113d8e6276c711a8d5b8ea0) to the initial recipient, who [set the second gateway prefix](https://etherscan.io/tx/0x628c9c290546b2ae004ed092f7c4bb4b1343fbbad0dc1c44849db73674d1965b). |

The [publication index](deployments/publication.csv) covers 108 successful direct calls through block 13,373,107. A reconstruction from events alone would miss all 103 SVG writes and both prefix changes.

### First transfers

[Gradient #1](https://etherscan.io/tx/0x4279af3a758c4280b18ff844fc78838a27fa9f50845389368419760d75961e71) sold first, for 9.69 WETH on October 8, 2021. [#98](https://etherscan.io/tx/0x371a7c5b4e758a60d3fcdd1553bde2c5dd0773b548c948aef4e38d6e89885a6e) had the highest first sale at 29 WETH.

The 6529 Museum received [#0, #50 and #100 together](https://etherscan.io/tx/0x1fe569321ba8130d3bb7b2fd1132464b43e00f07cc74512fcb3a32ed1a98352a) on October 30, 2021. On May 26, 2022, it received the other eight multiples of ten. All eleven remained with [6529museum.eth](https://etherscan.io/address/0xc6400a5584db71e41b0e5dfbdc769b54b91256cd) through the end of the transfer ledger.

The last work to leave the initial wallet was [#26](https://etherscan.io/tx/0xa9735d3a9c6b799d89e20cad4f2ab843e0d002570664c3bb43d88da3bcbcf105), on August 8, 2024.

| First transfer | Works | Gross settlement |
| --- | ---: | ---: |
| English-style auction | 60 | 286.3059107675 WETH |
| Dutch auction | 13 | 29.856208802166103313 ETH |
| Fixed price | 8 | 20.2232 ETH |
| 6529 Museum | 11 | No payment in the transaction |
| Other transfer | 9 | No payment in the transaction |

The [first transfer ledger](deployments/first-transfers.csv) records 81 sales to 67 addresses. For the remaining 20 works, the transaction shows no payment. That evidence cannot rule out a separate arrangement.

### Auction settlements

For each sale the ledger uses the price in the OpenSea Wyvern `OrdersMatched` event. The gross price includes the 12.5% exchange deduction and excludes gas. The 60 WETH matches share order terms and a submitter. Those features and [contemporary announcements](https://threadreaderapp.com/thread/1462526408425627650.html) support the English-style classification. The final matches do not reveal losing bids.

All 13 Dutch auctions settled in November 2021. Their prices declined toward 0.6529 ETH. When a buyer sent more ETH than the price at execution, Wyvern returned the difference.

[Gradient #35](https://etherscan.io/tx/0x58eb6a17b75e4ce39b5d329621a877d819430fe47c0bf05eca6a1f2c23aad2c5) illustrates the difference.

```text
  2.492110433283035137 ETH   sent
− 1.267940525975425738 ETH   refunded
= 1.224169907307609399 ETH   sale price
```

Across the 13 transactions, using the amount sent would overstate prices by 1.414617656358122939 ETH.

### Supply and ownership

At [block 26,713,879](deployments/collection.json) on December 26, 2026, all 101 remained outstanding across 68 holder addresses. The [transfer ledger](deployments/all-transfers.csv) ends at [block 26,722,319](https://etherscan.io/block/26722319) the following day. It records 101 mints, 101 first transfers and 335 later transfers. Replaying all 537 events produced the same holder for each ID as the contract at that block.

A separate census at block 26,728,840 on December 28, 2026 at 12:32:23 UTC found 101 live IDs, no burns and 68 holder addresses. The administrator was still the initial recipient. The block hash was `0x74c7daf18dc6c01cd1436576ff1e0635fc9ad269d586a86f33c3aaa56bd10d18`. This later observation does not extend the ledger. An address count cannot establish the number of individual collectors.

## Gradient in the 6529 protocol

[Total Days Held](https://6529.io/network/tdh) measures how long a collector has held eligible works. The network calculates TDH at a snapshot. The ERC-721 contract has no TDH balance or reward function.

On December 28, 2026, each Gradient generated **39.02 base TDH per full day**, the highest rate in the 6529 network. Gradients were the only NFTs above [NakamotoFreedom](https://6529.io/the-memes/4), Meme Card #4.

| Holding | Base TDH per completed 24 hours |
| --- | ---: |
| Any Gradient | 39.02 |
| NakamotoFreedom | 13.09 |
| A Pebble | 3.94 |

A Gradient held for 30 full days contributes `30 × 39.02 = 1,170.60` before rounding and multipliers. Each of the first five Gradients also adds 0.02 to the collector’s multiplier across eligible holdings. Five take a multiplier of 1.00 to 1.10. A sixth contributes its own holding days without increasing that bonus.

At the next applicable snapshot after a sale, the seller loses that token’s contribution. The multiplier can also fall. The [dated comparison](docs/protocol.md) covered 101 Gradients, 592 Meme Cards and 1,000 Pebbles. The [network rules](https://api.6529.io/api/tdh/rules) can change independently of the NFT contract.

## Backwards compatibility

The collection supports ERC-165 (`0x01ffc9a7`), ERC-721 (`0x80ac58cd`) and ERC-721 Metadata (`0x5b5e139f`). It reports no support for ERC-721 Enumerable or ERC-2981. Deploying the renderer changed none of those interfaces.

A wallet that [follows the original URI](docs/reading.md) reads a gateway document and displays a PNG or GIF. A client that reads the renderer directly gets an SVG or GIF. The renderer reproduces the historical PNG **links**. Recovering the actual PNG files still requires IPFS or another copy of the [PNG directory](gradient-image).

### Resolving a renderer URI

The renderer exposes the display document for #50 at the URI below. At the December 28 census, the original collection still returned its gateway URI.

```text
web3://0xb1730d9bec5dc18c52a0c425a7bc7e499c1deb4f/tokenJSON/50
```

1. Resolve the [ERC-4804](https://eips.ethereum.org/EIPS/eip-4804) URI on Ethereum mainnet. In automatic mode the decimal argument selects `tokenJSON(uint256)` with ID 50.
2. Decode the returned string as JSON. Its `image` value is `onchain:image/gif`. Its `metadata_contract` identifies the renderer.
3. Call `metadata(50, "image")` on that renderer. Decode the returned byte array as a GIF. The [renderer specification](renderer/REFERENCE.md) pins the revisions of the draft metadata standards used here.

On December 27, 2026, OpenSea displayed #49 and played #50 in two [test collections](renderer/COMPATIBILITY.md). One supplied its own JSON. The other used the renderer for the entire document. The holder burned all four samples. None belonged to the original collection.

On December 28, 6529 deployed [reader support](https://github.com/6529-Collections/6529seize-backend/pull/3079). A local replay generated four image variants for each of the 101 works. The original collection continued to use its gateway URLs, so these tests did not exercise a live change to its base URI.

## Test cases

### Read a token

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

| Call | Expected result |
| --- | --- |
| Collection · `tokenURI(50)` | The gateway prefix followed by `50`. |
| Collection · `tokenData(50)` | A successful read returning the empty string. |
| Renderer · `originalJSON(50)` | The 459 bytes of [the original JSON](gradient-json/50), including the URL ending in `050.gif`. |
| Renderer · `tokenJSON(50)` | A document named `6529 Gradient #50` with `image` set to `onchain:image/gif`. |
| Renderer · `metadata(49, "image")` | 715 SVG bytes. |
| Renderer · `metadata(50, "Image")` | Empty bytes. Keys are case-sensitive. |
| Collection · `tokenData(101)` | Revert. This ID never existed. |
| Renderer · `tokenJSON(101)` | Revert with `InvalidToken(101)`. |

### Recover the artwork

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

The GIF for #50 can exceed an RPC provider’s response limit. Run the next command from the repository root. It retrieves the data contracts in small batches at one finalized block and verifies the assembled GIF before writing it.

```sh
python renderer/recover.py recovered-050.gif
```

The SHA-256 of #49 is `25bf2f19b1479befde3668cf6a8ffad5e7574ded62663c0dff13f2bfe193c931`. The expected GIF digest appears under [Reconstructing #50][gif]. Both commands leave existing files intact.

### State transition examples

Each case starts with a live token held by Alice. Bob has individual approval for that ID. Run these cases on a local deployment.

| Action | Expected result |
| --- | --- |
| Alice transfers the token to herself. | Her balance stays the same. Bob’s approval clears. |
| Bob uses `safeTransferFrom` to send it to a contract that rejects the callback. | The call reverts. Alice retains the token and Bob retains approval. |
| The administrator changes the prefix to `ipfs://example/`. | ID 9 resolves to `ipfs://example/9`. Its stored data and approval stay the same. |
| Bob burns the token. | Alice’s balance and live supply each fall by one. Subsequent ownership and metadata reads for that ID revert. |

## Reference implementations and verification

| Contract | Build | Deployed runtime |
| --- | --- | ---: |
| [Gradient6529](contracts/6529Gradient.sol) | Solidity 0.8.4 · Istanbul · optimizer off | 12,401 bytes |
| [GradientRenderer](renderer/src/GradientRenderer.sol) | Solidity 0.8.30 · Cancun · optimizer on, 200 runs | 11,636 bytes |

[Sourcify](https://sourcify.dev/server/v2/contract/1/0x0C58Ef43fF3032005e472cB5709f8908aCb00205?fields=all) reports exact creation and runtime matches for the collection. The compiler includes source metadata in the bytecode. Changing the source path or even the trailing blank lines can change the result. The [collection build record](deployments/mainnet.json) and [renderer build record](renderer/deployments/mainnet.json) preserve the inputs separately.

### Offline verification

Use Foundry 1.7.1 and Python 3.12. Foundry downloads the pinned compilers on first use. Once both are available, the following checks run locally without an Ethereum provider or signing key.

```sh
forge build
python tools/check.py
python tools/inventory.py
python -m unittest discover -s tools
forge test
(
  cd renderer
  forge build
  python -m unittest discover
  forge test
  python verify.py
)
```

The collection checks compare the compiled creation and runtime bytes with the recorded digests. They check the [ABI](abi/Gradient6529.json) and storage layout, replay the transfers and reconcile the 81 sale prices. The inventory reconstructs four IPFS directory identifiers from 302 files. The renderer replay runs the constructors on a local EVM, installs the recorded part fixtures and compares every recovered work with the archive.

The [collection tests](docs/testing.md) exercise permissions and invariants across sequences of transfers, approvals and burns. The [renderer tests](renderer/TESTING.md) include missing and corrupt parts. Both projects use coverage gates and mutation tests. Extended fuzzing, symbolic checks and independent EVM runs are manual. These results do not constitute an independent audit.

### Independent network checks

The historical checks need the compiled artifacts and an archive endpoint that accepts batches of RPC calls. Set `ETH_RPC_URL` to that endpoint.

```sh
python tools/mainnet.py
python tools/mainnet.py --finalized
(
  cd renderer
  python verify.py --mainnet
  python verify.py --mainnet-parts
)
```

The first command checks the deployment input and 102 events against Blockscout. It then reads the runtime, administrator and all 101 tokens at block 26,713,879. If Blockscout limits access, supply a [saved event export](docs/verification.md) with `--events`. The second command repeats the state checks at one finalized block. It expects the recorded administrator and metadata, and all 101 tokens to exist. A later legitimate change can fail that comparison.

The renderer commands check the pinned deployment and recover the GIF independently at finality. To verify sales against independent evidence, compare each transfer with its receipt and the matching Wyvern event. The [settlement procedure](docs/distribution.md) explains how to supply the exported logs. A local replay alone cannot establish that a historical export was complete.

## Security considerations

- **Approval permits destruction.** An approved address or operator can burn a token. Revoking operator status does not clear every individual approval. Check both before assuming an address has lost access.
- **Contract wallets need a receiver.** For a Safe, check that its configured handler accepts `onERC721Received`. Simulate the intended call. A plain `transferFrom` skips the callback and can strand a token.
- **Metadata remains mutable.** The administrator can replace either string without an event. A complete change history requires transaction inputs and internal calls. Renunciation would freeze the existing settings, including any dependence on the current gateway.
- **A file hash identifies bytes.** It cannot guarantee that an IPFS node retains them. Treat arbitrary SVG markup as untrusted. Verify the decoded bytes against the [artwork hashes](deployments/art.json) before serving them.
- **A provider can reject a large read.** The full GIF call returns 5,483,010 hex characters including `0x`. A local transaction used 16,067,919 gas. An RPC read costs no ETH. If the response exceeds a provider limit, use the individual parts.
- **A successful render proves no ownership.** Always check the original contract for the holder and existence of a token.

## Corrections and licensing

For a historical correction, include the token ID, block number and hash, transaction or file, and the observation that differs. Preserve the earlier record when adding a later snapshot. Send sensitive reports privately to a maintainer. The [contribution guide](docs/reporting.md) lists the checks for a pull request.

The [original contract](contracts/6529Gradient.sol) and [renderer](renderer/src/GradientRenderer.sol) carry MIT license identifiers. This repository grants no additional rights to the artwork.

[motivation]: #motivation
[collection]: #the-collection
[catalogue]: #all-101-works
[spec]: #specification
[initial]: #initial-state
[transitions]: #state-transitions
[invariants]: #invariants
[metadata]: #metadata-and-rendering
[gif]: #reconstructing-50

[rationale]: #rationale
[history]: #genesis-and-distribution
[sales]: #auction-settlements
[census]: #supply-and-ownership
[protocol]: #gradient-in-the-6529-protocol
[compatibility]: #backwards-compatibility
[cases]: #test-cases

[read]: #read-a-token
[recovery]: #recover-the-artwork
[verification]: #reference-implementations-and-verification
[security]: #security-considerations
[licensing]: #corrections-and-licensing
