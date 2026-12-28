# Testing 6529 Gradient

Run the collection suite first. The renderer replay uses its build artifacts. Both projects run ordinary checks on pull requests and pushes to main. Extended campaigns run only on manual dispatch. Independent [Ethereum verification](VERIFICATION.md) uses separate read-only commands. These tests do not constitute an independent audit.

1. [Collection tests](#collection-tests)
2. [Renderer tests](#renderer-tests)
3. [Contributing](#contributing)

## Collection tests

On December 27, 2026, the local checks used the [deployed release](VERIFICATION.md) from [source revision befcfa2](https://github.com/6529-Collections/6529-gradient/tree/befcfa2bf9575cfd8acd53a903e6d054e5528607). Before testing behavior, compare both the creation and runtime bytes with the [mainnet record](deployments/mainnet.json). The runtime SHA-256 is `5b4fa617493cc45d34c4a21f8faed9ab1355c0340c7b0fcb224388123be4d0da`. These tests start from issuance on local EVMs. [Historical reads](VERIFICATION.md) use separate RPC commands and recorded blocks.

| Check | Local result | When it runs |
| --- | --- | --- |
| Build and unit suites | Exact match, 16 Solidity tests and 25 Python tests passed | PRs and main |
| Coverage | All 147 required lines, 40 functions and 46 branch outcomes hit | PRs and main |
| Selected mutations | 8 of 8 detected | PRs and main |
| Extended Foundry | 50,000 fuzz cases and 512,000 handler calls | Manual |
| Systematic mutations | 33 of 33 detected, no survivors | Manual |
| Z3 ledger rules | Four proofs with 11 satisfiable examples | Manual |
| Py-EVM ledger | Four sequences, 768 actions, 137 simulated burns | Manual |

### Ordinary checks

The current suite includes two additional Python tests for catalogue entries and section links, bringing the collection total to 27 Python tests.

Use Foundry 1.7.1 and Python 3.12. The [configuration](foundry.toml) pins the original compiler. The ordinary suite needs no Solidity submodules or Python packages. Once the compiler is available, the default checks work offline.

```sh
forge fmt --check
forge build
python tools/check.py
python -m unittest discover -s tools
forge test
python tools/mutations.py
python tools/coverage_gate.py
```

### What each check proves

| Check | Scope |
| --- | --- |
| [Reproducible build](VERIFICATION.md) | Source, compiler inputs, creation and runtime bytes, ABI and storage |
| [Collection inventory](tools/check.py) | All IDs, trait and file conventions, the GIF exception and byte digests |
| [Distribution](VERIFICATION.md) | Replay of 537 transfers, first recipients, final holders, settlement prices, fees and refunds |
| [Behavior map](#behavior-and-tests) | Each compiled method has a signature in the verification guide. Every named Solidity test maps to a rule. Local documentation links resolve. |
| [Unit and fuzz suites](test) | Mint order, interfaces, permissions, metadata isolation, transfers, burns, event order and receiver callbacks |
| [Stateful model](test/Lifecycle.t.sol) | An independent ledger tracks three accounts, individual approvals and burns across sequences. Live balances plus burns must equal 101. |
| [Mutation checks](tools/mutations.py) | Each selected test passes on the original and fails on its intended change in a temporary directory. Compilation errors and missing tests fail the checker. |
| [Checker tests](tools/test_checks.py) | ABI, bytecode and layout changes, string decoding, RPC batch order, deployment timestamps, holder balances, supply, catalogue ranges, transaction order, write counts and encoded inputs |
| [Publication inputs](tools/history.py) | Match 108 calls against a saved explorer export, including 103 SVG payloads. Run separately as described in [verification](VERIFICATION.md). |
| [Historical comparison](tools/mainnet.py) | Deployment events, runtime, supply, balances, URIs and on-chain data at the recorded block. Run separately with network access. |

The [workflow](.github/workflows/ci.yml) uses the following profiles.

| Profile | Cases per fuzz test | Sequences | Calls per sequence |
| --- | ---: | ---: | ---: |
| lite | 64 | 16 | 64 |
| default | 256 | 256 | 128 |
| deep | 10,000 | 2,000 | 256 |

The handler calls `approve`, `transferFrom`, `safeTransferFrom` or `burn`. It checks the selected ID after each transition and all 101 IDs at the end of each sequence. Selecting a burned ID is a no-op. Any unexpected revert fails the run. Operator grants, administration and receiver behavior have separate focused tests.

### Behavior and tests

The [offline checker](tools/check.py) compares every signature in the compiled ABI with the [selector table](VERIFICATION.md#function-selectors). It also compares this list with every test and invariant in `test/*.t.sol`.

| Rule | Executable checks |
| --- | --- |
| [Initial state and mint order](test/Collection.t.sol) | `test_GenesisAndLogs`, `test_IdentityAndInterfaces` |
| [Missing IDs and metadata](test/Collection.t.sol) | `testFuzz_UnknownId`, `test_AllDecimalSuffixesAndReset`, `testFuzz_MetadataIsolation` |
| [Administration](test/Collection.t.sol) | `test_AdminAndHolderAreSeparate`, `test_TransferAndRenounceAdministration` |
| [Account and approval rules](test/Tokens.t.sol) | `test_InvalidApprovalsAndBalances`, `test_OperatorScopeAndRevocation` |
| [Transfers and logs](test/Tokens.t.sol) | `test_TransferPreconditions`, `test_SelfTransferClearsApproval`, `testFuzz_TransferAndEvents` |
| [Permanent removal](test/Tokens.t.sol) | `testFuzz_BurnAndEvents` |
| [Receiver acceptance and rollback](test/Receivers.t.sol) | `testFuzz_SafeTransferReceipt`, `test_ReceiverRejectionIsAtomic` |
| [Supply, holders and approvals across sequences](test/Lifecycle.t.sol) | `invariant_BalancesAndBurns` |

### Coverage requirements

[The gate](tools/coverage_gate.py) runs the lite profile and checks a fresh LCOV report against the [source inventory](tools/coverage.json). It requires a hit for **each** included item. A missing file, changed inventory, duplicate item or inconsistent total fails the run. The whole flattened file recorded 147/203 lines, 40/54 functions and 46/68 branch outcomes. Foundry also reported 122/181 statements. Statement counts are informational.

The denominator excludes unused context lines 21–24, address helpers 144–279, hexadecimal helpers 319–345 and the overridden base URI function 643–645 in the [original source](contracts/6529Gradient.sol). Three further outcomes at lines 780, 796 and 797 would require a rejecting receiver, zero recipient or duplicate mint. The original constructor sends consecutive IDs to a fixed nonzero account without code. There is no later mint function. Foundry measures source locations. It does not count every EVM path.

### Extended collection checks

Run these from the root after ordinary checks in a Python 3.12 virtual environment. The [dependency file](tools/extended.txt) pins the direct packages. Installation needs network access or a local wheel cache.

```sh
FOUNDRY_PROFILE=deep forge test --fuzz-seed 6529
forge build --force
python tools/check.py
python tools/campaign.py
python -m pip install --only-binary=:all: -r tools/extended.txt
python tools/prove.py
python tools/ledger.py
```

The profile prefix above uses shell syntax. In PowerShell, set `$env:FOUNDRY_PROFILE = "deep"` before the Foundry test command and remove the override with `Remove-Item Env:FOUNDRY_PROFILE` afterward. The local deep Foundry suite took 106 seconds. The workflow allows 45 minutes for a manual run including package installation and 15 minutes for ordinary runs.

[The campaign](tools/campaign.py) regenerates the [33 changes](tools/mutants.json) from the release. It drops each event and swaps its address fields in separate runs, changes each balance step to zero and two, and shifts each holder, approval and data mapping index by one. It runs 15 unit and fuzz tests with seed 6529 on the original, then changes one site per temporary build. One mint change prevents normal setup. It runs against a separate baseline and a test that constructs the collection inside its own body.

Each change must fail its designated test. The score is detections divided by 33 and the floor is 33/33. The runner prints failing tests and survivors. A build error, timeout, failed setup or missing result stops the campaign. This score applies only to these operators. The eight ordinary checks remain separate.

[The Z3 model](tools/prove.py) interprets the balance and holder writes in the pinned mint, transfer and burn bodies. It unrolls 101 mints and checks an arbitrary account, selected ID and distinct second ID. It checks balance changes, ownership, preservation of other IDs and conservation of live IDs plus burns. Every proof requires satisfiable examples, including a transfer to the same holder, and an unsatisfiable negation. It assumes valid initial counts, successful calls, integer arithmetic and no intervening callback. It does not model authorization, compiler output or all EVM effects.

[The Python runner](tools/ledger.py) executes the verified creation bytes in Py-EVM under London rules and checks the installed runtime. A separate ledger tracks five accounts, individual approvals, operators and burns. After each action it reads the selected ID and all five balances. Their sum plus the burn count must equal 101. It checks all 101 IDs and all operator pairs at both ends of each sequence. The runner uses local messages with account recipients. Foundry covers receiver callbacks. Replay a sequence with `python tools/ledger.py --seed 6530 --sequences 1 --steps 192`. The default seeds are 6529 through 6532. The runner reports the seed and zero-based step on a mismatch. The full run requires every action class.

To reproduce a Foundry failure, run `forge test --match-test testFuzz_BurnAndEvents -vvvv` with the failing test name and the original profile. Retain the failing seed or sequence. Compare the result with the [contract reference](README.md) before changing a test. The model covers a finite set of actors and actions. It cannot prove every possible interaction.

## Renderer tests

On December 27, 2026, the [release record](renderer/deployments/mainnet.json) matched Ethereum at block 26,724,616, hash `0xde062a7be168a70e6e2e53e05da508a36d485b4b6740a53d106c66648c040c02`. The [renderer runtime](renderer/src/GradientRenderer.sol) SHA-256 is `3db0e0cb2ef5e2ce1876ba9de804bbc3d04da93da9c9e3e6d2d5a901bbf2bf06`. The [test runtime](renderer/src/RenderCompatibilityTest.sol) SHA-256 is `b37bc22b4edb5faa9b2acfc6e879a099fafff0bbe6a2179b05c8de05f0bf68d4`.

| Check | Recorded result | When |
| --- | --- | --- |
| [Build and replay](renderer/verify.py) | Both contracts reproduced, all 101 IDs and 112 pieces matched | PRs and main |
| [Evidence checks](renderer/test_release.py) | 11 of 11 successful, including output collisions, duplicate keys, changed blocks and stale ABI or storage | PRs and main |
| [Solidity suites](renderer/test) | 25 of 25 successful | PRs and main |
| [Coverage gate](renderer/measure.py) | 148/148 lines, 39/39 functions and 19/20 branch outcomes across four source files | PRs and main |
| [Source mutations](renderer/mutate.py) | 10/10 detected | PRs and main |
| Deep Foundry | 70,000 fuzz cases and 65,536 invariant calls with zero unexpected reverts | Manual |
| [Py-EVM](renderer/independent.py) | 101 images and original documents, 512 recovery steps, two sample retirements and 225/225 mutations detected | Manual |
| [Z3](renderer/prove.py) | Three arithmetic properties with nine satisfiable examples | Manual |
| Ethereum comparison | Both deployments, two samples, 112 storage transactions and all original URIs, metadata and images matched | Separate RPC run |

### Reproduce locally

Start at the repository root after the collection build. The [renderer project](renderer/foundry.toml) pins Solidity 0.8.30.

```sh
cd renderer
forge fmt --check
forge build --sizes
forge test
python -m unittest discover
python verify.py
python mutate.py
python measure.py
```

The [release checks](renderer/release.py) pin creation input, compiler, ABI and storage layout. A disposable loopback Anvil node recreates the mainnet deployer address and nonces. It runs both constructors, checks the two runtime hashes and compares event order, fields, sample metadata and locks. It installs fixture code for the GIF at the recorded addresses.

Only on this local node, a copy of the original NFT switches to the reader's URI prefix. A purpose-built test client parses all 101 URIs and calls the expected methods directly. It checks the display fields and compares the archive, SVGs and GIF byte for byte. It restores the recorded prefix and rechecks every ID. The gas budgets per call are 50,000 for a display document, 40,000 for an SVG, 100,000 for one part and 16,777,216 for the full GIF. This checks the contracts together. It does not test a third-party resolver or marketplace.

To reproduce the GIF measurement, run `python verify.py` after the builds above. The replay also sends the same `metadata(50, "image")` call as a transaction on its disposable Anvil node under Osaka rules. It prints `gasUsed` from the receipt, including intrinsic gas. The measurement excludes any cost to copy the result into a calling contract.

### Rules and regression tests

| Behavior | Tests |
| --- | --- |
| [All IDs, exact archive and SVGs](renderer/test/Renderer.t.sol) | `testEntireCollection`, `testMetadataAddressPreservesLeadingZeros`, `testFuzzCallerIndependence` |
| [Interfaces, ID range, keys and value](renderer/test/Renderer.t.sol) | `testStandardsAndSize`, `testFuzzInterface`, `testRejectsEtherAndUnknownSelectors`, `testFuzzInvalidId`, `testFuzzUnsetKeys`, `testUnsetKeysEvenWhenGifIsAbsent` |
| [Ordered parts and complete return](renderer/test/GIF.t.sol) | `testAllParts`, `testFullImage`, `testCanonicalReturnEncoding`, `testFuzzInvalidPart` |
| [Missing or incorrect bytes](renderer/test/GIF.t.sol) | `testMissingPartFailsClosed`, `testWrongStopPrefixFailsClosed`, `testWrongFinalByteFailsClosed`, `testSwappedChunksFailClosed`, `testTruncationAndRestoration` |
| [Damage and recovery model](renderer/test/RecoveryInvariant.t.sol) | `invariant_onlyOriginalChunksAreReadable` |
| [Test collection documents and addresses](renderer/test/Compatibility.t.sol) | `testNeutralDocuments`, `testAddressRulesAndCollectionURI` |
| [Locks and retirement in either order](renderer/test/Compatibility.t.sol) | `testFuzzLocked`, `testRetirement`, `testRetireAnimationFirst`, `testFuzzUnknown` |

The [coverage inventory](renderer/coverage.json) requires every listed item except the aggregate digest mismatch at line 153 of [GradientGIF](renderer/src/GradientGIF.sol). A changed part normally fails the earlier code hash check. The independent campaign alters the expected final digest in a local copy to exercise that error. Foundry reports source locations and can warn about unmapped anchors in library code. These numbers do not measure every instruction or path.

The ten source changes each require the named test to pass on the baseline and fail on the changed copy. A missing test, broken build, timeout or failed setup stops the check. Every case must score. The separate Python campaign changes one address byte and one hash byte in separate runs for each row, then the full digest. All 225 must revert with the expected ABI error and index where applicable. These scores describe these changes only.

### Extended renderer checks

Run these commands from `renderer/` in a Python virtual environment.

```sh
FOUNDRY_PROFILE=deep forge test --fuzz-seed 6529
forge build --force
python -m pip install --only-binary=:all: -r ../tools/extended.txt
python prove.py
python independent.py --seed 6529
```

For PowerShell use the [profile instructions](#extended-collection-checks). The seven fuzz tests run 10,000 cases each. The invariant runs 512 sequences of depth 128. Replay with the same seed, profile and test name. The Python runner uses Cancun rules and checks exact ABI results against the files and a separate set of missing parts. It reports its seed and failing input.

Z3 checks ABI bounds, disjoint copy regions and colour rounding on the original input domains. It requires satisfiable boundary examples and an unsatisfiable negation for each rule. It models arithmetic over integers. It does not prove the compiler, assembly or hash functions correct.

## Contributing

Preserve the original contract and collection files. Investigate mismatches against the [original release](https://github.com/6529-Collections/6529-gradient/tree/ca1ede60dd799bc17c14a4abcdc867fb6914dcb9) or [Ethereum record](VERIFICATION.md) before changing a snapshot. Run formatting only on `test`. Sign off commits with `git commit -s` and include the affected rule and checks in the pull request.

Send [security reports](SECURITY.md#reporting) privately.

### Check the writing

From the repository root, run [6529 Writer 0.10.2](https://github.com/6529-Collections/6529-writer/tree/v0.10.2) with Python 3.10 or later and Git. The install command pins the same release commit as the workflow.

```sh
python -m pip install "git+https://github.com/6529-Collections/6529-writer@c4367d585cea663be630b97356a8654455a3b3ab"
6529-writer check
```

[The pull request workflow](.github/workflows/writing.yml) checks every Markdown file. Strict findings fail the check. Review advisory findings in context and preserve artwork titles exactly. See the [voice assignments](.6529-writer.json). Run `6529-writer guide --voice technical` for the default guide.
