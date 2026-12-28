# Architecture and security

The [original ERC-721](../contracts/6529Gradient.sol) answers who owns a Gradient. Its `tokenURI` tells a client where to look for metadata. The [renderer](../renderer/src/GradientRenderer.sol) reproduces the original metadata and artwork for any issued ID.

## Three ways to read #50

| Starting point | Result at the recorded blocks | Who can change it? |
| --- | --- | --- |
| Collection · `tokenURI(50)` | An HTTPS gateway URL for the [IPFS document](../gradient-json/50), which refers to a GIF | The collection administrator can replace the common prefix. |
| Collection · `tokenData(50)` | An empty string | The collection administrator can replace one live token’s string. |
| Renderer · `metadata(50, "image")` | The original GIF (2,741,436 bytes) | The renderer and its 112 data contracts have no update function. |

The [collection census](collection.md) and [renderer comparison](../renderer/TESTING.md) used different blocks. Neither contract calls the other. A client decides which contract to query. Writing a string to `tokenData` has no effect on `tokenURI`.

## What survives a change?

**A different base URI.** The next `tokenURI` read for every live token uses the new prefix. The previous IPFS content identifiers remain valid for the same files. Clients can continue to show cached results. Neither setter announces a metadata change in an event.

**A different administrator.** The new administrator inherits both setters immediately. Administration gives no transfer right over a collector’s token. If the administrator renounces ownership, both setters become inaccessible. Renunciation would leave the existing prefix in place, including any reliance on a gateway.

**A burn.** The original contract rejects subsequent ownership, URI and data queries for that ID. The renderer still returns the artwork. A successful render cannot establish that a token exists or that anyone owns it.

## Preservation and recovery

| Failure | Independent check |
| --- | --- |
| The gateway stops responding | Take the CID and path from the [inventory](../deployments/gradient-inventory.csv). Try another IPFS node or verify the local files with `python tools/inventory.py`. A CID identifies bytes but cannot make a node retain them. |
| A site shows a different image | Read the collection at a specified block. Compare the decoded file with the [hash for that format](../deployments/art.json). PNG and SVG encodings of the same design have different digests. |
| An RPC provider rejects the full GIF response | [Recover the 112 parts](../renderer/README.md) with small code reads. A transport error alone says nothing about the contents of a part. |
| A part fails its integrity check | Record the block hash and part index. Repeat the read through another provider. Keep the failed result separate from verified files. |
| A client cannot resolve `web3://` | Call the [reader ABI](../renderer/deployments/GradientRenderer.abi.json) directly. Check the document and image independently. |

Ethereum can supply all 101 historical JSON documents, the 100 SVGs and the GIF. The historical PNG encodings still require a file source such as IPFS or this repository. Rasterizing an SVG again can give the same appearance with different file bytes.

## Client safety

Treat a URI or SVG returned by the collection as input from the administrator. Do not insert raw markup into a page or let a document choose an arbitrary RPC endpoint. For a client dedicated to Gradient, check chain ID 1, the collection address and the requested ID before selecting a resolver. For the fixed renderer, also check the [reader address and exact path](../renderer/REFERENCE.md). Verify the decoded image against its expected hash before publishing it.

The [contract reference](contract.md) lists the permissions behind each operation. [Report a discrepancy](reporting.md) with the block and transaction or file needed to reproduce it.
