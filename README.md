# 6529 Gradient

**6529 Gradient was the original 6529 NFT.**

6529er designed the 6529 symbol. For Gradient, he made 101 variations of it. The first is black on white. The last is white on black. The one in the middle moves.

| [#0](gradient-json/0) | [#33](gradient-json/33) | [#49](gradient-json/49) | [#50](gradient-json/50) | [#51](gradient-json/51) | [#67](gradient-json/67) | [#100](gradient-json/100) |
| --- | --- | --- | --- | --- | --- | --- |
| ![Black on white](gradient-image/000.png) | ![Dark grey on white](gradient-image/033.png) | ![Last grey on white](gradient-image/049.png) | ![The animated midpoint](gradient-gif/050.gif) | ![First grey on black](gradient-image/051.png) | ![Light grey on black](gradient-image/067.png) | ![White on black](gradient-image/100.png) |

The idea was to give the earliest believers in 6529 a [flag to fly](https://fatesensation.com/wp-content/uploads/2025/11/20251105-The-Memes-SZN13-Artist-Brief.pdf#page=14).

On October 5, 2021, three minutes after the [mint](https://etherscan.io/tx/0x51dd94e11a593be96e7be2e41e9c2da4ad9b5a1e4f17ba8541a56644a1f8c264), punk6529 began a [100-post thread](https://x.com/punk6529/status/1445468399656595456). Gradient first appeared by name in post 84. There was no roadmap, no governance token and no promise of future benefits. [Post 87](https://threadreaderapp.com/thread/1445468399656595456.html) gave the entire case for buying one.

> Should you buy it? Only if you like @6529er's art at a price you can afford.

The description field in [every Gradient](gradient-json) is blank.

[Gradient #1](https://etherscan.io/tx/0x4279af3a758c4280b18ff844fc78838a27fa9f50845389368419760d75961e71) sold first, for 9.69 WETH on October 8. The 6529 Museum received [#0, #50 and #100 together](https://etherscan.io/tx/0x1fe569321ba8130d3bb7b2fd1132464b43e00f07cc74512fcb3a32ed1a98352a) later that month. By May 2022 it held every multiple of ten.

[Total Days Held (TDH)](docs/protocol.md) came later. On December 28, 2026, each Gradient generated **39.02 base TDH per full day**, the highest rate in the 6529 network. Gradients were the only NFTs above [NakamotoFreedom](https://6529.io/the-memes/4), Meme Card #4, at 13.09.

## Ethereum mainnet

| Property | Value |
| --- | --- |
| Collection | [`0x0C58Ef43fF3032005e472cB5709f8908aCb00205`](https://etherscan.io/address/0x0C58Ef43fF3032005e472cB5709f8908aCb00205#code) |
| Standard | ERC-721 · `6529G` · chain ID 1 |
| Artist | 6529er |
| Issuance | October 5, 2021 · [block 13,360,863](https://etherscan.io/block/13360863) · 101 unique works, IDs 0–100 |
| Supply | Issuance complete. Holders can transfer or burn their tokens. |
| Administration | The [contract owner](docs/contract.md) can change the base URI and each live token’s stored data. |
| Renderer | [`0xb1730D9BEC5DC18C52A0c425A7bC7e499c1Deb4F`](https://etherscan.io/address/0xb1730D9BEC5DC18C52A0c425A7bC7e499c1Deb4F#code) · December 27, 2026 |

At the [December 26 census](deployments/collection.json), block 26,713,879, all 101 remained outstanding across 68 holder addresses. A [second census](docs/collection.md) at block 26,728,840 on December 28 found the same counts.

**Where the art lives.** At the second census, all 101 token URIs still pointed to an IPFS gateway. The original contract held 100 SVGs and an empty string for #50. The separate [renderer](renderer/README.md) can reproduce all 101 original metadata files and all 100 SVGs directly from Ethereum. It assembles the original GIF for #50 from [112 contracts](renderer/deployments/parts.csv). Deploying it left the collection’s URI unchanged.

## Contents

| Subject | Reference |
| --- | --- |
| The works | [Visual catalogue of all 101 Gradients](docs/catalogue.md) · [Token inventory](deployments/gradient-inventory.csv) |
| Genesis | [Mint, publication and supply](docs/collection.md) · [Publication transactions](deployments/publication.csv) |
| Distribution | [Auctions, refunds and museum transfers](docs/distribution.md) · [First transfers](deployments/first-transfers.csv) · [Full transfer ledger](deployments/all-transfers.csv) |
| Specification | [Initial state, transitions and invariants](docs/contract.md) · [Source](contracts/6529Gradient.sol) · [ABI](abi/Gradient6529.json) |
| Architecture and security | [Storage, permissions and failure modes](docs/architecture.md) · [Renderer specification](renderer/REFERENCE.md) |
| The 6529 protocol | [TDH rates, holding periods and multipliers](docs/protocol.md) |
| Integration | [Read a Gradient](docs/reading.md) · [Recover the animation](renderer/README.md) · [Client compatibility](renderer/COMPATIBILITY.md) |
| Independent verification | [Reproduce the deployed bytecode and IPFS directories](docs/verification.md) · [Artwork hashes](deployments/art.json) |
| Testing | [Collection tests and limits](docs/testing.md) · [Renderer tests and limits](renderer/TESTING.md) |
| Maintenance | [Corrections, contributions and security reports](docs/reporting.md) |

## Verify a checkout

Run these commands from the repository root with Foundry 1.7.1 and Python 3.12. Foundry downloads Solidity 0.8.4 on first use. Once installed, these checks require no network connection or wallet.

```sh
forge build
python tools/check.py
forge test
```

The checker compares the compiled contract with the recorded creation and runtime hashes. It also verifies the collection files and replays the transfer ledger. [Historical Ethereum reads](docs/verification.md) require a mainnet archive provider. The renderer uses a [separate build](renderer/TESTING.md).

## Licensing

The [original contract](contracts/6529Gradient.sol) and [renderer](renderer/src/GradientRenderer.sol) carry MIT license identifiers. This repository grants no additional rights to the artwork. The tests do not constitute an independent audit.
