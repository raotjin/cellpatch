import json
import subprocess
import sys
import tempfile
from pathlib import Path


def build(root):
    for i, name in enumerate(["base", "next"]):
        cells = [
            {
                "id": key,
                "cell_type": "code",
                "metadata": {},
                "execution_count": i,
                "source": [text],
                "outputs": [
                    {
                        "output_type": "stream",
                        "name": "stdout",
                        "text": "generated output",
                    }
                ],
            }
            for key, text in [("alpha", "x = 5"), ("beta", f"y = {i}")]
        ]
        (root / (name + ".ipynb")).write_text(
            json.dumps(
                {
                    "nbformat": 4,
                    "nbformat_minor": 5,
                    "metadata": {},
                    "cells": cells[::-1] if i else cells,
                }
            )
        )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        build(root)
        cli = (
            ["cellpatch"]
            if "--installed" in sys.argv
            else [
                sys.executable,
                str(Path(__file__).with_name("cellpatch.py").resolve()),
            ]
        )
        args = ["base.ipynb", "next.ipynb", "--patch"]
        print("Example: cellpatch " + " ".join(args), file=sys.stderr, flush=True)
        result = subprocess.run(
            cli + args, check=False, cwd=root, stdout=subprocess.PIPE, text=True
        )
        if result.returncode != 1:
            raise SystemExit("Unexpected demo exit code: " + str(result.returncode))
        json.loads(result.stdout)
        print(result.stdout, end="")
