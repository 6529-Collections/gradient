"""Manual, deterministic source mutations of the archived Gradient contract."""
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from check import SOURCE, digest, read, require

INVENTORY = Path("tools/mutants.json")
SEED = "6529"
# Require a failure in a named test of the changed behavior, even if others also fail.
WITNESSES = {
    "test_GenesisAndLogs": {51, 608, 801, 802, 804},
    "test_TransferAndRenounceAdministration": {77, 87, 991, 996},
    "test_OperatorScopeAndRevocation": {667, 677, 864, 865},
    "test_AllDecimalSuffixesAndReset": {744},
    "testFuzz_BurnAndEvents": {825, 826, 828},
    "testFuzz_TransferAndEvents": {851, 852, 853, 855},
}


def generate(source):
    """Mutate one occurrence per run. Keep each original line in the review inventory."""
    require(digest(source) == read("deployments/mainnet.json")["sourceSha256"], "release")
    changes = []
    for number, line in enumerate(source.decode().splitlines(), 1):
        code = line.strip()

        def add(operator, replacement):
            require(code != replacement, code)
            changes.append(dict(id=f"{number}-{operator}", before=code, after=replacement))

        event = re.fullmatch(r"emit (\w+)\((.*)\);", code)
        if event:
            args = event[2].split(", ")
            add("omit-log", "")
            args[0], args[1] = args[1], args[0]
            add("swap-addresses", f"emit {event[1]}({', '.join(args)});")
        if re.fullmatch(r"_balances\[\w+\] [+-]= 1;", code):
            for step in (0, 2):
                add(f"balance-{step}", code.replace("= 1;", f"= {step};"))
        if re.search(r"_(owners|tokenApprovals|tokenData)\[tokenId\]", code):
            add("next-id", code.replace("[tokenId]", "[tokenId + 1]"))
    return changes


def results(data, status, expected):
    records = {}
    for suite, report in data.items():
        for name, case in report["test_results"].items():
            test = name.split("(")[0]
            require(test.startswith("test") and test not in records, f"{suite}: {test}")
            require(case["status"] in ("Success", "Failure"), f"{test}: skipped")
            records[test] = case
    require(records and set(records) == expected, "test inventory")
    failed = sorted(t for t, case in records.items() if case["status"] == "Failure")
    require(status == int(bool(failed)), "inconsistent forge status")
    for test in failed:
        reason = records[test]["reason"]
        require(reason and not re.search(
            r"setUp|out.?of.?gas|stack overflow|cheatcode failed|failed to run|timeout|"
            r"too many .*reject|failed to (read|write)|internal error", reason, re.I),
            f"unexpected failure: {test} {reason}")
    return failed


def run(root, tests, pattern="^test"):
    proc = subprocess.run(
        ["forge", "test", "--json", "--match-test", pattern, "--fuzz-seed", SEED],
        cwd=root, env=dict(os.environ, FOUNDRY_PROFILE="lite"), timeout=120,
        capture_output=True, stdin=subprocess.DEVNULL, check=False)
    if proc.returncode not in (0, 1):
        raise RuntimeError(f"forge exit {proc.returncode}")
    return results(json.loads(proc.stdout), proc.returncode, tests)


def main():
    original = Path(SOURCE).read_bytes()
    inventory = generate(original)
    require(inventory and inventory == read(INVENTORY), "changed mutation inventory")
    tests = {name for file in Path("test").glob("*.t.sol")
             for name in re.findall(r"function (test\w+)\(", file.read_text(encoding="utf8"))}
    survivors = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        shutil.copy("foundry.toml", root)
        for folder in ("contracts", "test"):
            shutil.copytree(folder, root / folder)
        require(not run(root, tests), "unmodified baseline failed")
        genesis = {"test_GenesisAndLogs"}
        require(not run(root, genesis, "^test_GenesisAndLogs"), "creation baseline")
        print(f"Baseline: {len(tests)} tests passed", flush=True)
        for row in inventory:
            lines = original.splitlines(keepends=True)
            index = int(row["id"].split("-")[0]) - 1
            lines[index] = lines[index].replace(row["before"].encode(), row["after"].encode())
            (root / SOURCE).write_bytes(b"".join(lines))
            # A shifted mint collides with the next ID. Exercise construction directly
            # so a failed test setup cannot count as a detection.
            if row["id"] == "802-next-id":
                failures = run(root, genesis, "^test_GenesisAndLogs")
            else:
                failures = run(root, tests)
            print(row["id"], failures or "survived", flush=True)
            witness, = [test for test, numbers in WITNESSES.items() if index + 1 in numbers]
            if witness not in failures:
                survivors.append(row["id"])
    print(f"{len(inventory)-len(survivors)}/{len(inventory)} detected. Survivors: {survivors}")
    require(not survivors, "mutation regression")


if __name__ == "__main__":
    main()
