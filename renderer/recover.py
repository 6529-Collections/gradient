"""Reconstruct #50 directly from the Ethereum code bodies. No compiler or GIF needed."""
import argparse
from pathlib import Path

from release import HERE, PIN, RECORD, load, read_batch, require, sha


def assemble(codes, manifest):
    require(len(codes) == len(manifest["parts"]) == 112, "GIF inventory")
    payload = bytearray()
    for i, code in enumerate(codes):
        require(code.startswith("0x00"), f"missing STOP at part {i}")
        part = bytes.fromhex(code[4:])
        require(len(part) == (13611 if i == 111 else 24575), f"length at part {i}")
        payload.extend(part)
    require(len(payload) == manifest["size"] and sha(payload) == manifest["sha256"], "GIF digest")
    return bytes(payload)


def recover(block="finalized"):
    require(sha(RECORD.read_bytes()) == PIN, "release record")
    path = HERE / "gradient50.json"
    require(sha(path.read_bytes()) == load(RECORD)["manifestSha256"], "manifest")
    manifest = load(path)
    chain, header = read_batch([("eth_chainId", []), ("eth_getBlockByNumber", [block, False])])
    require(chain == "0x1" and header, "missing Ethereum mainnet block")
    require(block == "finalized" or header["number"] == block, "unexpected block number")
    tag = header["number"]
    codes = []
    for start in range(0, 112, 5):
        addresses = manifest["parts"][start:start+5]
        codes.extend(read_batch([("eth_getCode", [a, tag]) for a in addresses]))
    end, = read_batch([("eth_getBlockByNumber", [tag, False])])
    require(end and end["hash"] == header["hash"], "block hash changed")
    gif = assemble(codes, manifest)
    print(f"Recovered {len(gif)} bytes at Ethereum block {int(tag, 16)} ({header['hash']})")
    return gif


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new GIF path")
    args = parser.parse_args(argv)
    if args.output.exists() or args.output.is_symlink():
        parser.error("output path already exists")
    data = recover()
    with args.output.open("xb") as stream:
        stream.write(data)
    print(sha(data))


if __name__ == "__main__":
    main()
