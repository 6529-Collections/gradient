"""Manual Py-EVM differential run and complete manifest mutation campaign."""
import argparse
from random import Random

from eth.chains.base import MiningChain
from eth.db.atomic import AtomicDB
from eth.exceptions import Revert
from eth.vm.forks.cancun import CancunVM
from eth.vm.message import Message
from eth_abi import encode
from eth_utils import keccak, to_canonical_address

from release import HERE, ROOT, READER, SAMPLE, artifact, creation, load, release, require, sha


class Chain(MiningChain):
    vm_configuration = ((0, CancunVM),)


def selector(signature):
    return keccak(text=signature)[:4]


def exercise(seed):
    record = release()
    state = Chain.from_genesis(AtomicDB(), dict(
        difficulty=0, gas_limit=30_000_000, timestamp=1, base_fee_per_gas=0), {}).get_vm().state
    payer = to_canonical_address(record["deployer"])
    contracts = record["contracts"]
    reader = to_canonical_address(contracts[READER]["address"])
    sample = to_canonical_address(contracts[SAMPLE]["address"])
    context = state.get_transaction_context_class()

    for name, spec in contracts.items():
        address = to_canonical_address(spec["address"])
        code = bytes.fromhex(creation(name, artifact(name), record)[2:])
        message = Message(gas=6_000_000, sender=payer, to=b"", create_address=address,
                          value=0, data=b"", code=code)
        result = state.computation_class.apply_create_message(
            state, message, context(gas_price=0, origin=payer))
        require(result.is_success and sha(state.get_code(address)) == spec["runtimeSha256"],
                f"{name} in Py-EVM")

    rng = Random(seed)

    def call(target, method, params, expected, *, error=False, code=None, sender=None):
        sender = sender or rng.randbytes(20)
        msg = Message(gas=16_777_216, to=target, sender=sender, value=0,
                      data=selector(method) + params,
                      code=state.get_code(target) if code is None else code,
                      is_static=method != "burn(uint256)")
        outcome = state.computation_class.apply_message(
            state, msg, context(gas_price=0, origin=sender))
        label = f"seed={seed} {method} {params[:32].hex()}"
        if error:
            require(outcome.is_error and isinstance(outcome.error, Revert), label + " revert")
        else:
            require(outcome.is_success, label + " success")
        require(outcome.output == expected, label + " ABI result")

    manifest = load(HERE / "gradient50.json")
    gif = (ROOT / "gradient-gif/050.gif").read_bytes()
    chunks = [gif[i:i+24575] for i in range(0, len(gif), 24575)]
    targets = list(map(to_canonical_address, manifest["parts"]))
    require(len(targets) == len(chunks) == 112 and sha(gif) == manifest["sha256"], "fixture")
    table = bytearray()
    for address, part in zip(targets, chunks, strict=True):
        state.set_code(address, b"\0" + part)
        table.extend(address + keccak(b"\0" + part))
    image = "metadata(uint256,string)"
    for token in rng.sample(range(101), 101):
        data = gif if token == 50 else (ROOT / f"gradient-svg/{token:03}.svg").read_bytes()
        call(reader, image, encode(["uint256", "string"], [token, "image"]), encode(["bytes"], [data]))
        raw = (ROOT / f"gradient-json/{token}").read_bytes()
        call(reader, "originalJSON(uint256)", token.to_bytes(32, "big"), encode(["bytes"], [raw]))

    # Change one address or hash at a time in the in-memory reader. The unmodified
    # ledger stays available for the next comparison. Count only the specified revert.
    original = state.get_code(reader)
    require(original.count(table) == 1, "ordered address and code hash table")
    start = original.index(table)
    detected = 0
    for i in rng.sample(range(112), 112):
        arg = i.to_bytes(32, "big")
        expected = encode(["bytes"], [chunks[i]])
        call(reader, "gifChunk(uint256)", arg, expected)
        for column in (0, 20):
            mutant = bytearray(original)
            mutant[start + i * 52 + column] ^= 1
            call(reader, "gifChunk(uint256)", arg, selector("PartUnavailable(uint256)") + arg,
                 error=True, code=bytes(mutant))
            detected += 1

    digest = keccak(gif)
    require(original.count(digest) == 1, "GIF digest")
    bad = original.replace(digest, bytes(32))
    call(reader, image, encode(["uint256", "string"], [50, "image"]),
         selector("ImageMismatch()"), error=True, code=bad)
    require(detected + 1 == 225, "incomplete campaign")
    print("225/225 runtime mutations detected, no survivors")

    # Compare damage and recovery against an independent set of unavailable IDs.
    broken = set()
    for step in range(512):
        i = rng.randrange(112)
        arg = i.to_bytes(32, "big")
        if rng.randrange(2):
            broken.symmetric_difference_update({i})
            state.set_code(targets[i], b"" if i in broken else b"\0" + chunks[i])
        expected = (selector("PartUnavailable(uint256)") + arg if i in broken
                    else encode(["bytes"], [chunks[i]]))
        call(reader, "gifChunk(uint256)", arg, expected, error=i in broken)

    live = {49, 50}
    for i in rng.sample([49, 50], 2):
        arg = i.to_bytes(32, "big")
        call(sample, "burn(uint256)", arg, b"", sender=payer)
        live.remove(i)
        call(sample, "totalSupply()", b"", len(live).to_bytes(32, "big"))
        call(sample, "ownerOf(uint256)", arg, selector("UnknownSample()"), error=True)
        for j in live:
            call(sample, "ownerOf(uint256)", j.to_bytes(32, "big"), encode(["address"], [payer]))
    print(f"Py-EVM seed {seed}: 101 images and documents, 512 recovery steps and both burns")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=6529)
    exercise(parser.parse_args().seed)
