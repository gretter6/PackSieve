"""Compression logic, independent of the graphical interface."""
from __future__ import annotations

import fnmatch
import os
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


def _is_excluded(relative_path: str, pattern: str) -> bool:
    """Match a rule against the full relative path or the item's name."""
    normalized = relative_path.replace("\\", "/").strip("/")
    name = normalized.rsplit("/", 1)[-1]
    rule = pattern.replace("\\", "/").strip("/")
    return fnmatch.fnmatch(normalized, rule) or fnmatch.fnmatch(name, rule)


def count_files(source: Path, exclusions: list[str]) -> int:
    """Count the files that will be added to the archive."""
    total = 0
    for current, dirs, filenames in os.walk(source):
        current_path = Path(current)
        rel_dir = current_path.relative_to(source).as_posix()
        if rel_dir == ".":
            rel_dir = ""

        dirs[:] = [
            d for d in dirs
            if not any(_is_excluded(f"{rel_dir}/{d}".strip("/"), rule)
                       for rule in exclusions)
        ]
        for filename in filenames:
            rel_file = f"{rel_dir}/{filename}".strip("/")
            if not any(_is_excluded(rel_file, rule) for rule in exclusions):
                total += 1
    return total


def create_zip(
    source_dir: str | Path,
    output_zip: str | Path,
    exclusions: list[str] | None = None,
    progress_callback=None,
) -> int:
    """
    Create a ZIP archive and return the number of files added.

    Exclusion rules match the relative path (e.g. data/cache) or the item's
    name (e.g. .venv, *.log).
    """
    source = Path(source_dir).expanduser().resolve()
    destination = Path(output_zip).expanduser().resolve()
    rules = [item.strip() for item in (exclusions or []) if item.strip()]

    if not source.exists() or not source.is_dir():
        raise ValueError("The source folder does not exist or is not a directory.")
    if destination == source or source in destination.parents:
        raise ValueError("The output ZIP cannot be created inside the source folder.")

    total = count_files(source, rules)
    completed = 0
    destination.parent.mkdir(parents=True, exist_ok=True)

    with ZipFile(destination, "w", compression=ZIP_DEFLATED, compresslevel=6) as archive:
        for current, dirs, filenames in os.walk(source):
            current_path = Path(current)
            rel_dir = current_path.relative_to(source).as_posix()
            if rel_dir == ".":
                rel_dir = ""

            dirs[:] = [
                d for d in dirs
                if not any(_is_excluded(f"{rel_dir}/{d}".strip("/"), rule)
                           for rule in rules)
            ]

            for filename in filenames:
                file_path = current_path / filename
                relative = f"{rel_dir}/{filename}".strip("/")
                if any(_is_excluded(relative, rule) for rule in rules):
                    continue

                archive.write(file_path, arcname=f"{source.name}/{relative}")
                completed += 1
                if progress_callback:
                    progress_callback(completed, total, relative)

    return completed
