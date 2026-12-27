"""Prove local ledger steps for the pinned release. No EVM or network access."""
import re
from pathlib import Path

from z3 import And, Array, If, IntSort, Ints, K, Not, Select, Solver, Store, sat, unsat

from check import SOURCE, digest, read, require

source = Path(SOURCE).read_bytes()
require(digest(source) == read("deployments/mainnet.json")["sourceSha256"], "release")
lines = source.decode().splitlines()
slot, other, account, first, dest, rest, live, burned = Ints(
    "slot other account first dest rest live burned")
owners = Array("owners", IntSort(), IntSort())
balances = Array("balances", IntSort(), IntSort())
old = Select(owners, slot)
domain = [0 <= slot, slot < 101, other != slot, account > 0, first > 0]
# 'rest' counts the account's other IDs, 'live' all other outstanding IDs.
valid = domain + [old > 0, 0 <= rest, rest <= live, live <= 100, burned == 100 - live,
                  Select(balances, account) == rest + If(old == account, 1, 0)]


def prove(name, assumptions, conclusion, witnesses):
    solver = Solver()
    solver.set(timeout=10000)
    solver.add(*assumptions)
    for witness in witnesses:
        require(solver.check(witness) == sat, name + " missing witness")
    solver.add(Not(conclusion))
    require(solver.check() == unsat, name + " property failed or unknown")
    print(f"{name}: proved, {len(witnesses)} satisfiable witnesses")


def writes(start, end, ledger, counts, to, index=slot):
    """Interpret only the concrete balance and holder writes in each success path."""
    addresses = {"owner": old, "from": old, "to": to}
    for line in lines[start-1:end]:
        stmt = line.strip()
        match = re.fullmatch(r"_balances\[(\w+)\] ([+-])= (\d+);", stmt)
        if match:
            who = addresses[match[1]]
            delta = int(match[3]) * (1 if match[2] == "+" else -1)
            counts = Store(counts, who, Select(counts, who) + delta)
        elif stmt == "_owners[tokenId] = to;":
            ledger = Store(ledger, index, to)
        elif stmt == "delete _owners[tokenId];":
            ledger = Store(ledger, index, 0)
        elif "_balances[" in stmt or "_owners[" in stmt:
            raise ValueError(stmt)
    return ledger, counts


# Unroll the original issuance loop over empty mappings. The historical recipient
# is represented by any nonzero address. Each iteration writes its own index.
require("i < 101; i++" in lines[975] and "_safeMint(address(" in lines[976], "constructor")
blank = K(IntSort(), 0)
issued, totals = blank, blank
for i in range(101):
    issued, totals = writes(795, 805, issued, totals, first, i)
minted, initial = writes(795, 805, owners, balances, first)
prove("mint step", domain + [old == 0],
      And(Select(minted, slot) == first, Select(minted, other) == Select(owners, other),
          Select(initial, account) == Select(balances, account) + If(account == first, 1, 0)),
      [account == first, account != first])
prove("issuance", domain + [other >= 101],
      And(Select(issued, slot) == first, Select(issued, other) == 0,
          Select(totals, account) == If(account == first, 101, 0)),
      [slot == 0, slot == 100])

for burn in (False, True):
    recipient = 0 if burn else dest
    span = (817, 829) if burn else (842, 856)
    after, counts = writes(*span, owners, balances, recipient)
    holder = Select(after, slot)
    balance = Select(counts, account)
    outstanding = live + If(holder == 0, 0, 1)
    witnesses = [account == old, account != old]
    if not burn:
        witnesses.extend([dest == old, And(dest != old, account == dest),
                          And(dest != old, account != old, account != dest)])
    prove("burn" if burn else "transfer", valid + ([] if burn else [dest > 0]),
          And(holder == recipient, Select(after, other) == Select(owners, other),
              balance == rest + If(holder == account, 1, 0), balance >= 0, balance <= 101,
              outstanding + burned + int(burn) == 101), witnesses)
