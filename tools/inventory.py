"""Verify the Gradient inventory offline. Run from the repository root."""
import argparse
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path

from check import GATEWAY, GIF, PNGS, SVGS, check_art, read, require

INVENTORY = Path("deployments/gradient-inventory.csv")
ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
CHUNK = 262144


def varint(value):
    result = bytearray()
    while value >= 128:
        result.append(128 | (value & 127))
        value >>= 7
    result.append(value)
    return bytes(result)


def blob(tag, data):
    return varint(tag * 8 + 2) + varint(len(data)) + data


def number(tag, value):
    return varint(tag * 8) + varint(value)


def node(data, links=()):
    # DAG-PB serializes links before data. Tsize includes all descendants.
    payload = b"".join(
        blob(2, blob(1, digest) + blob(2, name.encode()) + number(3, size))
        for name, (digest, size) in links
    ) + blob(1, data)
    return b"\x12\x20" + sha256(payload).digest(), len(payload) + sum(v[1] for _, v in links)


def file_node(data):
    # All four directories fit the classic UnixFS single-level balanced layout.
    if len(data) <= CHUNK:
        return node(number(1, 2) + blob(2, data) + number(3, len(data)))
    chunks = [data[i:i + CHUNK] for i in range(0, len(data), CHUNK)]
    payload = number(1, 2) + number(3, len(data)) + b"".join(number(4, len(c)) for c in chunks)
    return node(payload, [("", file_node(c)) for c in chunks])


def directory_cid(path):
    entries = [(p.name, file_node(p.read_bytes())) for p in sorted(path.iterdir(), key=lambda x: x.name)]
    value = int.from_bytes(node(number(1, 1), entries)[0], "big")
    result = ""
    while value:
        value, digit = divmod(value, 58)
        result = ALPHABET[digit] + result
    return result


def verify_roots():
    roots = {kind: directory_cid(Path("gradient-" + kind))
             for kind in ("json", "image", "svg", "gif")}
    base = read("deployments/collection.json")["baseURI"]
    for kind, url in (("json", base), ("image", PNGS), ("svg", SVGS), ("gif", GIF)):
        prefix = GATEWAY + roots[kind] + "/"
        expected = prefix + "050.gif" if kind == "gif" else prefix
        require(url == expected, f"gradient-{kind} CID mismatch: {roots[kind]}")
    return roots


def inventory(roots):
    stream = StringIO()
    table = csv.writer(stream, lineterminator="\n")
    table.writerow(["id", "title", "metadata", "metadata_ipfs", "image", "image_ipfs",
                    "svg", "svg_ipfs"])
    for token in range(101):
        path = f"gradient-json/{token}"
        meta = read(path)
        row = [token, meta["name"], path, f"ipfs://{roots['json']}/{token}"]
        for field in ("image", "svg"):
            if field not in meta:  # check_art permits only the missing SVG for #50.
                row.extend(["", ""])
                continue
            kind = "gif" if token == 50 else field
            name = meta[field].rsplit("/", 1)[1]
            row.extend([f"gradient-{kind}/{name}", f"ipfs://{roots[kind]}/{name}"])
        table.writerow(row)
    return stream.getvalue().encode("utf-8")


def verify_inventory(write=False):
    check_art()
    roots = verify_roots()
    data = inventory(roots)
    if write:
        INVENTORY.write_bytes(data)
    else:
        require(INVENTORY.read_bytes() == data, f"{INVENTORY} differs from the verified files")
    return roots


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate the CSV after verification")
    for kind, cid in verify_inventory(parser.parse_args().write).items():
        print(f"gradient-{kind}: {cid}")
    print("Verified 101 IDs, 302 files and four IPFS directory CIDs")
