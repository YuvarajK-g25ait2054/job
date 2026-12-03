##############!/usr/bin/env python3
""""Run a build/job command, then package the project into a deployment ZIP.""""

from __future__ import annotations

import argparse
import shlex
import subprocess
import sys
import zipfile
from pathlib import Path

EXCLUDED_NAMES = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
}


def should_exclude(path: Path, source: Path, output: Path) -> bool:
    if path == output or path.is_symlink():
        return True

    relative = path.relative_to(source)
    if any(part in EXCLUDED_NAMES for part in relative.parts):
        return True

    name = path.name
    if name == ".env" or name.startswith(".env."):
        return True
    if path.suffix in {".pyc", ".pyo"}:
        return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run a job command and create a ZIP of the deployment files."
    )
    parser.add_argument(
        "--job",
        required=True,
        help='Command to run first, e.g. "npm run build" or "python build.py".',
    )
    parser.add_argument(
        "--source",
        default=".",
        help="Project directory to package (default: current directory).",
    )
    parser.add_argument(
        "--output",
        default="dist/deployment.zip",
        help="ZIP file path (default: dist/deployment.zip).",
    )
    args = parser.parse_args()

    source = Path(args.source).resolve()
    output = Path(args.output).resolve()
    if not source.is_dir():
        parser.error(f"source directory does not exist: {source}")

    command = shlex.split(args.job)
    if not command:
        parser.error("--job must contain a command")

    print(f"Running job: {args.job}")
    try:
        subprocess.run(command, cwd=source, check=True)
    except FileNotFoundError:
        print(f"Job command not found: {command[0]}", file=sys.stderr)
        return 127
    except subprocess.CalledProcessError as error:
        print(f"Job failed with exit code {error.returncode}; ZIP was not created.", file=sys.stderr)
        return error.returncode or 1

    output.parent.mkdir(parents=True, exist_ok=True)
    files = sorted(
        path
        for path in source.rglob("*")
        if path.is_file() and not should_exclude(path, source, output)
    )
    if not files:
        print("No files found to package.", file=sys.stderr)
        return 1

    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.relative_to(source).as_posix())

    print(f"Created {output} ({len(files)} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
