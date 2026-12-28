# Gradient in the 6529 protocol

In the [October 2021 launch thread](https://threadreaderapp.com/thread/1445468399656595456.html), punk6529 did not mention TDH. The 6529 network later began counting how long collectors held each Gradient.

## Total Days Held

The [network rules](https://6529.io/network/tdh) count full 24-hour periods for eligible holdings at a snapshot. The network applies a rate to each holding. The Gradient contract itself has no clock for TDH, no TDH balance and no function to claim a reward.

On December 28, 2026, Gradients had the highest base rate in the network. They were the only NFTs above NakamotoFreedom, the card with the highest base rate in The Memes.

| Holding | Base TDH per full day | Source |
| --- | ---: | --- |
| Any of the 101 Gradients | 39.02 | [Gradient records](https://api.6529.io/api/nfts/gradients?page_size=101) |
| NakamotoFreedom, Meme Card #4 | 13.09 | [Card record](https://api.6529.io/api/nfts?id=4&contract=0x33fd426905f149f8376e227d0c9d3340aad17af1) |
| A Pebble | 3.94 | [NextGen token records](https://api.6529.io/api/nextgen/collections/1/tokens) |

For example, one Gradient held for 30 full days contributes `30 × 39.02 = 1,170.60` before rounding and multipliers. The network recalculates TDH from eligible holdings. Selling the Gradient removes its contribution at the next applicable snapshot.

## Multiplier

Each of the first five Gradients adds 0.02 to the collector’s multiplier across eligible holdings. One Gradient takes a multiplier of 1.00 to 1.02. Five take it to 1.10. A sixth still contributes its own holding days but adds no further Gradient bonus. See `gradients` in the [multiplier rules](https://api.6529.io/api/tdh/rules).

## Check the comparison

The December 28 comparison covered 101 Gradients and 592 Meme Cards in the [NFT index](https://api.6529.io/api/nfts?page_size=101&page=1). The [NextGen index](https://api.6529.io/api/nextgen/collections) listed one collection, Pebbles, with 1,000 tokens. For a later comparison, follow every page in both indexes, check distinct IDs and compare the `hodl_rate` values rounded to two decimals. Record the date and rules alongside the result. These API links return current data.

Network policy can change while the [Ethereum contract](contract.md) stays the same. Neither a change of display URI nor the ability to reconstruct an image determines a TDH rate.
