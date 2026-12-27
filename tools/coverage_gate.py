"""Gate every reachable item in the 0.8.4 release's Foundry LCOV report."""
import os
import re
import subprocess
import tempfile
from pathlib import Path

from check import SOURCE, read, require

# Context._msgData, unused Address operations, hex helpers, overridden ERC721._baseURI.
UNUSED = ((21, 24), (144, 279), (319, 345), (643, 645))
# Rejected receiver, zero recipient and duplicate mint during the fixed EOA issuance.
MINT_FAILURES = {(780, 0), (796, 0), (797, 0)}
EXPECTED = {"lines": (203, 147), "functions": (54, 40), "branches": (68, 46)}


def parse(text, source=SOURCE):
    records = text.replace("\\", "/").split("end_of_record")
    require(not records[-1].strip(), "truncated report")
    sections = [s for s in records[:-1]
                if f"SF:{source}" in s.splitlines()]
    require(len(sections) == 1, "missing or duplicate release coverage")
    rows = sections[0].strip().splitlines()
    require(sum(line.startswith("SF:") for line in rows) == 1, "malformed source record")
    defs, calls, lines, branches, summaries = {}, {}, {}, {}, {}

    def store(table, key, value):
        require(key not in table, f"duplicate coverage item {key}")
        require(re.fullmatch(r"\d+", value), f"invalid coverage count {value}")
        table[key] = int(value)

    for row in rows:
        kind, data = row.split(":", 1)
        if kind == "DA":
            line, hits = data.split(",")
            store(lines, int(line), hits)
        elif kind == "FN":
            line, name = data.split(",")
            store(defs, name, line)
        elif kind == "FNDA":
            hits, name = data.split(",")
            store(calls, name, hits)
        elif kind == "BRDA":
            line, block, side, hits = data.split(",")
            require(block.isdecimal(), "invalid branch block")
            store(branches, (int(line), int(side)), "0" if hits == "-" else hits)
        elif kind not in ("TN", "SF"):
            store(summaries, kind, data)
    require(defs.keys() == calls.keys(), "function records")
    functions = {(line, name): calls[name] for name, line in defs.items()}
    items = dict(lines=lines, functions=functions, branches=branches)
    for key, prefix in (("lines", "L"), ("functions", "FN"), ("branches", "BR")):
        counts = items[key]
        require(summaries.get(prefix + "F") == len(counts)
                and summaries.get(prefix + "H") == sum(n > 0 for n in counts.values()),
                f"inconsistent {key} totals")
    return items


def check(items):
    layout = {kind: [k if isinstance(k, int) else list(k) for k in sorted(table)]
              for kind, table in items.items()}
    require(layout == read("tools/coverage.json"),
            "release coverage inventory changed")
    for kind, (total, floor) in EXPECTED.items():
        required = {}
        for key, hits in items[kind].items():
            line = key if kind == "lines" else key[0]
            if any(low <= line <= high for low, high in UNUSED):
                continue
            if kind == "branches" and key in MINT_FAILURES:
                continue
            required[key] = hits
        require(len(items[kind]) == total and len(required) == floor, kind + " denominator")
        missed = [key for key, hits in required.items() if not hits]
        require(not missed, f"missed {kind}: {missed}")
        print(f"{kind}: {floor}/{floor} required ({total} total)")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "lcov.info"
        subprocess.run(["forge", "coverage", "--report", "summary", "--report", "lcov",
                        "--report-file", str(report)], check=True, stdin=subprocess.DEVNULL,
                       timeout=180, env=dict(os.environ, FOUNDRY_PROFILE="lite"))
        check(parse(report.read_text(encoding="utf8")))
