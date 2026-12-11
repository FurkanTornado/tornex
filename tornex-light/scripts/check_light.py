#!/usr/bin/env python3
"""Check simple local inline Markdown links under an explicitly selected root."""

from __future__ import annotations

import argparse
import os
import re
import stat
import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit


EXCLUDED_DIRECTORIES = {".git", ".tornex-dev"}
MARKDOWN_SUFFIXES = {".md", ".markdown"}
LINK_PATTERN = re.compile(
    r"(?<!!)\[[^\]\n]*\]\(\s*(<[^>\n]*>|[^)\s]*)(?:\s+[^)]*)?\)"
)
INLINE_CODE_RUN_PATTERN = re.compile(r"`+")
FENCE_PATTERN = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


class CheckerError(Exception):
    """The selected root cannot be checked safely."""


@dataclass(frozen=True)
class Finding:
    source: str
    line: int
    target: str
    reason: str


@dataclass(frozen=True)
class CheckResult:
    markdown_files: int
    local_links: int
    findings: tuple[Finding, ...]


def _safe_open_support() -> tuple[int, int]:
    """Return directory/file flags only when descriptor-relative access is safe."""
    if os.name != "posix":
        raise CheckerError(
            "safe descriptor-relative reads are unavailable on this platform"
        )

    nofollow = getattr(os, "O_NOFOLLOW", None)
    directory = getattr(os, "O_DIRECTORY", None)
    supports_dir_fd = getattr(os, "supports_dir_fd", set())
    supports_fd = getattr(os, "supports_fd", set())
    if (
        nofollow is None
        or directory is None
        or os.open not in supports_dir_fd
        or os.stat not in supports_dir_fd
        or os.stat not in getattr(os, "supports_follow_symlinks", set())
        or os.listdir not in supports_fd
    ):
        raise CheckerError(
            "safe descriptor-relative reads are unavailable on this platform"
        )

    close_on_exec = getattr(os, "O_CLOEXEC", 0)
    directory_flags = os.O_RDONLY | directory | nofollow | close_on_exec
    file_flags = os.O_RDONLY | nofollow | close_on_exec
    return directory_flags, file_flags


def _open_root(root: str | os.PathLike[str], directory_flags: int) -> int:
    """Open the selected root itself without resolving a final symlink first."""
    try:
        expanded = Path(root).expanduser()
        root_fd = os.open(expanded, directory_flags)
    except (OSError, RuntimeError) as exc:
        raise CheckerError("cannot safely open the selected root") from exc

    try:
        root_stat = os.fstat(root_fd)
    except OSError as exc:
        os.close(root_fd)
        raise CheckerError("cannot inspect the selected root") from exc
    if not stat.S_ISDIR(root_stat.st_mode):
        os.close(root_fd)
        raise CheckerError("the selected root is not a directory")
    return root_fd


def _open_directory_from_root(
    root_fd: int, relative_parts: tuple[str, ...], directory_flags: int
) -> int:
    """Open one directory from the held root while closing each prior handle."""
    try:
        current_fd = os.dup(root_fd)
    except OSError as exc:
        raise CheckerError("cannot safely duplicate the selected root") from exc

    try:
        for component in relative_parts:
            next_fd: int | None = None
            try:
                next_fd = os.open(component, directory_flags, dir_fd=current_fd)
                if not stat.S_ISDIR(os.fstat(next_fd).st_mode):
                    raise CheckerError("directory changed type during traversal")
            except OSError as exc:
                if next_fd is not None:
                    os.close(next_fd)
                raise CheckerError(
                    "cannot safely open a directory under the selected root: "
                    + "/".join(relative_parts)
                ) from exc
            except CheckerError:
                if next_fd is not None:
                    os.close(next_fd)
                raise

            os.close(current_fd)
            current_fd = next_fd
        return current_fd
    except Exception:
        os.close(current_fd)
        raise


def _walk_root(
    root_fd: int, directory_flags: int
) -> tuple[list[tuple[str, ...]], set[tuple[str, ...]]]:
    """Preflight the scanned tree and collect Markdown paths without reading files."""
    markdown_files: list[tuple[str, ...]] = []
    known_paths: set[tuple[str, ...]] = {()}
    pending: list[tuple[str, ...]] = [()]

    while pending:
        parent = pending.pop()
        directory_fd = _open_directory_from_root(root_fd, parent, directory_flags)
        child_directories: list[tuple[str, ...]] = []
        try:
            try:
                names = sorted(os.listdir(directory_fd))
            except OSError as exc:
                raise CheckerError(
                    "cannot list a directory under the selected root: "
                    + "/".join(parent)
                ) from exc

            for name in names:
                try:
                    entry_stat = os.stat(
                        name, dir_fd=directory_fd, follow_symlinks=False
                    )
                except OSError as exc:
                    relative = "/".join(parent + (name,))
                    raise CheckerError(
                        f"cannot inspect an entry under the selected root: {relative}"
                    ) from exc

                relative_parts = parent + (name,)
                relative = "/".join(relative_parts)
                if stat.S_ISLNK(entry_stat.st_mode):
                    raise CheckerError(
                        f"symlink found under the selected root: {relative}"
                    )

                if stat.S_ISDIR(entry_stat.st_mode):
                    known_paths.add(relative_parts)
                    if name not in EXCLUDED_DIRECTORIES:
                        child_directories.append(relative_parts)
                    continue

                if stat.S_ISREG(entry_stat.st_mode):
                    known_paths.add(relative_parts)
                    if Path(name).suffix.lower() in MARKDOWN_SUFFIXES:
                        markdown_files.append(relative_parts)
        finally:
            os.close(directory_fd)

        # Keep only path tuples in the work list; sibling directory handles are
        # opened one at a time when their turn is reached.
        pending.extend(reversed(child_directories))

    markdown_files.sort()
    return markdown_files, known_paths


def _read_markdown_file(
    root_fd: int, relative_parts: tuple[str, ...], directory_flags: int, file_flags: int
) -> str:
    """Read one preflighted file by walking from the held root descriptor."""
    try:
        current_fd = os.dup(root_fd)
    except OSError as exc:
        raise CheckerError("cannot safely duplicate the selected root") from exc
    try:
        for component in relative_parts[:-1]:
            try:
                next_fd = os.open(component, directory_flags, dir_fd=current_fd)
            except OSError as exc:
                relative = "/".join(relative_parts)
                raise CheckerError(
                    f"cannot safely reopen a directory under the selected root: {relative}"
                ) from exc
            os.close(current_fd)
            current_fd = next_fd

        try:
            file_fd = os.open(relative_parts[-1], file_flags, dir_fd=current_fd)
        except OSError as exc:
            relative = "/".join(relative_parts)
            raise CheckerError(
                f"cannot safely open a Markdown file under the selected root: {relative}"
            ) from exc

        try:
            try:
                file_stat = os.fstat(file_fd)
            except OSError as exc:
                raise CheckerError(
                    f"cannot inspect a Markdown file under the selected root: {'/'.join(relative_parts)}"
                ) from exc
            if not stat.S_ISREG(file_stat.st_mode):
                raise CheckerError(
                    f"Markdown file changed type during checking: {'/'.join(relative_parts)}"
                )
            chunks: list[bytes] = []
            try:
                while True:
                    chunk = os.read(file_fd, 65536)
                    if not chunk:
                        break
                    chunks.append(chunk)
            except OSError as exc:
                raise CheckerError(
                    f"cannot read a Markdown file under the selected root: {'/'.join(relative_parts)}"
                ) from exc
        finally:
            os.close(file_fd)
    finally:
        os.close(current_fd)

    try:
        return b"".join(chunks).decode("utf-8")
    except UnicodeDecodeError as exc:
        raise CheckerError(
            f"Markdown file is not UTF-8: {'/'.join(relative_parts)}"
        ) from exc


def _link_target_parts(
    source_parts: tuple[str, ...], destination_path: str
) -> tuple[str, ...] | None:
    """Resolve a relative or root-relative Markdown destination lexically."""
    decoded_path = unquote(destination_path)
    if not decoded_path:
        return source_parts

    if decoded_path.startswith("/"):
        parts: list[str] = []
    else:
        parts = list(source_parts[:-1])

    for component in decoded_path.split("/"):
        if component in {"", "."}:
            continue
        if component == "..":
            if not parts:
                return None
            parts.pop()
            continue
        if "\x00" in component:
            return None
        parts.append(component)
    return tuple(parts)


def _without_inline_code(line: str) -> str:
    """Blank well-formed single-line code spans with matching backtick runs."""
    runs = list(INLINE_CODE_RUN_PATTERN.finditer(line))
    if not runs:
        return line

    next_same_length: list[int | None] = [None] * len(runs)
    latest_by_length: dict[int, int] = {}
    for index in range(len(runs) - 1, -1, -1):
        run_length = len(runs[index].group())
        next_same_length[index] = latest_by_length.get(run_length)
        latest_by_length[run_length] = index

    visible = list(line)
    index = 0
    while index < len(runs):
        closing_index = next_same_length[index]
        if closing_index is None:
            index += 1
            continue

        start = runs[index].start()
        end = runs[closing_index].end()
        visible[start:end] = [" "] * (end - start)
        index = closing_index + 1
    return "".join(visible)


def _iter_inline_links(text: str):
    """Yield (line number, destination), ignoring fenced and inline code spans."""
    active_fence: tuple[str, int] | None = None
    for line_number, line in enumerate(text.splitlines(), start=1):
        fence_match = FENCE_PATTERN.match(line)
        if active_fence is not None:
            if fence_match:
                marker, trailing = fence_match.groups()
                if (
                    marker[0] == active_fence[0]
                    and len(marker) >= active_fence[1]
                    and not trailing.strip(" \t")
                ):
                    active_fence = None
            continue
        if fence_match:
            marker, info = fence_match.groups()
            if marker[0] != "`" or "`" not in info:
                active_fence = (marker[0], len(marker))
                continue

        visible_line = _without_inline_code(line)
        for match in LINK_PATTERN.finditer(visible_line):
            destination = match.group(1)
            if destination.startswith("<") and destination.endswith(">"):
                destination = destination[1:-1]
            yield line_number, destination


def check_project(root: str | os.PathLike[str]) -> CheckResult:
    """Check supported local inline links without leaving the selected root."""
    directory_flags, file_flags = _safe_open_support()
    root_fd = _open_root(root, directory_flags)

    try:
        # No Markdown content is read until this complete tree preflight succeeds.
        markdown_files, known_paths = _walk_root(root_fd, directory_flags)
        findings: list[Finding] = []
        checked_links = 0

        for source_parts in markdown_files:
            source = "/".join(source_parts)
            text = _read_markdown_file(
                root_fd, source_parts, directory_flags, file_flags
            )
            for line_number, destination in _iter_inline_links(text):
                try:
                    parsed = urlsplit(destination)
                except ValueError:
                    checked_links += 1
                    findings.append(
                        Finding(source, line_number, destination, "unsupported destination")
                    )
                    continue

                if parsed.scheme or parsed.netloc:
                    continue
                if not parsed.path:
                    continue

                checked_links += 1
                target_parts = _link_target_parts(source_parts, parsed.path)
                if target_parts is None:
                    findings.append(
                        Finding(source, line_number, destination, "target escapes root")
                    )
                    continue
                if target_parts not in known_paths:
                    findings.append(
                        Finding(source, line_number, destination, "target not found")
                    )

        return CheckResult(len(markdown_files), checked_links, tuple(findings))
    finally:
        os.close(root_fd)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check simple local inline Markdown links under a project root."
    )
    parser.add_argument("root", help="explicit project root to scan")
    args = parser.parse_args(argv)

    try:
        result = check_project(args.root)
    except CheckerError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    for finding in result.findings:
        print(
            f"FAIL: {finding.source}:{finding.line}: {finding.reason}: {finding.target}"
        )
    if result.findings:
        return 1

    print(
        f"PASS: checked {result.local_links} local inline links in "
        f"{result.markdown_files} Markdown files under the selected root"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
