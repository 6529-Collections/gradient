"""Release inputs and receipt checks shared by local replay and Ethereum reads."""
import base64
import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "tools"))
from mainnet import TRANSFER, read_batch, require, string_result

RECORD = HERE / "deployments/mainnet.json"
PIN = "27dfb8c94f2847f9772e8c37b10c7867bc773a246a43c9b387b735f25f80a3c6"
READER = "GradientRenderer"
SAMPLE = "RenderCompatibilityTest"
LOCKED = "0x032bc66be43dbccb7487781d168eb7bda224628a3b2c3388bdf69b532a3a1611"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def word(number):
    return f"{number:064x}"


def parse_object(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def load(file):
    return json.loads(file.read_bytes(), object_pairs_hook=parse_object)


def artifact(name):
    return load(HERE / f"out/{name}.sol/{name}.json")


def creation(name, build, record):
    spec = record["contracts"][name]
    compiler = record["compiler"]
    metadata = build["metadata"]
    settings = metadata["settings"]
    require(metadata["compiler"]["version"] == compiler["version"]
            and settings["compilationTarget"] == {f"src/{name}.sol": name}
            and settings["evmVersion"] == compiler["evmVersion"]
            and settings["optimizer"] == compiler["optimizer"]
            and settings["metadata"]["bytecodeHash"] == compiler["bytecodeHash"], "compiler")
    require(build["abi"] == load(HERE / f"deployments/{name}.abi.json"), f"{name} ABI")
    layout = build["storageLayout"]
    fields = [{k: v for k, v in row.items() if k != "astId"} for row in layout["storage"]]
    require(dict(layout, storage=fields) == spec["storageLayout"], f"{name} layout")
    args = "".join(word(int(addr, 16)) for addr in spec["constructorArguments"])
    code = build["bytecode"]["object"] + args
    require(sha(bytes.fromhex(code[2:])) == spec["creationInputSha256"], f"{name} creation")
    return code


def release():
    require(sha(RECORD.read_bytes()) == PIN, "release record")
    record = load(RECORD)
    require(record["chainId"] == 1 and set(record["contracts"]) == {READER, SAMPLE}, "release")
    require(sum(int(c["feeWei"]) for c in record["contracts"].values())
            == int(record["combinedFeeWei"]), "fees")
    require(sha((HERE / "gradient50.json").read_bytes()) == record["manifestSha256"], "manifest")
    for file, digest in record["sources"].items():
        require(sha((HERE / file).read_bytes()) == digest, file)
    for name in record["contracts"]:
        creation(name, artifact(name), record)
    return record


def check_runtime(spec, code):
    data = bytes.fromhex(code.removeprefix("0x"))
    require(0 < len(data) == spec["runtimeBytes"] <= 24576
            and sha(data) == spec["runtimeSha256"], "runtime")


def check_logs(logs, name, record):
    expected = []
    if name == SAMPLE:
        holder = "0x" + word(int(record["deployer"], 16))
        for token in (49, 50):
            expected.extend([([TRANSFER, "0x" + word(0), holder, "0x" + word(token)], "0x"),
                             ([LOCKED], "0x" + word(token))])
    require([(log["topics"], log["data"]) for log in logs] == expected, "mint/lock logs")
    address = record["contracts"][name]["address"].lower()
    require(all(log["address"].lower() == address for log in logs), "event emitter")


def check_block(header, height, digest, timestamp):
    require(header and int(header["number"], 16) == height and header["hash"] == digest
            and datetime.fromtimestamp(int(header["timestamp"], 16), UTC).isoformat() == timestamp,
            f"Ethereum block {height}")


def mainnet_deployments(record, tag):
    for name, spec in record["contracts"].items():
        txid = spec["transaction"]
        header, tx, receipt, code = read_batch([
            ("eth_getBlockByNumber", [hex(spec["block"]), False]),
            ("eth_getTransactionByHash", [txid]), ("eth_getTransactionReceipt", [txid]),
            ("eth_getCode", [spec["address"], tag])])
        check_block(header, spec["block"], spec["blockHash"], spec["timestamp"])
        require(tx["hash"] == receipt["transactionHash"] == txid
                and tx["blockHash"] == receipt["blockHash"] == spec["blockHash"]
                and tx["from"].lower() == record["deployer"].lower() and tx["to"] is None
                and int(tx["nonce"], 16) == spec["nonce"] and int(tx["value"], 16) == 0
                and tx["input"] == creation(name, artifact(name), record), "deployment")
        require(receipt["status"] == "0x1" and receipt["contractAddress"].lower()
                == spec["address"].lower() and int(receipt["gasUsed"], 16) == spec["gasUsed"]
                and int(receipt["effectiveGasPrice"], 16) == spec["effectiveGasPriceWei"]
                and spec["gasUsed"] * spec["effectiveGasPriceWei"] == int(spec["feeWei"]), "receipt")
        check_logs(receipt["logs"], name, record)
        check_runtime(spec, code)


def sample_reads(read, record):
    """Read the two neutral documents at issuance, including the ERC-5192 locks."""
    address = record["contracts"][SAMPLE]["address"].lower()
    renderer = record["contracts"][READER]["address"].lower()
    data = string_result(read(address, "0xe8a3d485")).decode()
    prefix = "data:application/json;base64,"
    require(data.startswith(prefix), "collection URI")
    doc = json.loads(base64.b64decode(data[len(prefix):], validate=True), object_pairs_hook=parse_object)
    require(doc == {"name": "Render Compatibility Test",
                    "description": "Two nontransferable display tests. No collectible value."},
            "collection metadata")
    require(read(address, "0x18160ddd") == "0x" + word(2), "sample supply")
    for i in (49, 50):
        uri = string_result(read(address, "0xc87b56dd" + word(i))).decode()
        require(uri == f"web3://{address}/tokenJSON/{i}", f"sample URI {i}")
        require(read(address, "0xb45a3c0e" + word(i)) == "0x" + word(1), "lock")
        require(read(address, "0x6352211e" + word(i)) == "0x" + word(int(record["deployer"], 16)),
                "sample holder")
        doc = json.loads(string_result(read(address, "0x8f7bb179" + word(i))),
                         object_pairs_hook=parse_object)
        require(doc == dict(name="Static Display Test" if i == 49 else "Animated Display Test",
                            description="Nontransferable rendering test only. No collectible value.",
                            metadata_contract=renderer,
                            image="onchain:image/svg+xml" if i == 49 else "onchain:image/gif"),
                f"sample metadata {i}")
