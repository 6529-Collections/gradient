# Contract reference

[Gradient6529](../contracts/6529Gradient.sol) combines ERC-721, burn support
and a single administrator. Its [ABI](../abi/Gradient6529.json) has 20 functions
and four events. A new local instance starts with empty metadata. The
[mainnet snapshot](../deployments/collection.json) records later state.

## Who controls what?

| Role | Authority | How to check |
| --- | --- | --- |
| Contract owner | Set the collection URI prefix, replace any live token's data, transfer or renounce administration | `owner()` |
| Token holder | Transfer or burn that ID, approve one address, appoint operators | `ownerOf(uint256)` |
| Approved address | Transfer or burn one ID until approval clears | `getApproved(uint256)` |
| Operator | Transfer, burn or approve individual tokens held by the appointing account | `isApprovedForAll(address,address)` |

A wallet can hold several roles. Contract ownership alone gives no authority
to move someone else's tokens. A token purchase grants no administrative rights.

## Identity and supply

- `name()` returns `6529 Gradient`. `symbol()` returns `6529G`.
- `supportsInterface(bytes4)` recognizes ERC-165 (`0x01ffc9a7`), ERC-721
  (`0x80ac58cd`) and ERC-721 Metadata (`0x5b5e139f`). It reports false for
  ERC-721 Enumerable and ERC-2981.
- `balanceOf(address)` counts live tokens for a nonzero account. There is no
  public mint function or `totalSupply`. The constructor minted IDs 0–100 to
  `0xfD22004806A6846EA67ad883356be810F0428793`. Each burn reduces supply by one.

## Metadata and administration

| Call | Behavior |
| --- | --- |
| `tokenURI(uint256)` | Returns the prefix plus the decimal ID. An empty prefix yields an empty string. The contract inserts no slash, padding or file extension. |
| `tokenData(uint256)` | Returns the stored string. An empty string is valid. |
| `setBaseURI(string)` | Replaces the prefix for every live token. |
| `setTokenData(uint256,string)` | Replaces one live token's string. The contract accepts arbitrary content. |
| `transferOwnership(address)` | Gives administration to a nonzero account immediately. |
| `renounceOwnership()` | Sets the administrator to zero. No public method restores the role. Tokens remain transferable and burnable. |

The final four calls require the administrator. Both ownership changes emit
`OwnershipTransferred`. Neither metadata setter emits an event. Record the
block for each read of `tokenURI` and `tokenData`. A value can change and
return to its earlier state between reads. To trace every update, inspect
successful calls to both setters, including internal calls.

## Approvals, transfers and burns

- `approve(address,uint256)` sets one approval or clears it with the zero
  address. Only the holder or an operator can do this. The holder cannot
  approve themselves. Each call emits `Approval`.
- `setApprovalForAll(address,bool)` grants or revokes an operator for the
  caller and emits `ApprovalForAll`. Self-appointment reverts. Revocation
  leaves individual approvals in place.
- `transferFrom(address,address,uint256)` requires the current holder as
  sender argument and a nonzero destination. It clears the ID's approval,
  emits `Approval` and then `Transfer`, even for a transfer to the same holder.
- `safeTransferFrom(address,address,uint256)` and
  `safeTransferFrom(address,address,uint256,bytes)` also call
  `onERC721Received` on a destination with code. The short form supplies empty
  bytes. The receiver observes the new ownership. Rejection rolls back the
  transfer, balances and approval.
- `burn(uint256)` clears approval, decreases the holder's balance and emits
  a `Transfer` to zero. Owner, approval, URI and data queries then revert.
  The old data is no longer accessible through the getter. Burning does not
  erase public history or delete the token's data mapping.

## Behavior and tests

The [offline checker](../tools/check.py) checks that the reference lists every
compiled method signature. It compares test names in backticks throughout
the reference with the functions in `test/*.t.sol` and flags missing or
obsolete names. Each row links to the suite that exercises the rule.

| Rule | Executable checks |
| --- | --- |
| [Initial state and mint order](../test/Collection.t.sol) | `test_GenesisAndLogs`, `test_IdentityAndInterfaces` |
| [Missing IDs and metadata](../test/Collection.t.sol) | `testFuzz_UnknownId`, `test_AllDecimalSuffixesAndReset`, `testFuzz_MetadataIsolation` |
| [Administration](../test/Collection.t.sol) | `test_AdminAndHolderAreSeparate`, `test_TransferAndRenounceAdministration` |
| [Account and approval rules](../test/Tokens.t.sol) | `test_InvalidApprovalsAndBalances`, `test_OperatorScopeAndRevocation` |
| [Transfers and logs](../test/Tokens.t.sol) | `test_TransferPreconditions`, `test_SelfTransferClearsApproval`, `testFuzz_TransferAndEvents` |
| [Permanent removal](../test/Tokens.t.sol) | `testFuzz_BurnAndEvents` |
| [Receiver acceptance and rollback](../test/Receivers.t.sol) | `testFuzz_SafeTransferReceipt`, `test_ReceiverRejectionIsAtomic` |
| [Supply, holders and approvals across sequences](../test/Lifecycle.t.sol) | `invariant_BalancesAndBurns` |
