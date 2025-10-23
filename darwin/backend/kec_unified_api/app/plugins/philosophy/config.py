"""Philosophy Configuration"""
from pathlib import Path
F_DRIVE_BASE = Path("/mnt/f/ml-models/philosophy")
ARGUMENTS_DIR = F_DRIVE_BASE / "arguments"
CONCEPTS_DIR = F_DRIVE_BASE / "concepts"
LOGIC_DIR = F_DRIVE_BASE / "logic"
for d in [ARGUMENTS_DIR, CONCEPTS_DIR, LOGIC_DIR]:
    d.mkdir(parents=True, exist_ok=True)

PHILOSOPHICAL_DOMAINS = ["epistemology", "metaphysics", "ethics", "logic", "philosophy_of_mind", "philosophy_of_science"]
REASONING_TYPES = ["deductive", "inductive", "abductive", "analogical"]
