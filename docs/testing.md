# Testing and maintenance

Use Foundry 1.7.1 and Python 3.12. The [configuration](../foundry.toml)
pins the original compiler. The suite needs no Solidity submodules or Python
packages. Once the compiler is available, the default checks work offline.

```sh
forge fmt --check
forge build
python tools/check.py
python -m unittest discover -s tools
forge test
python tools/mutations.py
FOUNDRY_PROFILE=lite forge coverage --report summary
FOUNDRY_PROFILE=deep forge test
```

The profile prefixes above use shell syntax. In PowerShell, set
`$env:FOUNDRY_PROFILE = "deep"` before `forge test` and remove the override
with `Remove-Item Env:FOUNDRY_PROFILE` afterward.

## What each check proves

| Check | Scope |
| --- | --- |
| [Reproducible build](verification.md) | Source, compiler inputs, creation and runtime bytes, ABI and storage |
| [Collection inventory](../tools/check.py) | All IDs, trait and file conventions, the GIF exception and byte digests |
| [Distribution](distribution.md) | Replay of 537 transfers, first recipients, final holders, settlement prices, fees and refunds |
| [Behavior map](contract.md) | Each compiled method has a signature in the reference. Every named Solidity test maps to a rule. Local documentation links resolve. |
| [Unit and fuzz suites](../test) | Mint order, interfaces, permissions, metadata isolation, transfers, burns, event order and receiver callbacks |
| [Stateful model](../test/Lifecycle.t.sol) | An independent ledger tracks three accounts, individual approvals and burns across sequences. Live balances plus burns must equal 101. |
| [Mutation checks](../tools/mutations.py) | Each selected test passes on the original and fails on its intended change in a temporary directory. Compilation errors and missing tests fail the checker. |
| [Checker tests](../tools/test_checks.py) | ABI, bytecode and layout changes, string decoding, RPC batch order, deployment timestamps, holder balances, supply, catalogue ranges, transaction order, write counts and encoded inputs |
| [Publication inputs](../tools/history.py) | Match 108 calls against a saved explorer export, including 103 SVG payloads. Run separately as described in [verification](verification.md). |
| [Historical comparison](../tools/mainnet.py) | Deployment events, runtime, supply, balances, URIs and on-chain data at the recorded block. Run separately with network access. |

The [workflow](../.github/workflows/ci.yml) runs the offline checks on pull
requests and main. Only manual dispatch adds the deep profile. There is no schedule.
No workflow uses a signing key or deploys a contract.

| Profile | Cases per fuzz test | Sequences | Calls per sequence |
| --- | ---: | ---: | ---: |
| lite | 64 | 16 | 64 |
| default | 256 | 256 | 128 |
| deep | 10,000 | 2,000 | 256 |

The handler calls `approve`, `transferFrom`, `safeTransferFrom` or `burn`. It checks
the selected ID after each transition and all 101 IDs at the end of each
sequence. Selecting a burned ID is a no-op. Any unexpected revert fails the
run. Operator grants, administration and receiver behavior have separate
focused tests.

## Reading the results

The initial deep run passed 16 tests with 50,000 generated fuzz cases and
512,000 handler calls. All eight selected mutations were detected. The
coverage report for the flattened file counted 147 of 203 lines. The remaining
lines belong to unused context, address and hexadecimal helpers and the
overridden base URI implementation. The report includes library code that
the deployed contract does not call. The eight changes are a fixed sample,
not a general mutation score.

To reproduce a failure, run `forge test --match-test testFuzz_BurnAndEvents -vvvv`
with the failing test name and the original profile. Retain the failing seed
or sequence. Compare the result with the [contract reference](contract.md)
before changing a test. The model covers a finite set of actors and actions.
It cannot prove every possible interaction.

See [contributing and reporting](reporting.md) for corrections and sensitive concerns.
