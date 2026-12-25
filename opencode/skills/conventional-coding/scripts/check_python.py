#!/usr/bin/env python3
"""Check Python files with Ruff and MyPy without changing them.

Exit status is 0 when every check passes, 1 when a check fails and 2
when the checks could not run.
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CONFIG = Path(__file__).resolve().parent.parent / "config"
ENV_BIN = Path.home() / "miniconda3/envs/code_quality/bin"
RUFF_FILES = {
    "ruff.toml": "",
    ".ruff.toml": "",
    "pyproject.toml": "[tool.ruff",
}
MYPY_FILES = {
    "mypy.ini": "",
    ".mypy.ini": "",
    "pyproject.toml": "[tool.mypy",
    "setup.cfg": "[mypy",
}


def find_tool(name: str) -> str | None:
    """Return the path of a tool, preferring the `code_quality` env."""
    local = ENV_BIN / name
    return str(local) if local.exists() else shutil.which(name)


def find_config(start: Path, names: dict[str, str]) -> Path | None:
    """Return the nearest project config that configures a tool.

    Parameters
    ----------
    start : Path
        File or directory whose parents are searched.
    names : dict of str to str
        Config file name mapped to the text it must contain.

    Returns
    -------
    Path or None
        The config file, or None if the project has none.
    """
    first = start if start.is_dir() else start.parent
    for folder in (first, *first.parents):
        for name, marker in names.items():
            path = folder / name
            if path.is_file() and marker in path.read_text(errors="ignore"):
                return path
        # A config above the repository root belongs to something else.
        if (folder / ".git").exists():
            break
    return None


def run(label: str, command: list[str], cwd: Path) -> bool:
    """Run one check, print its output and return whether it passed."""
    print(f"== {label}", flush=True)
    return subprocess.run(command, cwd=cwd, check=False).returncode == 0


def main() -> int:
    """Run all checks on the paths given on the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--python", help="interpreter of the project's env")
    args = parser.parse_args()

    paths = [path.resolve() for path in args.paths]
    missing = [str(path) for path in paths if not path.exists()]
    ruff, mypy = find_tool("ruff"), find_tool("mypy")
    if missing or ruff is None or mypy is None:
        print(f"cannot run: missing={missing} ruff={ruff} mypy={mypy}")
        return 2

    ruff_config = find_config(paths[0], RUFF_FILES) or CONFIG / "ruff.toml"
    mypy_config = find_config(paths[0], MYPY_FILES) or CONFIG / "mypy.ini"
    print(f"ruff config: {ruff_config}\nmypy config: {mypy_config}")

    files = [str(path) for path in paths]
    # Relative paths inside a config are resolved from the project root.
    in_project = mypy_config.parent != CONFIG
    cwd = mypy_config.parent if in_project else Path.cwd()
    ruff_args = ["--no-cache", "--config", str(ruff_config), *files]
    # The cache stays out of the project, so a check leaves no files.
    cache = Path(tempfile.gettempdir()) / f"mypy_cache_{os.getuid()}"
    mypy_args = ["--config-file", str(mypy_config), "--cache-dir", str(cache)]
    if args.python:
        mypy_args += ["--python-executable", args.python]

    results = [
        run("ruff check", [ruff, "check", *ruff_args], cwd),
        run("ruff format", [ruff, "format", "--check", *ruff_args], cwd),
        run("mypy", [mypy, *mypy_args, *files], cwd),
    ]
    print("PASS" if all(results) else "FAIL")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
