# 6529 Gradient renderer

[GradientRenderer](https://etherscan.io/address/0xb1730D9BEC5DC18C52A0c425A7bC7e499c1Deb4F#code)
reproduces the 101 original works on Ethereum mainnet. It draws the 100
still images as SVGs and reads the animated GIF for #50 from 112 Ethereum
contracts. Anyone can recover the files without a gateway, a website or a
signature. The [reader](src/GradientRenderer.sol) has no administrator,
storage variables or upgrade mechanism.

**What collectors see.** At [block 26,724,616](https://etherscan.io/block/26724616)
on December 27, 2026, the [original ERC-721](../contracts/6529Gradient.sol)
still returned the historical IPFS gateway URLs for all 101 IDs.
Its administrator controls the collection-wide base URI. Deploying the
renderer left that pointer, ownership and the original artwork unchanged.

| Ethereum mainnet contract | Purpose |
| --- | --- |
| [`0x0C58Ef43fF3032005e472cB5709f8908aCb00205`](https://etherscan.io/address/0x0C58Ef43fF3032005e472cB5709f8908aCb00205) | Original collection, ownership and live token URIs |
| [`0xb1730D9BEC5DC18C52A0c425A7bC7e499c1Deb4F`](https://etherscan.io/address/0xb1730D9BEC5DC18C52A0c425A7bC7e499c1Deb4F) | [Reader ABI](deployments/GradientRenderer.abi.json), IDs 0–100 |
| [`0x280284B22547A05AEdFCd52f11fFA893364b480A`](https://etherscan.io/address/0x280284B22547A05AEdFCd52f11fFA893364b480A) | [Test collection ABI](deployments/RenderCompatibilityTest.abi.json), two nontransferable samples |

## Read a work

Set `ETH_RPC_URL` to an Ethereum mainnet endpoint. With Foundry installed,
these read-only calls return the display document, archived document and
image bytes for #49. The image result is hex.

```sh
reader=0xb1730D9BEC5DC18C52A0c425A7bC7e499c1Deb4F
cast call "$reader" 'tokenJSON(uint256)(string)' 49
cast call "$reader" 'originalJSON(uint256)(string)' 49
cast call "$reader" 'metadata(uint256,string)(bytes)' 49 image
```

The display document preserves the original traits. For a still work it
selects the original SVG in place of the historical PNG. The archived JSON
keeps the original gateway references, including the PNG URL. The renderer
does not store PNG files.

## Recover the animation

Choose a new output path. Run this command in the renderer directory with
Python 3.12 and a batch-capable Ethereum RPC endpoint.

```sh
python recover.py recovered-050.gif
```

[Recovery](recover.py) checks the [manifest](gradient50.json) against the
pinned record. It needs neither a compiler nor a local copy of the artwork.
It reads the 112 code bodies at one finalized block, checks the block hash,
removes the STOP bytes and verifies the complete file before writing.
It never overwrites an existing file. The original GIF has 2,741,436 bytes.
Its SHA-256 is `4dd234cbbf86852b983e05b9fc21caf0d12be2699d558d1cdfb89bbb81f5d2f2`.

## What the display test showed

On December 27, 2026, OpenSea displayed the [static sample](https://opensea.io/item/ethereum/0x280284b22547a05aedfcd52f11ffa893364b480a/49)
and played the [animated sample](https://opensea.io/item/ethereum/0x280284b22547a05aedfcd52f11ffa893364b480a/50).
The samples use their own neutral documents and point to the renderer for
the images. OpenSea read the JSON from the test collection itself. The test
did not exercise a token URI that points to another contract for the full
Gradient document. This observation covers those two pages at that time. A client
can cache or resize the image. Other clients and future refreshes can differ.

## Verify the record

- [Contract reference](REFERENCE.md) covers the two URI paths, byte layout,
  permissions, failure cases, integration limits and deployment evidence.
- [Tests and results](TESTING.md) maps the rules to tests, separates offline
  replay from Ethereum reads and explains how to run the manual campaigns.
- [Storage history](deployments/parts.csv) identifies the transactions behind #50.
  [Verification of the original contract](../docs/verification.md) covers its separate history.
- [Reporting and contributions](../docs/reporting.md) covers corrections and confidential reports.
  The tests do not constitute an independent audit.
