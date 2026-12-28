# The 6529 Gradient collection

One Ethereum transaction created all 101 works. Publication took place over the next two days. The contract records the original mint and the artwork separately, so the mint date alone cannot tell you when the SVGs appeared. The [distribution record](distribution.md) follows each work after mint.

## The launch

In [posts 82–89](https://threadreaderapp.com/thread/1445468399656595456.html) of *On A Pathway To An Open Metaverse*, punk6529 introduced the artist behind the logo. Post 84 showed #0, #33, #67 and #100. Post 85 described keeping the work on both Ethereum and IPFS. Post 86 reserved #0 for the museum. There was no fixed schedule for the auctions.

The thread spoke of 100 shades. Post 89 singled out #50 for a different reason. It moves. The constructor minted 101 tokens, including both endpoints. The [first sale](distribution.md) took place on October 8, three days after the mint.

## Catalogue

The [visual catalogue](catalogue.md) shows every work in ID order. The last column below refers to `tokenData` on the original ERC-721 at block 26,713,879.

| Token IDs | Works | Background | Image | On-chain data |
| --- | ---: | --- | --- | --- |
| 0–49 | 50 | White | PNG | SVG |
| 50 | 1 | Black and White | GIF | Empty |
| 51–100 | 50 | Black | PNG | SVG |

The [machine-readable index](../deployments/collection.json) gives the inclusive ranges. Find each unpadded ID in [metadata](../gradient-json). The [PNGs](../gradient-image) and [SVGs](../gradient-svg) use three digits. [050.gif](../gradient-gif/050.gif) is the sole animation. See the [reading guide](reading.md) for examples or [OpenSea](https://opensea.io/collection/6529-gradient) for a marketplace view.

## October 2021

All times are UTC. The [transaction index](../deployments/publication.csv) records the block, position, time, transaction hash, method and argument for 108 successful direct calls after deployment. For SVG writes, the last column is the token ID. The SVG file supplies the complete string argument.

| Date and time | What happened |
| --- | --- |
| October 5, 19:14:56 | [Deployment](https://etherscan.io/tx/0x51dd94e11a593be96e7be2e41e9c2da4ad9b5a1e4f17ba8541a56644a1f8c264) minted IDs 0–100 to one address. The two metadata fields began empty. |
| October 5, 19:40:11 | The deployer [transferred administration](https://etherscan.io/tx/0xfdeef28af17f048eea9c1b3d409f798855865a28c9423d86e7bc6529cacc6416) to the initial recipient. |
| October 6, 18:13:17 | The first [base URI](https://etherscan.io/tx/0xe3a3a44ecbbddb7435a847141269dc1349cee3284b26cdfec3a8753b890d1b6e) pointed to an IPFS directory through a gateway. |
| October 6, 18:26:24 | The recipient [transferred administration](https://etherscan.io/tx/0x566eeec4a145ed0411cae1ecd42f2e02314abf5b6ec3c096e8d26e75ac44827b) to the address that wrote the SVGs. |
| October 7, 09:09:01–13:10:42 | The administrator wrote SVG data for 100 distinct IDs, from [#0](https://etherscan.io/tx/0x036bbbad2465718e78ae732c91f0f8732160c855865ffc72a0b13a5c2488ada4) to [#100](https://etherscan.io/tx/0xdff98f8b82a286eb7ba1bb619785dcbd0bbebc7ad67c55e66ea40e6f4ee762dc). |
| October 7, 14:35:34 | [Administration returned](https://etherscan.io/tx/0xfaddd7087b419bcf91bec0db1878cd0eab3ea7e94113d8e6276c711a8d5b8ea0) to the initial token recipient. |
| October 7, 17:20:42 | A [second base URI](https://etherscan.io/tx/0x628c9c290546b2ae004ed092f7c4bb4b1343fbbad0dc1c44849db73674d1965b) selected the directory observed at the snapshot. |

The **103 SVG writes** cover 100 distinct works. The administrator wrote the SVGs for [17](../gradient-svg/017.svg) and [18](../gradient-svg/018.svg) twice each. The index also records two writes for [80](../gradient-svg/080.svg). Each repeat matched the original bytes. No write in the index targets ID 50. The metadata setters emit no event, so a log-only reconstruction misses these calls. The index covers direct calls through block 13,373,107. It does not describe every subsequent transfer or every internal call.

## Supply at the snapshot

| Observation | Value |
| --- | --- |
| Issuance | 2021-10-05T19:14:56Z · block 13,360,863 · 101 minted |
| Snapshot | 2026-12-26T10:17:59Z · [block 26,713,879](https://etherscan.io/block/26713879) |
| Outstanding | 101 tokens across 68 holder addresses |
| Burned | 0 |

The constructor emitted 101 mint events. The contract has no later mint path. At the snapshot, `ownerOf` returned a nonzero address for each ID. Grouping those results by address gave the same counts as `balanceOf` for every holder. All minted IDs still existed, so none had burned. An address can represent a person, a contract or a shared account. The address count cannot identify the number of individual collectors.

[Repeat the checks](verification.md) to compare the transaction inputs, deployment logs and pinned Ethereum reads with the local files.

## The animation on Ethereum

On December 27, 2026, [112 deployments](../renderer/deployments/parts.csv) placed the original GIF in Ethereum bytecode. The [renderer deployment](https://etherscan.io/tx/0x033c2a13afea12fa650eab57bf56286dde1ab2f3511952fe8e89711dc62fed82) followed at block 26,724,607. The renderer can reproduce each SVG and the historical JSON for every ID. It joins the parts by index to recover #50. Two separate contracts issued four [display samples](../renderer/COMPATIBILITY.md). Their burns had no effect on Gradient supply.

## December 28 census

At [block 26,728,840](https://etherscan.io/block/26728840), 2026-12-28T12:32:23Z, the contract had 101 live tokens across 68 holder addresses and no burns. The block hash was `0x74c7daf18dc6c01cd1436576ff1e0635fc9ad269d586a86f33c3aaa56bd10d18`.

The [mainnet checker](../tools/mainnet.py) matched the deployed runtime and administrator to the [December 26 record](../deployments/collection.json). It checked every holder balance against the per-ID ownership reads. All 101 URIs still used the recorded gateway prefix. The 100 SVGs matched the local files and #50 returned an empty string. Equal holder counts alone cannot establish that the same wallets held the same IDs between blocks.

The [transfer ledger](distribution.md) ends at block 26,722,319. This later census adds a state observation without extending the ledger.
