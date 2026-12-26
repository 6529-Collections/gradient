"""Prove the suite detects selected changes to collection behavior in a disposable copy."""
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from check import SOURCE

CASES = [
    ("i < 101;", "i < 100;", "test_GenesisAndLogs"),
    ('"6529G"', '"6529"', "test_IdentityAndInterfaces"),
    ("tokenId.toString()", "(tokenId + 1).toString()", "test_AllDecimalSuffixesAndReset"),
    ("_baseURIextended = baseURI;", "delete _baseURIextended;", "test_AllDecimalSuffixesAndReset"),
    ("return _tokenData[tokenId];", 'return "";', "test_TransferAndRenounceAdministration"),
    ("_balances[from] -= 1;", "_balances[from] -= 0;", "test_SelfTransferClearsApproval"),
    ("_balances[owner] -= 1;", "_balances[owner] -= 0;", "testFuzz_BurnAndEvents"),
    ("emit Transfer(owner, address(0), tokenId);",
     "emit Transfer(owner, address(0), tokenId + 1);", "testFuzz_BurnAndEvents"),
]


def run(root, test, expected):
    result = subprocess.run(
        ["forge", "test", "--json", "--match-test", "^" + test + r"\("],
        cwd=root, env=dict(os.environ, FOUNDRY_PROFILE="lite"), timeout=120,
        capture_output=True, stdin=subprocess.DEVNULL, check=False,
    )
    if result.returncode != (1 if expected == "Failure" else 0):
        raise RuntimeError(f"Unexpected exit for {test}: {result.returncode}")
    outcomes = [case["status"] for suite in json.loads(result.stdout).values()
                for case in suite["test_results"].values()]
    if outcomes != [expected]:
        raise RuntimeError(f"{test}: expected {expected}, got {outcomes}")


def main():
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        shutil.copy("foundry.toml", root)
        for folder in ("contracts", "test"):
            shutil.copytree(folder, root / folder)
        source = (root / SOURCE).read_bytes()
        for test in sorted({case[2] for case in CASES}):
            run(root, test, "Success")
        for old, new, test in CASES:
            if source.count(old.encode()) != 1:
                raise ValueError(f"Expected one match for {old}")
            (root / SOURCE).write_bytes(source.replace(old.encode(), new.encode()))
            run(root, test, "Failure")
            print(f"{test} detected change to {old}")


if __name__ == "__main__":
    main()
