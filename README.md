# cellpatch

Review notebook source changes and moves, without output or metadata churn.

```sh
cellpatch old.ipynb new.ipynb --patch
```

Compare nbformat 4 cells by ID. Report order changes by comparing ranks among surviving cells only, so an inserted preface does not mark the rest as moved. Reports affected ranks, not a minimal edit script. JSON contains IDs and positions by default; `--patch` includes source, never output fields. No notebook code is executed.

## Quick start

Python 3.11+ with no runtime dependencies. From this folder, use a virtual environment if installing. The demo creates synthetic inputs in a temporary directory, runs the real CLI and cleans up.

```sh
python demo.py
python cellpatch.py --help
python -m pip install .
cellpatch --version
```

## Scope and exit codes

Exit 1 for changes in source, type, common-cell order or identity; 0 otherwise. Without IDs, match exact normalized source and type by occurrence: edits then show as remove/add, and identical copies cannot be distinguished. Ignores output, metadata, attachments, CRLF differences and execution counts. Read-only; not a merge or patch application tool. Use `--compact` for JSON Lines pipelines. Exit 2 means invalid input or usage. Review filenames or other identifiers before sharing output.

## Why this exists

[nbdime #774, October 2024](https://github.com/jupyter/nbdime/issues/774) illustrates ignore settings trouble. [VS Code #199958](https://github.com/microsoft/vscode/issues/199958) is a second example. Unlike [nbstripout](https://github.com/kynan/nbstripout), compare without modifying either notebook. Use stable IDs to identify moves and optionally reveal only source patches.

## Development

```sh
python -m unittest -v
python demo.py --installed
```

The latter runs the installed command from a clean working directory. CI uses Linux, Windows and macOS. MIT licensed.

