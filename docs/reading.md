# Read a Gradient

Start with a token ID. IDs use ordinary decimal numbers in the metadata
directory and three digits in the art directories.

| ID | JSON | Display image | On-chain data at the recorded block |
| --- | --- | --- | --- |
| 0 | [0](../gradient-json/0) | [000.png](../gradient-image/000.png) | [000.svg](../gradient-svg/000.svg) |
| 9 | [9](../gradient-json/9) | [009.png](../gradient-image/009.png) | [009.svg](../gradient-svg/009.svg) |
| 10 | [10](../gradient-json/10) | [010.png](../gradient-image/010.png) | [010.svg](../gradient-svg/010.svg) |
| 50 | [50](../gradient-json/50) | [050.gif](../gradient-gif/050.gif) | Empty string |
| 100 | [100](../gradient-json/100) | [100.png](../gradient-image/100.png) | [100.svg](../gradient-svg/100.svg) |

For example, the `image` field in file `9` ends in `009.png`. Its `svg` field
ends in `009.svg`. File `50` has no `svg` field and carries the trait
`Moving: Yes`. Use the image field to display the animation.

## Read Ethereum

Set `ETH_RPC_URL` to a mainnet provider with historical state access. These
Foundry commands read the same block as the [verification record](verification.md).
They require no signing key.

```sh
contract=0x0C58Ef43fF3032005e472cB5709f8908aCb00205
cast call "$contract" 'ownerOf(uint256)(address)' 9 --block 26713879
cast call "$contract" 'tokenURI(uint256)(string)' 9 --block 26713879
cast call "$contract" 'tokenData(uint256)(string)' 9 --block 26713879
cast call "$contract" 'tokenData(uint256)(string)' 50 --block 26713879
```

At the recorded block, the second call returns
`https://6529.mypinata.cloud/ipfs/QmVEAjABzeCG7nSQCc5T6E25ENt8UdgC6JGDTSRzkkTygu/9`.
The third returns SVG text and the last returns `""`. Cast quotes strings
for display. The [verification tool](../tools/mainnet.py) compares decoded
bytes before display formatting.

For another client, use the [ABI array](../abi/Gradient6529.json) with chain ID
1. Read all fields at the same block. A successful call returning empty data
differs from a revert for an absent token and from an RPC error. If every
read fails, check whether the provider supports historical state at that block.

Treat data and fetched metadata as untrusted input. Display SVGs in an `<img>`
element. Keep the SVG markup out of the page's HTML. The contract owner
can change both strings, so a captured URI describes one block.
See [contract roles](contract.md) for the update rules.
