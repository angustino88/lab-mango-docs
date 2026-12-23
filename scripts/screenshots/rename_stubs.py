"""Give the backend's stub people, benches and room plain names, so the screenshots look like a real lab.

python rename_stubs.py <backend checkout>   (before the first `tools.stubs dev up`; undo with `git checkout tools/stubs`)
"""

import sys
from pathlib import Path

NAMES = {
    "personas.json": {
        "Alice Stub": "Alice Meyer",
        "Carol Stub": "Carol Jensen",
        "Adam Stub": "Adam Novak",
        "Dave Stub": "Dave Larsen",
        "Ivy Stub": "Ivy Tran",
        "Nora Stub": "Nora Blum",
        "Olivia Owner": "Olivia Hart",
        "Eddie Editor": "Eddie Voss",
        "Ella Editor": "Ella Lindqvist",
        "Paul Approver": "Paul Moreau",
        "Priya Approver": "Priya Nair",
        "Sam Storekeeper": "Sam Okafor",
        "Fiona Finance": "Fiona Reyes",
    },
    "lab.json": {
        "STUB Bench without computer": "Rework Bench",
        "STUB Bench ": "HIL Bench ",
        "STUB PC not on a bench": "PC-SPARE-01",
        "STUB PC ": "PC-HIL-0",
        "STUB Project 1": "Radar ECU",
    },
    "room.json": {"STUB Embedded systems lab": "Embedded Systems Lab", '"STUB ': '"'},
    "room.py": {'name=f"STUB {category_name}"': "name=category_name"},
}

folder = Path(sys.argv[1]) / "tools" / "stubs"
for file, names in NAMES.items():
    text = (folder / file).read_text()
    for old, new in names.items():
        if old not in text:
            print(f"{file}: '{old}' not found, already renamed or changed in the backend")
        text = text.replace(old, new)
    (folder / file).write_text(text)
