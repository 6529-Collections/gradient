# 6529 Gradient

6529 Gradient is a collection of 101 one-of-one works on Ethereum. The contract
minted every token, **0 through 100**, in a single transaction on October 5, 2021.
This repository brings the original art and metadata together with the verified
ERC-721 source and the tests that reproduce its behavior.

| [#0](gradient-json/0) | [#25](gradient-json/25) | [#49](gradient-json/49) | [#51](gradient-json/51) | [#75](gradient-json/75) | [#100](gradient-json/100) |
| --- | --- | --- | --- | --- | --- |
| ![Gradient 0](gradient-image/000.png) | ![Gradient 25](gradient-image/025.png) | ![Gradient 49](gradient-image/049.png) | ![Gradient 51](gradient-image/051.png) | ![Gradient 75](gradient-image/075.png) | ![Gradient 100](gradient-image/100.png) |

**Where is [#50](gradient-json/50)?** It moves. Its metadata points to
[the animated GIF](gradient-gif/050.gif). At Ethereum block **26,710,824**,
`tokenData(50)` returned an empty string. The other 100 calls returned the
[SVG files](gradient-svg) byte for byte. A reader that only displays on-chain
SVGs will miss the middle work.

## Find the contract

| | |
| --- | --- |
| Ethereum mainnet | [`0x0C58Ef43fF3032005e472cB5709f8908aCb00205`](https://etherscan.io/address/0x0C58Ef43fF3032005e472cB5709f8908aCb00205#code) |
| Deployment | [Block 13,360,863, transaction 138](https://etherscan.io/tx/0x51dd94e11a593be96e7be2e41e9c2da4ad9b5a1e4f17ba8541a56644a1f8c264) |
| Contract | [Gradient6529](contracts/6529Gradient.sol) · [ABI](abi/Gradient6529.json) · [Storage layout](abi/storage.json) |
| Collection | [OpenSea](https://opensea.io/collection/6529-gradient) · [Metadata](gradient-json) · [PNG files](gradient-image) |
| Historical Rinkeby address | `0xa423b2c73584312d3f166f827d2d09f0eb63efa5` (outside the mainnet verification) |

## Start here

- **Collectors** can [trace a token](docs/reading.md) from its ID to the local
  files, the metadata URI and the bytes stored on Ethereum.
- **Integrators** can [look up every contract call](docs/contract.md), including
  who can change the metadata and what happens after a burn.
- **Contributors** can [reproduce the build and run the checks](docs/testing.md).
  The [verification record](docs/verification.md) identifies the deployed code,
  source, compiler settings and historical reads.

With Foundry 1.7.1 and Python 3.12, run these commands from the checkout root.
Foundry downloads Solidity 0.8.4 on first use. No wallet or RPC provider is
needed for these checks.

```sh
forge build
python tools/check.py
forge test
```

The source preserves its original MIT identifier. This repository makes no
new license grant for the artwork. The test suite checks the existing deployment
and its local reproduction. It does not constitute an audit.
