"""Run selected behavioral mutations against the same tests as the unmodified renderer."""
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
from campaign import run

CASES = [
    ("GradientRenderer", "MOVING = 50", "MOVING = 51", "testEntireCollection"),
    ("GradientRenderer", "metadata_contract", "metadataContract", "testEntireCollection"),
    ("GradientRenderer", 'return "auto";', 'return "manual";', "testStandardsAndSize"),
    ("GradientSVG", "255 * id + 50", "255 * id + 49", "testEntireCollection"),
    ("GradientGIF", "target.codehash != expected", "target.code.length == 0",
     "testWrongStopPrefixFailsClosed"),
    ("GradientGIF", "offset), 1, size)", "offset), 0, size)", "testAllParts"),
    ("GradientGIF", "3110ec18fa17f3df", "3110ec18fa17f3de", "testFullImage"),
    ("GradientGIF", "64 + i * STRIDE", "64 + i * (STRIDE - 1)", "testFullImage"),
    ("RenderCompatibilityTest", "Static Display Test", "Sample", "testNeutralDocuments"),
    ("RenderCompatibilityTest", "active &= ~_bit(id)", "active |= _bit(id)", "testRetirement"),
]


def main():
    with tempfile.TemporaryDirectory() as temp:
        project = Path(temp) / "renderer"
        project.mkdir()
        for folder in ["gradient-svg", "gradient-json", "gradient-gif"]:
            shutil.copytree(HERE.parent / folder, project.parent / folder)
        for folder in ["src", "test"]:
            shutil.copytree(HERE / folder, project / folder)
        shutil.copy(HERE / "foundry.toml", project)
        for name in sorted({row[-1] for row in CASES}):
            if run(project, {name}, "^" + name + r"\("):
                raise RuntimeError(f"Baseline failed: {name}")
        for contract, old, new, name in CASES:
            path = project / "src" / f"{contract}.sol"
            original = path.read_bytes()
            if original.count(old.encode()) != 1:
                raise ValueError(f"Expected one match for {old}")
            path.write_bytes(original.replace(old.encode(), new.encode()))
            if run(project, {name}, "^" + name + r"\(") != [name]:
                raise RuntimeError(f"Survived: {old}")
            path.write_bytes(original)
            print(f"{name} detected change to {old}")


if __name__ == "__main__":
    main()
