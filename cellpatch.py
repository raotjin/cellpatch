import argparse
import difflib
import hashlib
import json
from collections import Counter


def read(file):
    with open(file, encoding="utf-8-sig") as src:
        data = json.load(src)
    if data["nbformat"] != 4:
        raise ValueError("expected nbformat 4")
    cells, seen = {}, Counter()
    for pos, cell in enumerate(data["cells"], 1):
        text = cell["source"]
        if isinstance(text, list) and all(isinstance(s, str) for s in text):
            text = "".join(text)
        if not isinstance(text, str) or cell["cell_type"] not in {
            "code",
            "markdown",
            "raw",
        }:
            raise ValueError(f"invalid source or type at cell {pos}")
        text = text.replace("\r\n", "\n")
        if "id" in cell:
            if not isinstance(cell["id"], str) or not cell["id"]:
                raise ValueError(f"invalid cell id at {pos}")
            key = "id:" + cell["id"]
        else:
            digest = hashlib.sha256(
                (cell["cell_type"] + "\0" + text).encode()
            ).hexdigest()
            seen[digest] += 1
            key = f"content:{digest}:{seen[digest]}"
        if key in cells:
            raise ValueError(f"duplicate cell id at {pos}")
        cells[key] = (pos, cell["cell_type"], text)
    return cells


def run(args):
    a, b = read(args.before), read(args.after)
    common = a.keys() & b.keys()
    left = [k for k in a if k in common]
    right = [k for k in b if k in common]
    old = {key: i for i, key in enumerate(left)}
    moved = {k for i, k in enumerate(right) if old[k] != i}
    changes = []
    for key in dict.fromkeys([*b, *a]):
        i, prev_kind, before = a.get(key, (None, None, ""))
        j, kind, after = b.get(key, (None, None, ""))
        flags = []
        if i is None:
            flags.append("added")
        elif j is None:
            flags.append("removed")
        else:
            if key in moved:
                flags.append("order")
            if prev_kind != kind:
                flags.append("type")
            if before != after:
                flags.append("edited")
        if not flags:
            continue
        row = {
            "cell": key,
            "before": i,
            "after": j,
            "old_type": prev_kind,
            "new_type": kind,
            "changes": flags,
        }
        if args.patch and before != after:
            row["source_diff"] = list(
                difflib.unified_diff(
                    before.splitlines(keepends=True),
                    after.splitlines(keepends=True),
                    fromfile=f"before:{i}",
                    tofile=f"after:{j}",
                )
            )
        changes.append(row)
    return {
        "before_cells": len(a),
        "after_cells": len(b),
        "reordered": len(moved),
        "changes": changes,
    }, bool(changes)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Review notebook source changes and moves, without output or metadata churn."
    )
    parser.add_argument("--version", action="version", version="cellpatch 0.1.0")
    parser.add_argument("--compact", action="store_true", help="emit single-line JSON")
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument(
        "--patch",
        action="store_true",
        help="include unified diffs of source (can reveal private text)",
    )
    args = parser.parse_args(argv)
    try:
        data, flagged = run(args)
        print(json.dumps(data, indent=None if args.compact else 2, allow_nan=False))
        return 1 if flagged else 0
    except (
        ValueError,
        KeyError,
        TypeError,
        IndexError,
        AttributeError,
        OSError,
        OverflowError,
        RecursionError,
    ) as exc:
        parser.error(
            str(exc)
            if isinstance(exc, (ValueError, OSError))
            else "invalid input structure: " + type(exc).__name__
        )


if __name__ == "__main__":
    raise SystemExit(main())
