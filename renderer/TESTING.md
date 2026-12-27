# Renderer validation

On December 27, 2026, the [release record](deployments/mainnet.json)
matched Ethereum at block 26,724,616, hash
`0xde062a7be168a70e6e2e53e05da508a36d485b4b6740a53d106c66648c040c02`.
The [renderer runtime](src/GradientRenderer.sol) SHA-256 is
`3db0e0cb2ef5e2ce1876ba9de804bbc3d04da93da9c9e3e6d2d5a901bbf2bf06`.
The [test runtime](src/RenderCompatibilityTest.sol) SHA-256 is
`b37bc22b4edb5faa9b2acfc6e879a099fafff0bbe6a2179b05c8de05f0bf68d4`.

| Check | Recorded result | When |
| --- | --- | --- |
| [Build and replay](verify.py) | Both contracts reproduced, all 101 IDs and 112 pieces matched | PRs and main |
| [Evidence checks](test_release.py) | 11 of 11 successful, including output collisions, duplicate keys, changed blocks and stale ABI or storage | PRs and main |
| [Solidity suites](test) | 25 of 25 successful | PRs and main |
| [Coverage gate](measure.py) | 148/148 lines, 39/39 functions and 19/20 branch outcomes across four source files | PRs and main |
| [Source mutations](mutate.py) | 10/10 detected | PRs and main |
| Deep Foundry | 70,000 fuzz cases and 65,536 invariant calls with zero unexpected reverts | Manual |
| [Py-EVM](independent.py) | 101 images and original documents, 512 recovery steps, two sample retirements and 225/225 mutations detected | Manual |
| [Z3](prove.py) | Three arithmetic properties with nine satisfiable examples | Manual |
| Ethereum comparison | Both deployments, two samples, 112 storage transactions and all original URIs, metadata and images matched | Separate RPC run |

## Reproduce locally

Use Foundry 1.7.1 and Python 3.12. Start at the repository root to build
the original ERC-721 with Solidity 0.8.4. The [renderer project](foundry.toml)
pins 0.8.30 separately. Once both compilers are available, the ordinary
[workflow](../.github/workflows/ci.yml) needs no chain connection or wallet.

```sh
forge build
python tools/check.py
cd renderer
forge fmt --check
forge build --sizes
forge test
python -m unittest discover
python verify.py
python mutate.py
python measure.py
```

The [release checks](release.py) pin creation input, compiler, ABI and
storage layout. A disposable loopback Anvil node recreates the mainnet
deployer address and nonces. It runs both constructors, checks the two
runtime hashes and compares event order, fields, sample metadata and locks.
It installs fixture code for the GIF at the recorded addresses.

Only on this local node, a copy of the original NFT switches to the
reader's URI prefix. A purpose-built test client parses
all 101 URIs and calls the expected methods directly. It checks the display
fields and compares the archive, SVGs and GIF byte for byte. It restores
the recorded prefix and rechecks every ID. The gas budgets per call are
50,000 for a display document, 40,000 for an SVG, 100,000 for one part
and 16,777,216 for the full GIF. This checks the contracts together.
It does not test a third-party resolver or marketplace.

To reproduce the GIF measurement, run `python verify.py` after the builds
above. The replay also sends the same `metadata(50, "image")` call as a
transaction on its disposable Anvil node under Osaka rules. It prints
`gasUsed` from the receipt, including intrinsic gas. The measurement
excludes any cost to copy the result into a calling contract.

## Rules and regression tests

| Behavior | Tests |
| --- | --- |
| [All IDs, exact archive and SVGs](test/Renderer.t.sol) | `testEntireCollection`, `testMetadataAddressPreservesLeadingZeros`, `testFuzzCallerIndependence` |
| [Interfaces, ID range, keys and value](test/Renderer.t.sol) | `testStandardsAndSize`, `testFuzzInterface`, `testRejectsEtherAndUnknownSelectors`, `testFuzzInvalidId`, `testFuzzUnsetKeys`, `testUnsetKeysEvenWhenGifIsAbsent` |
| [Ordered parts and complete return](test/GIF.t.sol) | `testAllParts`, `testFullImage`, `testCanonicalReturnEncoding`, `testFuzzInvalidPart` |
| [Missing or incorrect bytes](test/GIF.t.sol) | `testMissingPartFailsClosed`, `testWrongStopPrefixFailsClosed`, `testWrongFinalByteFailsClosed`, `testSwappedChunksFailClosed`, `testTruncationAndRestoration` |
| [Damage and recovery model](test/RecoveryInvariant.t.sol) | `invariant_onlyOriginalChunksAreReadable` |
| [Test collection documents and addresses](test/Compatibility.t.sol) | `testNeutralDocuments`, `testAddressRulesAndCollectionURI` |
| [Locks and retirement in either order](test/Compatibility.t.sol) | `testFuzzLocked`, `testRetirement`, `testRetireAnimationFirst`, `testFuzzUnknown` |

The [coverage inventory](coverage.json) requires every listed item except
the aggregate digest mismatch at line 153 of [GradientGIF](src/GradientGIF.sol).
A changed part normally fails the earlier code hash check. The independent
campaign alters the expected final digest in a local copy to exercise that
error. Foundry reports source locations and can warn about unmapped anchors
in library code. These numbers do not measure every instruction or path.

The ten source changes each require the named test to pass on the baseline
and fail on the changed copy. A missing test, broken build, timeout or
failed setup stops the check. Every case must score. The separate Python
campaign changes one address byte and one hash byte in separate runs for
each row, then the full digest. All 225 must revert with the expected ABI
error and index where applicable. These scores describe these changes only.

## Extended checks

Run these commands in this directory in a Python virtual environment.
The workflow runs them only on manual dispatch. There is no schedule.

```sh
FOUNDRY_PROFILE=deep forge test --fuzz-seed 6529
forge build --force
python -m pip install --only-binary=:all: -r ../tools/extended.txt
python prove.py
python independent.py --seed 6529
```

For PowerShell use the [profile instructions](../docs/testing.md).
The seven fuzz tests run 10,000 cases each. The invariant runs 512 sequences
of depth 128. Replay with the same seed, profile and test name. The Python
runner uses Cancun rules and checks exact ABI results against the files
and a separate set of missing parts. It reports its seed and failing input.

Z3 checks ABI bounds, disjoint copy regions and colour rounding on the
original input domains. It requires satisfiable boundary examples and an
unsatisfiable negation for each rule. It models arithmetic over integers.
It does not prove the compiler, assembly or hash functions correct.

## Independent network checks

Run `forge build` in the renderer directory first. Both commands below
check the compiled artifacts before making any network calls. To recover
the file without a build, use [recover.py](recover.py).

Set `ETH_RPC_URL` to a trusted Ethereum mainnet endpoint. The release
comparison needs historical state, batch requests and a response of about
5.5 MB. The finality check needs only recent state and small batches.
Both modes issue reads only. Neither changes a URI or starts Anvil.

```sh
python verify.py --mainnet
python verify.py --mainnet-parts
```

The first run checks creation transactions, receipts, code, archive,
display metadata, all artwork and the sample documents against the pinned
block. The [storage check](storage.py) compares all 112 factory inputs and
receipts. The second run independently recovers the GIF at finality.
Use `--mainnet-parts --block 26724616` for a particular block.
A provider error alone says nothing about whether a file is intact.
See [limits and recovery](README.md) and [reporting](../docs/reporting.md).
