"""Offline checks for the release, art and documentation. Run after forge build."""
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

SOURCE = "contracts/6529Gradient.sol"
ARTIFACT = "out/6529Gradient.sol/Gradient6529.json"
PUBLICATION_END = 13373107
GATEWAY = "https://6529.mypinata.cloud/ipfs/"
PNGS = GATEWAY + "QmU2W7HPGBo1sKdUdvpUBoCbPSeCLtcPTv1ykSMPVrDDJJ/"
SVGS = GATEWAY + "QmZi7smg9R38VuRmqXzSzPjWS5QBs4hC6nkVvm4S37i936/"
GIF = GATEWAY + "QmSfknBD83WJZKM8eywGU3h8Y8VqpKLpTxJqCQVCQCMgxa/050.gif"


def read(path):
    return json.loads(Path(path).read_bytes())


def require(condition, label):
    if not condition:
        raise ValueError(label)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def abi_entries(abi):
    # Forge groups events separately. Preserve input/output order within each entry.
    return sorted(json.dumps(entry, sort_keys=True) for entry in abi)


def check_build(artifact, record):
    require(record["chainId"] == "1", "chain ID")
    require(digest(Path(SOURCE).read_bytes()) == record["sourceSha256"], "source bytes")
    metadata = artifact["metadata"]
    spec = record["compilation"]
    require(metadata["compiler"]["version"] == spec["compilerVersion"], "compiler")
    require(metadata["sources"][SOURCE]["keccak256"] == record["sourceKeccak256"], "source hash")
    settings = dict(metadata["settings"])
    require(settings.pop("compilationTarget") == {SOURCE: "Gradient6529"}, "target")
    require(settings == spec["compilerSettings"], "compiler settings")
    for key, name in [("bytecode", "creation"), ("deployedBytecode", "runtime")]:
        code = bytes.fromhex(artifact[key]["object"].removeprefix("0x"))
        require({"sha256": digest(code), "bytes": len(code)} == record[name], name + " bytecode")
    require(abi_entries(artifact["abi"]) == abi_entries(read("abi/Gradient6529.json")), "ABI")
    require(artifact["storageLayout"] == read("abi/storage.json"), "storage layout")


def check_art():
    expected = set()
    for i in range(101):
        name = f"gradient-json/{i}"
        meta = read(name)
        expected.add(name)
        require(meta["name"] == f"6529 Gradient #{i}", name)
        moving = "Moving: Yes" if i == 50 else "Moving: No"
        require(moving in [a["value"] for a in meta["attributes"]], name)
        if i == 50:
            require(meta["image"] == GIF and "svg" not in meta, name)
            expected.add("gradient-gif/050.gif")
        else:
            require(meta["image"] == PNGS + f"{i:03d}.png", name)
            require(meta["svg"] == SVGS + f"{i:03d}.svg", name)
            expected.update([f"gradient-image/{i:03d}.png", f"gradient-svg/{i:03d}.svg"])
    actual = {p.as_posix() for p in Path(".").glob("gradient-*/*") if p.is_file()}
    require(actual == expected, f"collection inventory: {actual ^ expected}")
    manifests = read("deployments/art.json")
    require(set(manifests) == expected, "art manifest paths")
    for path in expected:
        require(digest(Path(path).read_bytes()) == manifests[path], path)


def publication_rows():
    with Path("deployments/publication.csv").open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def check_history(records, deployment, snapshot):
    """Reconstruct the last base URI and administrator and count per-ID writes."""
    ids = Counter()
    owners, prefixes, hashes = [], [], set()
    previous = (int(deployment["blockNumber"]), int(deployment["transactionIndex"]))
    for row in records:
        position = int(row["block"]), int(row["index"])
        require(previous < position and position[0] <= PUBLICATION_END, "transaction order")
        previous = position
        require(row["hash"] not in hashes, "duplicate transaction")
        hashes.add(row["hash"])
        value = row["value"]
        if row["method"] == "transferOwnership":
            owners.append(value)
        elif row["method"] == "setBaseURI":
            prefixes.append(value)
        else:
            require(row["method"] == "setTokenData", "unknown method")
            ids[int(value)] += 1
    expected = Counter(i for i in range(101) if i != 50)
    expected.update([17, 18, 80])
    require(ids == expected, "SVG publication counts")
    require(len(owners) == 3 and owners[0] == snapshot["initialRecipient"].lower()
            and owners[-1] == snapshot["owner"].lower(), "administration history")
    require(len(prefixes) == 2 and prefixes[0] != prefixes[1]
            and prefixes[-1] == snapshot["baseURI"], "base URI history")
    # Pin the ordered fields verified against the explorer, including each hash and UTC time.
    require(digest(json.dumps(records, sort_keys=True).encode()) ==
            "b122dac2f93d36388256e407ecebc1fb2873016972fb18b21435b4deb49709c6",
            "publication record changed")


def check_collection(snapshot, record):
    check_history(publication_rows(), record["deployment"], snapshot)
    counts = snapshot["supply"]
    require(counts["issued"] == counts["outstanding"] == 101 and counts["burned"] == 0
            and 0 < counts["holderAddresses"] <= counts["outstanding"], "collection supply")
    doc = Path("docs/collection.md").read_text(encoding="utf8")
    covered = []
    for group in snapshot["groups"]:
        first, last = group["first"], group["last"]
        ids = range(first, last + 1)
        label = str(first) if first == last else f"{first}–{last}"
        line = (f"| {label} | {len(ids)} | {group['background']} | "
                f"{group['image']} | {group['tokenData']} |")
        require(line in doc, "catalogue row: " + label)
        for i in ids:
            meta = read(f"gradient-json/{i}")
            traits = {attr["value"] for attr in meta["attributes"]}
            require("Background: " + group["background"] in traits, f"background {i}")
            require(meta["image"].endswith("." + group["image"].lower()), f"image {i}")
            require(group["tokenData"] == ("SVG" if "svg" in meta else "Empty"), f"data {i}")
        covered.extend(ids)
    require(covered == list(range(101)), "catalogue ranges")
    for fact in [snapshot["timestamp"], f"{snapshot['block']:,}", f"{PUBLICATION_END:,}",
                 f"{counts['holderAddresses']} holder addresses", record["deployment"]["timestamp"]]:
        require(fact in doc, "catalogue fact: " + fact)


def check_docs(artifact, record):
    pages = [Path("README.md"), *Path("docs").rglob("*.md"), *Path("renderer").glob("*.md")]
    for page in pages:
        for link in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf8")):
            if not link.startswith("https://"):
                require((page.parent / link).exists(), f"{page}: {link}")
    spec = Path("docs/contract.md").read_text(encoding="utf8")
    tests = "\n".join(p.read_text(encoding="utf8") for p in Path("test").glob("*.t.sol"))
    functions = set(re.findall(r"function ((?:test|invariant_)\w+)\(", tests))
    cited = set(re.findall(r"`((?:test|invariant_)\w+)`", spec))
    require(cited == functions, f"test map: {cited ^ functions}")
    verification = Path("docs/verification.md").read_text(encoding="utf8")
    for fact in [record["sourceSha256"], record["runtime"]["sha256"],
                 record["creation"]["sha256"], record["deployment"]["transactionHash"],
                 record["compilation"]["compilerVersion"]]:
        require(fact in verification, "verification record: " + fact)
    for method in artifact["methodIdentifiers"]:
        require(f"`{method}`" in spec, f"undocumented method: {method}")
    intro = Path("README.md").read_text(encoding="utf8")
    snap = read("deployments/collection.json")
    for fact in [record["address"], f"{snap['block']:,}",
                 f"{snap['supply']['holderAddresses']} holder addresses",
                 f"{snap['supply']['outstanding']} remained outstanding"]:
        require(fact in intro, "missing README fact: " + fact)


if __name__ == "__main__":
    from distribution import check_distribution

    # These are the original dated records. Later observations belong in separate files.
    for name, expected in {
        "collection": "d2ccaf0e89d89bfcb3090ab54e4cd3a09b211609b0d51621005f0dbc690aa114",
        "mainnet": "4468a50d28734398aaf3cd6b33d5af6e415917912317e1f2598ce74d9cc06b9e",
    }.items():
        require(digest(Path(f"deployments/{name}.json").read_bytes()) == expected,
                f"historical record changed: {name}")

    build, mainnet = read(ARTIFACT), read("deployments/mainnet.json")
    check_build(build, mainnet)
    check_art()
    check_collection(read("deployments/collection.json"), mainnet)
    check_distribution()
    check_docs(build, mainnet)
    print("Verified source, build, ABI, storage, publication history, 302 collection files, "
          "537 transfers, 81 sale prices, links and test map")
