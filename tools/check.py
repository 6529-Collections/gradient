"""Offline checks for the release, art and documentation. Run after forge build."""
import hashlib
import json
import re
from pathlib import Path

SOURCE = "contracts/6529Gradient.sol"
ARTIFACT = "out/6529Gradient.sol/Gradient6529.json"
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


def check_docs(artifact, record):
    pages = [Path("README.md"), *Path("docs").rglob("*.md")]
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
    for fact in [record["address"], f"{read('deployments/collection.json')['block']:,}"]:
        require(fact in intro, "missing README fact: " + fact)


if __name__ == "__main__":
    build, mainnet = read(ARTIFACT), read("deployments/mainnet.json")
    check_build(build, mainnet)
    check_art()
    check_docs(build, mainnet)
    print("Verified source, build, ABI, storage, 302 collection files, links and test map")
