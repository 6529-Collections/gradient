"""Check one fresh report against the four files in the deployed build."""
import os
import subprocess
import tempfile
from pathlib import Path

from release import HERE, load, require
from coverage_gate import parse

# A restored original passes all 112 code hashes and the final file check.
# The manual campaign tests a mismatched aggregate digest in a local copy.
DIGEST = ("src/GradientGIF.sol", "branches", (153, 0))


def check(text):
    expected = load(HERE / "coverage.json")
    sources = {p.relative_to(HERE).as_posix() for p in (HERE / "src").glob("*.sol")}
    require(set(expected) == sources, "source coverage scope")
    for source, inventory in expected.items():
        items = parse(text, source)
        require(set(inventory) == set(items), f"metrics {source}")
        for kind, table in items.items():
            keys = [k if isinstance(k, int) else list(k) for k in sorted(table)]
            require(keys and keys == inventory[kind], f"{source} {kind} inventory")
            missing = [k for k, n in table.items() if not n and (source, kind, k) != DIGEST]
            require(not missing, f"{source} missed {kind} {missing}")
        print(source, " ".join(f"{k} {sum(n > 0 for n in v.values())}/{len(v)}"
                              for k, v in items.items()))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "lcov.info"
        subprocess.run(["forge", "coverage", "--report", "summary", "--report", "lcov",
                        "--report-file", str(report)], cwd=HERE, stdin=subprocess.DEVNULL,
                       env=dict(os.environ, FOUNDRY_PROFILE="lite"), check=True, timeout=180)
        check(report.read_text(encoding="utf8"))
