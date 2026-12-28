# Reading the renderer through a client

On December 27, 2026, two Ethereum test collections each issued a still sample (#49) and an animated sample (#50). The tests used separate ERC-721 addresses. Neither changed the [original collection](../docs/contract.md).

## What OpenSea displayed

| Test | Source of the JSON | Source of the image |
| --- | --- | --- |
| [Render Compatibility Test](https://etherscan.io/address/0x280284B22547A05AEdFCd52f11fFA893364b480A) | The test contract supplied a neutral document. | The renderer supplied the file. |
| [Metadata Path Test - No Value](https://etherscan.io/address/0xeD05a625EB18b99e7e87d333161760EA22280f9c) | The token URI pointed directly to the renderer’s `tokenJSON` method. | The renderer supplied the file. |

OpenSea displayed the still and played the animation in both tests. In the second test, the pages also showed the original Gradient names and three traits for each work. The second contract returned this exact URI for #50.

```text
web3://0xb1730d9bec5dc18c52a0c425a7bc7e499c1deb4f/tokenJSON/50
```

These were browser observations before the burns. Transaction receipts establish issuance and burns. They cannot establish what a particular website displayed. The [release replay](TESTING.md) covers the renderer and the first sample contract. It excludes the second sample contract.

## Sample transactions

| Collection | Mint both | Burn #49 | Burn #50 |
| --- | --- | --- | --- |
| Render Compatibility Test | [26,724,609](https://etherscan.io/tx/0x6fdb3cd76fe821313c974826c35b0ee350388e50d752c95be59648abfa286c86) | [26,724,816](https://etherscan.io/tx/0x3f2ec489298657a33b02991f717a3cdbe005239f81405a650c7426b97c1cac95) | [26,724,818](https://etherscan.io/tx/0x393e2e34c2c8682e7964ebc4843bcc64099c95da15ff1c600cdb3314394b8b30) |
| Metadata Path Test - No Value | [26,724,803](https://etherscan.io/tx/0xb9bf07eb54e7678eefa227fbae73b552130ae116fcc10c7c013e6ff131ca89c2) | [26,724,812](https://etherscan.io/tx/0x88875aee7f0898afecf37e62fd62aa24dce985682161428e64c07fb811c7c5f7) | [26,724,814](https://etherscan.io/tx/0x01707c68286aa8d401170160c66b1390122c4874c3300638295d0fba3a801801) |

Both test collections had zero outstanding supply at [block 26,724,836](https://etherscan.io/block/26724836), hash `0xa9e8fdbd0c546e32869dd6a402bf40a22258d9e6c9e51c83209f6244a18b950a`. To reproduce the second URI read, call `tokenURI(50)` on the second test collection at block 26,724,810. A read after the burn reverts.

## What 6529 tested

A local replay substituted the reader URI for each of the 101 IDs. The 6529 workers read the documents, verified the image hashes and produced four files per ID. A second audit requested no repairs. A browser decoded all 101 thumbnails and showed the animation on both the gallery and detail pages. The replay used local storage.

On December 28, 2026, 6529 deployed [support for the fixed reader](https://github.com/6529-Collections/6529seize-backend/pull/3079). The release updated the [image worker](https://github.com/6529-Collections/6529seize-backend/actions/runs/52192252571) and then the [NFT indexer](https://github.com/6529-Collections/6529seize-backend/actions/runs/52192533715). The [implementation](https://github.com/6529-Collections/6529seize-backend/blob/80c320a853c4dfe397433b0e0370ab1744cde3a3/src/media/gradient-renderer.ts) checks the original collection address, exact reader path and matching decimal token ID. It compares each image with a pinned SHA-256 before upload.

The original collection still returned gateway URLs at the [December 28 census](../docs/collection.md). The release therefore did not exercise a production reindex of the original tokens through the renderer. Other clients can lack a `web3://` resolver or impose response limits on the [full GIF read](REFERENCE.md).
