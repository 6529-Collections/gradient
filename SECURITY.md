# Security and reporting

Report sensitive issues privately to a repository maintainer. Keep signing material and provider credentials out of reports. See [Reporting](#reporting) for public corrections.

## Authority

| Role | Authority | How to check |
| --- | --- | --- |
| Contract owner | Set the collection URI prefix, replace any live token's data, transfer or renounce administration | `owner()` |
| Token holder | Transfer or burn that ID, approve one address, appoint operators | `ownerOf(uint256)` |
| Approved address | Transfer or burn one ID until approval clears | `getApproved(uint256)` |
| Operator | Transfer, burn or approve individual tokens held by the appointing account | `isApprovedForAll(address,address)` |

A wallet can hold several roles. Contract ownership alone gives no authority to move someone else's tokens. A token purchase grants no administrative rights.

An operator can give a third party an individual approval. Revoking the operator leaves that approval in place. Read `getApproved` for each ID and `isApprovedForAll` for each known operator at the same block. A transfer, including a transfer to the same holder, clears the individual approval.

## Contract wallets

A Safe can hold a Gradient. For an incoming `safeTransferFrom` call, check that the receiving wallet’s configured handler accepts `onERC721Received`. Simulate the exact transfer with the intended sender and recipient. A plain `transferFrom` skips that check and can leave a token at an address unable to return it.

For an outgoing transfer, the Safe executes the call as holder. A signer’s personal address has no independent authority over the token. Before granting an operator approval, remember that it also permits burns. A Safe that holds the contract owner role can administer the metadata under its own signing policy. Holding a token alone grants no such power.

The receiver callback observes the new holder. The receiver can transfer the token again before the first call returns. Check the final state and receipt when relying on a particular recipient.

## Three ways to read #50

| Starting point | Result at the recorded blocks | Who can change it? |
| --- | --- | --- |
| Collection · `tokenURI(50)` | An HTTPS gateway URL for the [IPFS document](gradient-json/50), which refers to a GIF | The collection administrator can replace the common prefix. |
| Collection · `tokenData(50)` | An empty string | The collection administrator can replace one live token’s string. |
| Renderer · `metadata(50, "image")` | The original GIF (2,741,436 bytes) | The renderer and its 112 data contracts have no update function. |

The [collection census](CATALOGUE.md) and [renderer comparison](VERIFICATION.md#verify-the-renderer) used different blocks. Neither contract calls the other. A client decides which contract to query. Writing a string to `tokenData` has no effect on `tokenURI`.

## What survives a change?

**A different base URI.** The next `tokenURI` read for every live token uses the new prefix. The previous IPFS content identifiers remain valid for the same files. Clients can continue to show cached results. Neither setter announces a metadata change in an event.

**A different administrator.** The new administrator inherits both setters immediately. Administration gives no transfer right over a collector’s token. If the administrator renounces ownership, both setters become inaccessible. Renunciation would leave the existing prefix in place, including any reliance on a gateway.

**A burn.** The original contract rejects subsequent ownership, URI and data queries for that ID. The renderer still returns the artwork. A successful render cannot establish that a token exists or that anyone owns it.

## Preservation and recovery

| Failure | Independent check |
| --- | --- |
| The gateway stops responding | Take the CID and path from the [inventory](deployments/gradient-inventory.csv). Try another IPFS node or verify the local files with `python tools/inventory.py`. A CID identifies bytes but cannot make a node retain them. |
| A site shows a different image | Read the collection at a specified block. Compare the decoded file with the [hash for that format](deployments/art.json). PNG and SVG encodings of the same design have different digests. |
| An RPC provider rejects the full GIF response | [Recover the 112 parts](VERIFICATION.md#recover-the-artwork) with small code reads. A transport error alone says nothing about the contents of a part. |
| A part fails its integrity check | Record the block hash and part index. Repeat the read through another provider. Keep the failed result separate from verified files. |
| A client cannot resolve `web3://` | Call the [reader ABI](renderer/deployments/GradientRenderer.abi.json) directly. Check the document and image independently. |

Ethereum can supply all 101 historical JSON documents, the 100 SVGs and the GIF. The historical PNG encodings still require a file source such as IPFS or this repository. Rasterizing an SVG again can give the same appearance with different file bytes.

## Client safety

Treat a URI or SVG returned by the collection as input from the administrator. Do not insert raw markup into a page or let a document choose an arbitrary RPC endpoint. For a client dedicated to Gradient, check chain ID 1, the collection address and the requested ID before selecting a resolver. For the fixed renderer, also check the [reader address and exact path](VERIFICATION.md#client-observations). Verify the decoded image against its expected hash before publishing it.

Display SVGs in an `<img>` element. Check file digests before serving the result. The [specification](README.md#specification) describes the collection’s permissions and the [test suites](TESTING.md) document coverage limits.

## Reporting

For a sensitive concern, contact a repository maintainer privately before sharing details. Keep provider keys, signing material and raw logs out of reports, issues and commits.

You can report a non-sensitive error in the public record by [opening an issue](https://github.com/6529-Collections/6529-gradient/issues) or sending a focused pull request. Include the affected ID or contract call, chain, block number and hash, transaction or file, expected result and observation. Describe any RPC or gateway limitations. An unavailable endpoint alone cannot establish a change in the contract or a missing artwork.
