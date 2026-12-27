"""Symbolic arithmetic for the pinned source. Does not execute EVM bytecode."""
import re

from z3 import And, If, Int, Not, Solver, sat, unsat

from release import HERE, release, require


def prove(name, domain, claim, examples):
    solver = Solver()
    solver.set(timeout=10_000)
    solver.add(domain)
    for example in examples:
        require(solver.check(example) == sat, name + " missing witness")
    solver.add(Not(claim))
    require(solver.check() == unsat, name + " failed or unknown")
    print(f"{name} proved with {len(examples)} witnesses")


if __name__ == "__main__":
    release()
    source = (HERE / "src/GradientGIF.sol").read_text(encoding="utf8")
    count, stride, size = [int(re.search(rf"constant {key} = ([\d_]+);", source)[1])
                           for key in ("COUNT", "STRIDE", "LENGTH")]
    require((count, stride, size) == (112, 24575, 2741436), "manifest geometry")
    i, j = Int("part"), Int("other")
    start = 64 + i * stride
    length = If(i == count - 1, size - (count - 1) * stride, stride)
    end = start + length
    padded = 64 + ((size + 31) // 32) * 32
    valid = And(i >= 0, i < count)
    prove("ABI bounds", valid,
          And(start >= 64, length > 0, length + 1 <= 24576, end <= padded,
              If(i == count - 1, end == 64 + size, end == 64 + (i + 1) * stride),
              i * 52 + 20 + 32 <= 5824, padded < 2**256),
          [i == 0, i == 55, i == 111])
    prove("disjoint chunks", And(valid, i < j, j < count), end <= 64 + j * stride,
          [And(i == 0, j == 1), And(i == 110, j == 111)])
    token = Int("token")
    shade = (255 * token + 50) / 100
    error = 100 * shade - 255 * token
    prove("colour rounding", And(token >= 0, token <= 100, token != 50),
          And(shade >= 0, shade <= 255, error > -50, error <= 50),
          [token == 0, token == 49, token == 51, token == 100])
