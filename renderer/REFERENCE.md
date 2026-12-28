# Contracts and deployment evidence

## Two paths to the same image

An integrator can call the [renderer](src/GradientRenderer.sol) directly for any ID from 0 to 100. For example, `web3://0xb1730d9bec5dc18c52a0c425a7bc7e499c1deb4f/tokenJSON/50` names its display document. The [original NFT](../docs/contract.md) has its own `tokenURI(uint256)`. Read that contract to learn which URI applies today.

At block 26,724,616 the first [test collection](src/RenderCompatibilityTest.sol) returned `web3://0x280284b22547a05aedfcd52f11ffa893364b480a/tokenJSON/50` for its animated sample. The document names the reader in the top-level `metadata_contract` field. Both paths then use the same call on the reader. The [second experiment](COMPATIBILITY.md) also tested a URI that fetched the entire document from the reader. The holder has since burned both pairs of samples.

The links below pin the December 26, 2026 revision of the Ethereum ERCs. At that revision ERC-4804 and ERC-5192 were final. ERC-8048 and ERC-8493 were drafts.

1. Resolve the [ERC-4804](https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/ERCS/erc-4804.md) URI in automatic mode. Treat the decimal ID as a uint256 argument and parse the returned string as JSON.
2. For [ERC-8493](https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/ERCS/erc-8493.md), the top-level `image` field gives the lookup key. Its value specifies the media type, `onchain:image/svg+xml` or `onchain:image/gif`.
3. On Ethereum, call [ERC-8048](https://github.com/ethereum/ERCs/blob/ceb9c40e2f788b61ae8e4bf2f508f4d7d5844fff/ERCS/erc-8048.md) `metadata(uint256,string)` on the named renderer with the same numeric ID and the exact key `image`. Decode one ABI byte array. Its contents are the file itself. No Base64 or HTTP request is necessary.

[OpenSea describes both mechanisms](https://docs.opensea.io/docs/metadata-storage). Check client support and the 6529 ingestion path before considering a collection-wide change. A write to the original collection's `tokenData` does not select a different URI. The reader never consults that mapping.

## Renderer interface

| Method | Result |
| --- | --- |
| `resolveMode()` | The bytes32 value `auto` |
| `supportsInterface(bytes4)` | ERC-165 (`0x01ffc9a7`) and ERC-8048 (`0xdf670be1`) |
| `originalJSON(uint256)` | Exact bytes of the [historical JSON](../gradient-json), returned as a string |
| `tokenJSON(uint256)` | Historical fields with the display image and this reader's address. Keeps the historical SVG link where one exists. |
| `metadata(uint256,string)` | Original file bytes for `image`. An unset key returns empty bytes. |
| `gifPart(uint256)` | Address for a zero-based part index, even if its code is missing |
| `gifChunk(uint256)` | Verified payload for that index without its STOP byte |

IDs above 100 revert with `InvalidToken(id)` even for an unknown key. The reader covers the original issuance. It cannot attest to ownership, existence after a burn or the active metadata pointer. It rejects ETH and unknown selectors and emits no events. The ABI includes the ERC-8048 event declaration for compatibility.

[GradientSVG](src/GradientSVG.sol) draws exact SVG source bytes. For ID `i`, the grey channel is `floor((255 × i + 50) / 100)`. The background changes from white to black across #50. Special cases retain the original short colours, duplicate rectangles, spacing and path text. The [art inventory](../deployments/art.json) gives independent file hashes.

## GIF layout and limits

[GradientGIF](src/GradientGIF.sol) embeds 112 ordered rows. Each holds a 20-byte address and a 32-byte Keccak-256 hash of the complete runtime. For each part, read its code with `eth_getCode` at the same block. Check the leading zero byte and remove it once. Concatenate payloads in order. Parts 0–110 each supply 24,575 bytes. Part 111 supplies 13,611.

The [ledger](deployments/parts.csv) records each code hash as SHA-256 for verification outside the EVM. The CREATE2 factory is [`0x4e59b44847b379578588920cA78FbF26c0B4956C`](https://etherscan.io/address/0x4e59b44847b379578588920cA78FbF26c0B4956C). Its input is the recorded salt followed by `0x61`, a two-byte big-endian runtime length, `0x80600a5f395ff3` and the full runtime. The [independent address test](test/GIFBase.sol) derives the salt from the title, original file digest and decimal index. Storage used 599,985,591 gas in blocks 26,723,642 through 26,724,269 and cost 0.058743049043785810 ETH.

The reader returns `InvalidPart(index)` above 111 and `PartUnavailable(index)` when a code hash differs. A full read also checks the assembled digest and reverts with `ImageMismatch()` on a mismatch. A failed part leaves other chunks and static works readable.

The full ABI response contains 5,483,010 hex characters including `0x`. The [local replay](TESTING.md) measured 16,067,919 gas for a direct call to `metadata(50, "image")` on Anvil. The receipt includes intrinsic gas. An RPC simulation costs no ETH. Providers can limit call gas or response size. Use [chunk recovery](README.md) in that case. A client that requires a single call must accept the full response. Contracts that copy the result into memory pay for the copy and memory expansion too. Use `gifChunk` across separate calls to bound that cost.

## Test collection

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

## Deployment record

Both deployments used Solidity `0.8.30+commit.73712a01`, Cancun, the optimizer at 200 runs and IPFS metadata hashes. The [record](deployments/mainnet.json) pins compiler settings, source hashes, constructor inputs, runtimes, fees and storage. Build from this directory. Changing Solidity comments or source paths can change the compiler metadata and the resulting bytes.

| Deployment on December 27, 2026 | Block | Runtime | Gas |
| --- | ---: | ---: | ---: |
| [Renderer](https://etherscan.io/tx/0x033c2a13afea12fa650eab57bf56286dde1ab2f3511952fe8e89711dc62fed82) | 26,724,607 | 11,636 bytes | 2,569,097 |
| [Test collection](https://etherscan.io/tx/0x6fdb3cd76fe821313c974826c35b0ee350388e50d752c95be59648abfa286c86) | 26,724,609 | 3,256 bytes | 792,572 |

The renderer takes no constructor arguments. The test constructor takes the renderer address. Both that address and the deploying holder appear inside the deployed test runtime. [Replaying creation](TESTING.md) resolves both immutable values before comparing bytes. The two deployments together cost 0.000185300324593835 ETH, separate from GIF storage.
