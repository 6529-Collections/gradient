# Gradient validation

On December 27, 2026, the local checks used the [deployed release](verification.md)
from [source revision befcfa2](https://github.com/6529-Collections/6529-gradient/tree/befcfa2bf9575cfd8acd53a903e6d054e5528607).
These checks cover the original NFT. The
[renderer tests](../renderer/TESTING.md) cover the reader and test collection.
Before testing behavior, compare both
the creation and runtime bytes with the [mainnet record](../deployments/mainnet.json).
The runtime SHA-256 is `5b4fa617493cc45d34c4a21f8faed9ab1355c0340c7b0fcb224388123be4d0da`.
These tests start from issuance on local EVMs. [Historical reads](verification.md)
use separate RPC commands and recorded blocks.

| Check | Local result | When it runs |
| --- | --- | --- |
| Build and unit suites | Exact match, 16 Solidity tests and 25 Python tests passed | PRs and main |
| Coverage | All 147 required lines, 40 functions and 46 branch outcomes hit | PRs and main |
| Selected mutations | 8 of 8 detected | PRs and main |
| Extended Foundry | 50,000 fuzz cases and 512,000 handler calls | Manual |
| Systematic mutations | 33 of 33 detected, no survivors | Manual |
| Z3 ledger rules | Four proofs with 11 satisfiable examples | Manual |
| Py-EVM ledger | Four sequences, 768 actions, 137 simulated burns | Manual |

## Ordinary checks

Use Foundry 1.7.1 and Python 3.12. The [configuration](../foundry.toml)
pins the original compiler. The ordinary suite needs no Solidity submodules or Python
packages. Once the compiler is available, the default checks work offline.

```sh
forge fmt --check
forge build
python tools/check.py
python -m unittest discover -s tools
forge test
python tools/mutations.py
python tools/coverage_gate.py
```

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
requests and main. Manual dispatch adds the extended checks.
There is no schedule. The tests use no signing keys or public transactions.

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

## Coverage requirements

[The gate](../tools/coverage_gate.py) runs the lite profile and checks a fresh
LCOV report against the [source inventory](../tools/coverage.json). It requires
a hit for **each** included item. A missing file, changed inventory, duplicate
item or inconsistent total fails the run. The whole flattened file recorded
147/203 lines, 40/54 functions and 46/68 branch outcomes. Foundry also
reported 122/181 statements. Statement counts are informational.

The denominator excludes unused context lines 21–24, address helpers
144–279, hexadecimal helpers 319–345 and the overridden base URI function
643–645 in the [original source](../contracts/6529Gradient.sol). Three further
outcomes at lines 780, 796 and 797 would require a rejecting receiver, zero
recipient or duplicate mint. The original constructor sends consecutive IDs
to a fixed nonzero account without code. There is no later mint function.
Foundry measures source locations. It does not count every EVM path.

## Extended checks

Run these from the root after ordinary checks in a Python 3.12 virtual
environment. The [dependency file](../tools/extended.txt) pins the direct
packages. Installation needs network access or a local wheel cache.

```sh
FOUNDRY_PROFILE=deep forge test --fuzz-seed 6529
forge build --force
python tools/check.py
python tools/campaign.py
python -m pip install --only-binary=:all: -r tools/extended.txt
python tools/prove.py
python tools/ledger.py
```

The profile prefix above uses shell syntax. In PowerShell, set
`$env:FOUNDRY_PROFILE = "deep"` before the Foundry test command and remove the
override with `Remove-Item Env:FOUNDRY_PROFILE` afterward. The local deep
Foundry suite took 106 seconds. The workflow allows 45 minutes for a manual
run including package installation and 15 minutes for ordinary runs.

[The campaign](../tools/campaign.py) regenerates the [33 changes](../tools/mutants.json)
from the release. It drops each event and swaps its address fields in separate
runs, changes each balance step to zero and two, and shifts each holder,
approval and data mapping index by one. It runs 15 unit and fuzz tests with
seed 6529 on the original, then changes one site per temporary build.
One mint change prevents normal setup. It runs against a separate baseline
and a test that constructs the collection inside its own body.

Each change must fail its designated test. The score is detections divided
by 33 and the floor is 33/33. The runner prints failing tests and survivors.
A build error, timeout, failed setup or missing result stops the campaign.
This score applies only to these operators. The eight ordinary checks
remain separate.

[The Z3 model](../tools/prove.py) interprets the balance and holder writes
in the pinned mint, transfer and burn bodies. It unrolls 101 mints and
checks an arbitrary account, selected ID and distinct second ID. It checks
balance changes, ownership, preservation of other IDs and conservation of
live IDs plus burns. Every proof requires satisfiable examples, including
a transfer to the same holder, and an unsatisfiable negation. It assumes
valid initial counts, successful calls, integer arithmetic and no intervening
callback. It does not model authorization, compiler output or all EVM effects.

[The Python runner](../tools/ledger.py) executes the verified creation bytes
in Py-EVM under London rules and checks the installed runtime. A separate
ledger tracks five accounts, individual approvals, operators and burns.
After each action it reads the selected ID and all five balances.
Their sum plus the burn count must equal 101. It checks
all 101 IDs and all operator pairs at both ends of each sequence. The runner
uses local messages with account recipients. Foundry covers receiver callbacks.
Replay a sequence with `python tools/ledger.py --seed 6530 --sequences 1 --steps 192`.
The default seeds are 6529 through 6532. The runner reports the seed and
zero-based step on a mismatch. The full run requires every action class.

To reproduce a Foundry failure, run `forge test --match-test testFuzz_BurnAndEvents -vvvv`
with the failing test name and the original profile. Retain the failing seed
or sequence. Compare the result with the [contract reference](contract.md)
before changing a test. The model covers a finite set of actors and actions.
It cannot prove every possible interaction.

See [contributing and reporting](reporting.md) for corrections and sensitive concerns.
