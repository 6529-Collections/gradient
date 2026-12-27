"""Replay locally by default. --mainnet only reads the pinned Ethereum snapshot."""
import argparse
import hashlib
import http.client
import json
import socket
import subprocess
import time
from contextlib import contextmanager
from urllib.parse import urlsplit

from recover import recover
from storage import storage
from release import (HERE, ROOT, READER, SAMPLE, artifact, check_block, check_logs,
                     check_runtime, creation, mainnet_deployments, parse_object, read_batch,
                     release, require, sample_reads, string_result, word)


def dynamic(value):
    return word(len(value)) + value.hex() + "00" * (-len(value) % 32)


@contextmanager
def anvil():
    # Never take a transaction destination or RPC endpoint from the environment.
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    child = subprocess.Popen(
        ["anvil", "--host", "127.0.0.1", "--port", str(port), "--chain-id", "31337",
         "--hardfork", "osaka", "--silent", "--accounts", "1"],
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)

    def rpc(method, *params):
        require(child.poll() is None, "local Anvil stopped")
        body = json.dumps(dict(jsonrpc="2.0", method=method, params=params, id=1))
        conn.request("POST", "/", body, {"Content-Type": "application/json"})
        reply = json.load(conn.getresponse())
        if "error" in reply:
            raise RuntimeError(f"{method}: {reply['error']['message']}")
        return reply["result"]

    try:
        for _ in range(200):
            try:
                require(rpc("eth_chainId") == "0x7a69", "wrong test chain")
                break
            except ConnectionRefusedError:
                conn.close()
                time.sleep(0.05)
        else:
            raise TimeoutError("Anvil did not start")
        yield rpc
    finally:
        conn.close()
        if child.poll() is None:
            child.terminate()
        child.wait(timeout=10)


def gif_code(block):
    """Select local fixtures or strictly read-only Ethereum code at one named block."""
    manifest = json.loads((HERE / "gradient50.json").read_bytes(), object_pairs_hook=parse_object)
    parts = manifest["parts"]
    require(len(parts) == len(set(a.lower() for a in parts)) == 112, "GIF inventory")
    gif = (ROOT / "gradient-gif/050.gif").read_bytes()
    digest = hashlib.sha256(gif).hexdigest()
    require(manifest["name"] == "6529 Gradient #50" and manifest["chainId"] == 1
            and manifest["encoding"] == "raw" and manifest["type"] == "image/gif"
            and manifest["size"] == len(gif) and manifest["sha256"] == digest, "GIF metadata")
    fixture = {a: b"\0" + gif[i * 24575:(i + 1) * 24575] for i, a in enumerate(parts)}
    if block is None:
        return fixture

    require(recover(block) == gif, "recovered GIF differs from archive")
    return fixture


def exercise(rpc, codes, record):
    sender, = rpc("eth_accounts")

    def send(account=sender, gas=15_000_000, **tx):
        txid = rpc("eth_sendTransaction", {**tx, "from": account, "gas": hex(gas)})
        for _ in range(100):
            receipt = rpc("eth_getTransactionReceipt", txid)
            if receipt:
                require(receipt["status"] == "0x1", f"local transaction {txid}")
                return receipt
            time.sleep(0.05)
        raise TimeoutError(txid)

    def deploy(file):
        name = file.stem
        artifact = json.loads(file.read_bytes())
        address = send(data=artifact["bytecode"]["object"])["contractAddress"]
        code = rpc("eth_getCode", address, "latest")
        require(code == artifact["deployedBytecode"]["object"], f"{name} runtime")
        require(0 < (len(code) - 2) // 2 <= 24576, f"{name} runtime size")
        return address

    def read(address, data, gas=1_000_000):
        return string_result(rpc("eth_call", {"to": address, "data": data, "gas": hex(gas)}, "latest"))

    def set_base(prefix):
        send(to=nft, data="0x55f804b3" + word(32) + dynamic(prefix.encode()))

    gif = (ROOT / "gradient-gif/050.gif").read_bytes()
    parts = list(codes)
    for address, code in codes.items():
        rpc("anvil_setCode", address, "0x" + code.hex())

    nft = deploy(ROOT / "out/6529Gradient.sol/Gradient6529.json")
    # Match CREATE addresses and both immutable values without signing or forking.
    payer = record["deployer"].lower()
    rpc("anvil_setBalance", payer, hex(10**18))
    rpc("anvil_setNonce", payer, hex(record["contracts"][READER]["nonce"]))
    rpc("anvil_impersonateAccount", payer)
    for name in (READER, SAMPLE):
        spec = record["contracts"][name]
        receipt = send(payer, data=creation(name, artifact(name), record))
        address = receipt["contractAddress"]
        require(address == spec["address"].lower(), "CREATE address")
        check_runtime(spec, rpc("eth_getCode", address, "latest"))
        check_logs(receipt["logs"], name, record)
    rpc("anvil_stopImpersonatingAccount", payer)
    sample_reads(lambda addr, data: rpc("eth_call", {"to": addr, "data": data}, "latest"), record)
    renderer = record["contracts"][READER]["address"].lower()
    mode = rpc("eth_call", {"to": renderer, "data": "0xdd473fae"}, "latest")
    require(mode == "0x" + b"auto".hex().ljust(64, "0"), "ERC-4804 auto mode")
    prefix = f"web3://{renderer}/tokenJSON/"
    set_base(prefix)
    # Parse the actual URI and JSON rather than substituting the known renderer address.
    for i in range(101):
        uri = read(nft, "0xc87b56dd" + word(i)).decode()
        require(uri == prefix + str(i), f"tokenURI {i}")
        target = urlsplit(uri)
        _, method, token = target.path.split("/")
        require(target.scheme == "web3" and method == "tokenJSON", uri)
        data = read(target.netloc, "0x8f7bb179" + word(int(token)), 50_000)
        doc = json.loads(data, object_pairs_hook=parse_object)
        original = (ROOT / f"gradient-json/{i}").read_bytes()
        require(read(renderer, "0xa9bd863b" + word(i)) == original, f"originalJSON {i}")
        source = doc.pop("metadata_contract")
        require(source.lower() == renderer, f"metadata_contract {i}")
        mime = "image/gif" if i == 50 else "image/svg+xml"
        require(doc == {**json.loads(original), "image": "onchain:" + mime}, f"metadata {i}")
        # ERC-8048 metadata(uint256,string), with the top-level field as the key.
        call = "0xdf670be1" + word(i) + word(64) + dynamic(b"image")
        image = read(source, call, 16_777_216 if i == 50 else 40_000)
        expected = gif if i == 50 else (ROOT / f"gradient-svg/{i:03}.svg").read_bytes()
        require(image == expected, f"media {i}")
        if i == 50:
            # Local Anvil only. A receipt measures actual gas, including intrinsic gas.
            receipt = send(to=source, data=call, gas=16_777_216)
            print(f'GIF metadata(50, "image") used {int(receipt["gasUsed"], 16):,} gas')

    for i, address in enumerate(parts):
        result = rpc("eth_call", {"to": renderer, "data": "0x17d7e9f5" + word(i)}, "latest")
        require(result == "0x" + word(int(address, 16)), f"part address {i}")
        chunk = read(renderer, "0x63c17355" + word(i), 100_000)
        require(chunk == gif[i * 24575:(i + 1) * 24575], f"part bytes {i}")

    base = json.loads((ROOT / "deployments/collection.json").read_bytes())["baseURI"]
    set_base(base)
    for i in range(101):
        require(read(nft, "0xc87b56dd" + word(i)).decode() == base + str(i), f"restore {i}")
    print("Verified 101 token URIs, metadata and original files, 112 GIF parts and base URI restoration")


def mainnet(record):
    snap = record["verification"]
    tag = hex(snap["block"])
    storage(gif_code(tag), record["deployer"])
    mainnet_deployments(record, tag)

    def call(address, data):
        return ("eth_call", [{"to": address, "data": data, "gas": hex(16_777_216)}, tag])

    sample_reads(lambda addr, data: read_batch([call(addr, data)])[0], record)
    renderer = record["contracts"][READER]["address"].lower()
    nft = json.loads((ROOT / "deployments/mainnet.json").read_bytes())["address"]
    base = json.loads((ROOT / "deployments/collection.json").read_bytes())["baseURI"]
    for start in range(0, 101, 4):
        ids = range(start, min(start + 4, 101))
        calls = []
        for i in ids:
            calls.extend([call(nft, "0xc87b56dd" + word(i)), call(renderer, "0xa9bd863b" + word(i)),
                          call(renderer, "0x8f7bb179" + word(i)),
                          call(renderer, "0xdf670be1" + word(i) + word(64) + dynamic(b"image"))])
        results = iter(map(string_result, read_batch(calls)))
        for i in ids:
            uri, original, raw, image = (next(results) for _ in range(4))
            require(uri.decode() == base + str(i), f"live URI {i}")
            require(original == (ROOT / f"gradient-json/{i}").read_bytes(), f"archive {i}")
            expected = json.loads(original)
            expected.update(metadata_contract=renderer,
                            image="onchain:image/gif" if i == 50 else "onchain:image/svg+xml")
            require(json.loads(raw, object_pairs_hook=parse_object) == expected, f"display {i}")
            path = "gradient-gif/050.gif" if i == 50 else f"gradient-svg/{i:03}.svg"
            require(image == (ROOT / path).read_bytes(), f"image {i}")
    header, = read_batch([("eth_getBlockByNumber", [tag, False])])
    check_block(header, snap["block"], snap["hash"], snap["timestamp"])
    print("Ethereum matched both deployments, both samples and all 101 URI and artwork records")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--mainnet", action="store_true", help="check the pinned Ethereum record")
    mode.add_argument("--mainnet-parts", action="store_true",
                        help="use ETH_RPC_URL to compare the GIF contracts at finality")
    parser.add_argument("--block", type=int, help="check a specific block instead of finality")
    args = parser.parse_args()
    if args.block is not None and (not args.mainnet_parts or args.block < 0):
        parser.error("--block needs --mainnet-parts and a nonnegative height")
    record = release()
    if args.mainnet:
        mainnet(record)
    elif args.mainnet_parts:
        gif_code("finalized" if args.block is None else hex(args.block))
    else:
        codes = gif_code(None)
        storage(codes)
        with anvil() as local:
            exercise(local, codes, record)
