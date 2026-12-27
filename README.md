# 6529 Gradient

**6529 Gradient was the original 6529 NFT.** 6529er, the artist who designed
the 6529 logo, made 101 variations of it, from white to black. The idea was
to give the earliest believers a [flag to fly](https://fatesensation.com/wp-content/uploads/2025/11/20251105-The-Memes-SZN13-Artist-Brief.pdf#page=14).

On October 5, 2021, three minutes after the [mint](docs/collection.md),
punk6529 began a 100-post thread called
[*On A Pathway To An Open Metaverse*](https://x.com/punk6529/status/1445468399656595456).
Gradient first appeared by name in post 84. There was no roadmap, no
governance token and no promise of future benefits. [Post 87](https://threadreaderapp.com/thread/1445468399656595456.html)
gave the entire case for buying one.

> Should you buy it? Only if you like @6529er's art at a price you can afford.

All 101 [metadata files](gradient-json) leave the description blank.

| [#0](gradient-json/0) | [#25](gradient-json/25) | [#49](gradient-json/49) | [#51](gradient-json/51) | [#75](gradient-json/75) | [#100](gradient-json/100) |
| --- | --- | --- | --- | --- | --- |
| ![Gradient 0](gradient-image/000.png) | ![Gradient 25](gradient-image/025.png) | ![Gradient 49](gradient-image/049.png) | ![Gradient 51](gradient-image/051.png) | ![Gradient 75](gradient-image/075.png) | ![Gradient 100](gradient-image/100.png) |

The middle work, [#50](gradient-json/50), moves. Its metadata points to
[an animated GIF](gradient-gif/050.gif). Its on-chain data was empty at
[block 26,713,879](https://etherscan.io/block/26713879). The other 100 works
each matched a local SVG byte for byte.

## Gradient in the 6529 protocol

[Total Days Held (TDH)](https://6529.io/network/tdh) came later. The 6529
protocol now gives each [Gradient](https://6529.io/6529-gradient) the highest
base TDH rate of any NFT in the network.

On December 27, 2026, that rate was **39.02 base TDH per full day**.
Gradients were the only NFTs above [NakamotoFreedom](https://6529.io/the-memes/4)
(Meme Card #4), which had a rate of **13.09**.

Each of the first five Gradients a collector holds also adds 0.02 to the
[TDH multiplier](https://api.6529.io/api/tdh/rules) across all eligible
holdings. The protocol calculates TDH separately from the NFT contract.

## Ethereum contract

[`0x0C58Ef43fF3032005e472cB5709f8908aCb00205`](https://etherscan.io/address/0x0C58Ef43fF3032005e472cB5709f8908aCb00205#code)
is the 6529 Gradient ERC-721 contract on Ethereum mainnet.

**Issuance is complete.** On October 5, 2021, the contract minted 101 one-of-one
works, IDs 0 through 100, in [one transaction](https://etherscan.io/tx/0x51dd94e11a593be96e7be2e41e9c2da4ad9b5a1e4f17ba8541a56644a1f8c264).
At [block 26,713,879](https://etherscan.io/block/26713879) on December 26, 2026,
all 101 remained outstanding across 68 holder addresses. None had burned.
The contract still supports transfers and burns. Its administrator can change
the metadata and on-chain data.

## On-chain renderer

The separate [Gradient renderer](renderer/README.md) at
[`0xb1730D9BEC5DC18C52A0c425A7bC7e499c1Deb4F`](https://etherscan.io/address/0xb1730D9BEC5DC18C52A0c425A7bC7e499c1Deb4F)
reproduces 100 SVGs and the original animated GIF for #50 on Ethereum.
At block 26,724,616 on December 27, 2026, all original token URIs still
pointed to the IPFS gateway. The [contract reference](renderer/REFERENCE.md)
explains both URI paths. Compare the [deployment record](renderer/deployments/mainnet.json)
with the [validation results](renderer/TESTING.md).

## Read the record

- [Collection history](docs/collection.md) covers issuance, the artwork index,
  the 2021 publication transactions and the [supply snapshot](deployments/collection.json).
- [Distribution and transfers](docs/distribution.md) traces all 101 works from
  mint through December 27, 2026, including 81 first sales and 13 Dutch auction refunds.
- [Token inventory](deployments/gradient-inventory.csv) lists local files and
  IPFS addresses for each work. Run `python tools/inventory.py` to verify them offline.
- [Source](contracts/6529Gradient.sol) and [verification](docs/verification.md)
  explain how to reproduce both exact bytecode matches and repeat the historical reads.
- [Contract reference](docs/contract.md) covers permissions, events and all
  20 calls. [Reading a Gradient](docs/reading.md) shows how to use the
  [ABI](abi/Gradient6529.json) and find each file.
- [Validation results](docs/testing.md) cover the deployed version, coverage
  requirements, manual campaigns and limits.
  [Contributing and reporting](docs/reporting.md) explains how to request a correction.

With Foundry 1.7.1 and Python 3.12, run the following from the checkout root.
Foundry downloads Solidity 0.8.4 on first use. Local checks need no wallet
or RPC provider.

```sh
forge build
python tools/check.py
forge test
```

The contract retains its original MIT identifier. This repository makes no
new license grant for the artwork. The tests do not constitute an audit.
