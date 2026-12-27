"""Independent Python ledger against the release bytes on an in-memory Py-EVM."""
import argparse
from collections import Counter
from random import Random

from eth.chains.base import MiningChain
from eth.db.atomic import AtomicDB
from eth.exceptions import Revert
from eth.vm.forks.london import LondonVM
from eth.vm.message import Message
from eth_abi import encode
from eth_utils import keccak, to_canonical_address

from check import ARTIFACT, check_build, read, require

ZERO = bytes(20)
FIRST = to_canonical_address("0xfD22004806A6846EA67ad883356be810F0428793")
ACTORS = [FIRST] + [bytes([i]) * 20 for i in range(1, 5)]
RECORD = read("deployments/mainnet.json")
TARGET = to_canonical_address(RECORD["address"])
ADMIN = to_canonical_address(RECORD["deployment"]["deployer"])
BUILD = read(ARTIFACT)


class LocalChain(MiningChain):
    vm_configuration = ((0, LondonVM),)


def deploy():
    state = LocalChain.from_genesis(AtomicDB(), dict(
        difficulty=1, gas_limit=30_000_000, timestamp=1, base_fee_per_gas=0), {}).get_vm().state
    code = bytes.fromhex(BUILD["bytecode"]["object"][2:])
    message = Message(gas=25_000_000, sender=ADMIN, to=b"", create_address=TARGET,
                      value=0, data=b"", code=code)
    ctx = state.get_transaction_context_class()(gas_price=0, origin=ADMIN)
    result = state.computation_class.apply_create_message(state, message, ctx)
    require(result.is_success and len(result.get_log_entries()) == 102, "creation")
    require("0x" + state.get_code(TARGET).hex() == BUILD["deployedBytecode"]["object"], "runtime")
    return state


def exercise(seed, steps):
    rng = Random(seed)
    state = deploy()
    holders = [FIRST] * 101
    approvals = [ZERO] * 101
    operators = set()
    counts = Counter()
    step = -1

    def call(signature, *args, sender=ADMIN, returns=b"", error=None):
        selector = keccak(text=signature)[:4]
        payload = selector + encode(signature.split("(")[1][:-1].split(","), args)
        msg = Message(gas=2_000_000, to=TARGET, sender=sender, value=0, data=payload,
                      code=state.get_code(TARGET), is_static=returns != b"")
        ctx = state.get_transaction_context_class()(gas_price=0, origin=sender)
        result = state.computation_class.apply_message(state, msg, ctx)
        label = f"seed={seed} step={step} {signature} {args}"
        if error is not None:
            require(result.is_error and isinstance(result.error, Revert), label)
            returns = bytes.fromhex("08c379a0") + encode(["string"], [error])
        else:
            require(result.is_success, label)
        require(result.output == returns, label)
        return result.output

    def token(i):
        if holders[i] == ZERO:
            call("ownerOf(uint256)", i, error="ERC721: owner query for nonexistent token")
            call("getApproved(uint256)", i, error="ERC721: approved query for nonexistent token")
        else:
            call("ownerOf(uint256)", i, returns=encode(["address"], [holders[i]]))
            call("getApproved(uint256)", i, returns=encode(["address"], [approvals[i]]))

    def census():
        for i in range(101):
            token(i)
        for owner in ACTORS:
            for operator in ACTORS:
                call("isApprovedForAll(address,address)", owner, operator,
                     returns=encode(["bool"], [(owner, operator) in operators]))

    census()
    for step in range(steps):
        live = [i for i in range(101) if holders[i] != ZERO]
        require(live, f"no IDs left at seed={seed} step={step}")
        approved = [i for i in live if approvals[i] != ZERO]
        i = rng.choice(approved if approved and rng.randrange(2) else live)
        owner = holders[i]
        peer = rng.choice([a for a in ACTORS if a != owner])
        allowed = [a for a in ACTORS if a in (owner, approvals[i]) or (owner, a) in operators]
        sender = rng.choice(allowed)
        action = rng.choice(["approve", "operator", "move", "safe", "self", "burn", "move"])
        if action == "operator":
            enabled = (owner, peer) not in operators
            call("setApprovalForAll(address,bool)", peer, enabled, sender=owner)
            operators.symmetric_difference_update({(owner, peer)})
            call("isApprovedForAll(address,address)", owner, peer, returns=encode(["bool"], [enabled]))
            counts["grant" if enabled else "revoke"] += 1
        elif action == "approve":
            target = rng.choice([ZERO, peer, peer])
            call("approve(address,uint256)", target, i, sender=owner)
            approvals[i] = target
        else:
            counts["holder" if sender == owner else
                   "approved" if sender == approvals[i] else "delegate"] += 1
            if action == "burn":
                call("burn(uint256)", i, sender=sender)
                holders[i] = ZERO
            else:
                method = "safeTransferFrom" if action == "safe" else "transferFrom"
                dest = owner if action == "self" else peer
                call(method + "(address,address,uint256)", owner, dest, i, sender=sender)
                holders[i] = dest
            approvals[i] = ZERO
        counts[action] += 1
        token(i)
        supply = 0
        for actor in ACTORS:
            expected = encode(["uint256"], [holders.count(actor)])
            raw = call("balanceOf(address)", actor, returns=expected)
            supply += int.from_bytes(raw, "big")
        require(supply + counts["burn"] == 101, f"supply {seed} {step}")
    census()
    print(f"seed {seed}: {dict(sorted(counts.items()))}")
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=6529)
    parser.add_argument("--sequences", type=int, default=4)
    parser.add_argument("--steps", type=int, default=192)
    args = parser.parse_args()
    require(args.sequences > 0 and args.steps > 0, "empty sequence")
    check_build(BUILD, RECORD)
    totals = Counter()
    for offset in range(args.sequences):
        totals.update(exercise(args.seed + offset, args.steps))
    required = {"grant", "revoke", "move", "safe", "self", "approve", "burn",
                "holder", "approved", "delegate"}
    require(required <= totals.keys(), f"missing actions: {required - totals.keys()}")
    print("All sequences passed", dict(sorted(totals.items())))
