# Read a Gradient

Start with a token ID. IDs use ordinary decimal numbers in the metadata directory and three digits in the art directories.

| ID | JSON | Display image | On-chain data at the recorded block |
| --- | --- | --- | --- |
| 0 | [0](../gradient-json/0) | [000.png](../gradient-image/000.png) | [000.svg](../gradient-svg/000.svg) |
| 9 | [9](../gradient-json/9) | [009.png](../gradient-image/009.png) | [009.svg](../gradient-svg/009.svg) |
| 10 | [10](../gradient-json/10) | [010.png](../gradient-image/010.png) | [010.svg](../gradient-svg/010.svg) |
| 50 | [50](../gradient-json/50) | [050.gif](../gradient-gif/050.gif) | Empty string |
| 100 | [100](../gradient-json/100) | [100.png](../gradient-image/100.png) | [100.svg](../gradient-svg/100.svg) |

For example, the `image` field in file `9` ends in `009.png`. Its `svg` field ends in `009.svg`. File `50` has no `svg` field and carries the trait `Moving: Yes`. Use the image field to display the animation.

## Read Ethereum

Set `ETH_RPC_URL` to a mainnet provider with historical state access. These Foundry commands read the same block as the [verification record](verification.md). They require no signing key.

```sh
contract=0x0C58Ef43fF3032005e472cB5709f8908aCb00205
cast call "$contract" 'ownerOf(uint256)(address)' 9 --block 26713879
cast call "$contract" 'tokenURI(uint256)(string)' 9 --block 26713879
cast call "$contract" 'tokenData(uint256)(string)' 9 --block 26713879
cast call "$contract" 'tokenData(uint256)(string)' 50 --block 26713879
```

At the recorded block, the second call returns `https://6529.mypinata.cloud/ipfs/QmVEAjABzeCG7nSQCc5T6E25ENt8UdgC6JGDTSRzkkTygu/9`. The third returns SVG text and the last returns `""`. Cast quotes strings for display. The [verification tool](../tools/mainnet.py) compares decoded bytes before display formatting.

For another client, use the [ABI array](../abi/Gradient6529.json) with chain ID 1. Read all fields at the same block. A successful call returning empty data differs from a revert for an absent token and from an RPC error. If every read fails, check whether the provider supports historical state at that block.

Treat data and fetched metadata as untrusted input. Display SVGs in an `<img>` element. Keep the SVG markup out of the page's HTML. The contract owner can change both strings, so a captured URI describes one block. See [contract roles](contract.md) for the update rules.

## Choose the document

For the effective URI, start with `tokenURI` on the collection. To recover the historical metadata independently, use `originalJSON` on the renderer. For a display document that selects the on-chain artwork, use `tokenJSON` on the renderer.

| Field | Historical JSON | Renderer display JSON |
| --- | --- | --- |
| `name`, `description`, `attributes` | Numbered name, empty description and three traits | Same values |
| `svg` | Gateway URL for stills, absent for #50 | Same value or omission |
| `image` | Gateway URL for a PNG or the GIF | `onchain:image/svg+xml` or `onchain:image/gif` |
| `metadata_contract` | Absent | Renderer address |

Read [#49](../gradient-json/49) and [#50](../gradient-json/50) side by side. The historical JSON also contains `platform`, `collection_name` and `external_url`. The display document preserves those fields.

To reconstruct a still, run the following commands from the repository root in a shell with Foundry and Python 3.12. Use a mainnet RPC provider with state at the [renderer verification block](../renderer/TESTING.md). The Python command decodes the hex, compares the raw bytes with the recorded digest and creates a new file. It refuses to overwrite an existing file.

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

For the animated work, use [GIF recovery](../renderer/README.md). It reads the 112 parts separately and verifies the reassembled file. The [client record](../renderer/COMPATIBILITY.md) describes how OpenSea and 6529 resolved the display document.

## Contract wallets

A Safe can hold a Gradient. For an incoming `safeTransferFrom` call, check that the receiving wallet’s configured handler accepts `onERC721Received`. Simulate the exact transfer with the intended sender and recipient. A plain `transferFrom` skips that check and can leave a token at an address unable to return it.

For an outgoing transfer, the Safe executes the call as holder. A signer’s personal address has no independent authority over the token. Before granting an operator approval, remember that it also permits burns. A Safe that holds the contract owner role can administer the metadata under its own signing policy. Holding a token alone grants no such power.
