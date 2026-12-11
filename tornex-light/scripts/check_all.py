#!/usr/bin/env python3
"""Read-only, standard-library checks for a Tornex profile's Markdown records."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import os
from pathlib import Path
import re
import stat
import sys
from urllib.parse import unquote, urlsplit

COMMON_REQUIRED_ENTRIES: tuple[tuple[str, str], ...] = (
    ("AGENTS.md", "file"),
    ("README.md", "file"),
    ("PROJECT_WORKFLOW.md", "file"),
    ("project_context/AGENT_RULES.md", "file"),
    ("project_context/ARCHITECTURE.md", "file"),
    ("project_context/architecture/README.md", "file"),
    ("project_context/adr/INDEX.md", "file"),
    ("project_context/mvp_plans/backlog_unscheduled.md", "file"),
    ("project_context/prompt_plans", "dir"),
    ("project_context/reports/INDEX.md", "file"),
    ("project_context/images/INDEX.md", "file"),
)
FULL_PROFILE_REQUIRED_ENTRIES: tuple[tuple[str, str], ...] = (
    ("project_context/architecture/archive", "dir"),
    ("project_context/post_mvp_plans", "dir"),
    ("scripts/check_all.py", "file"),
)
REQUIRED_ENTRIES: tuple[tuple[str, str], ...] = (
    COMMON_REQUIRED_ENTRIES + FULL_PROFILE_REQUIRED_ENTRIES
)
REQUIRED = [rel for rel, _ in REQUIRED_ENTRIES]
TOP_LEVEL_GOVERNED_MARKDOWN: tuple[tuple[str, ...], ...] = (
    ("README.md",),
    ("AGENTS.md",),
    ("PROJECT_WORKFLOW.md",),
    ("scripts", "README.md"),
)
TASK = r"M\d{2}-W\d{2}-G\d{2}"
PHASE = TASK + r"-P\d{2}"
REPORT = r"M\d{2}-W\d{2}-RPT-\d{3}"
FENCE_PATTERN = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
INLINE_CODE_RUN_PATTERN = re.compile(r"`+")
LINK = re.compile(
    r"(?<!!)\[[^\]\n]*\]\(\s*(<[^<>\n]+>|[^)\s]+)(?:\s+(?:\"[^\"\n]*\"|'[^'\n]*'))?\s*\)"
    r"|!\[[^\]\n]*\]\(\s*(<[^<>\n]+>|[^)\s]+)(?:\s+(?:\"[^\"\n]*\"|'[^'\n]*'))?\s*\)"
)
TEMPORARY = re.compile(r"\bTEMPORARY\b|\bT\s*E\s*M\s*P\b", re.I)


@dataclass(frozen=True)
class LocalTarget:
    parts: tuple[str, ...] | None
    fragment: str
    escaped: bool = False


@dataclass(frozen=True)
class Finding:
    level: str
    code: str
    path: str
    message: str
    line: int | None = None

    def render(self) -> str:
        location = self.path + (f":{self.line}" if self.line else "")
        return f"{self.level} {self.code} {location}: {self.message}"


def without_fences(text: str) -> str:
    """Replace fenced code blocks with blank lines while preserving line numbering."""
    active_fence: tuple[str, int] | None = None
    output: list[str] = []
    for line in text.splitlines():
        fence_match = FENCE_PATTERN.match(line)
        if active_fence is not None:
            output.append("")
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
                output.append("")
                continue
        output.append(line)
    return "\n".join(output)


def _without_inline_code_line(line: str) -> str:
    """Blank well-formed single-line backtick code spans."""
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


def without_inline_code(text: str) -> str:
    """Blank well-formed single-line inline code spans across lines."""
    return "\n".join(_without_inline_code_line(line) for line in text.splitlines())


def _unwrap_link_destination(url: str) -> str:
    if len(url) >= 2 and url.startswith("<") and url.endswith(">"):
        return url[1:-1]
    return url


def inline_links(text: str):
    for match in LINK.finditer(without_inline_code(without_fences(text))):
        yield _unwrap_link_destination(match.group(1) or match.group(2))


def heading_anchors(text: str) -> set[str]:
    result = set(re.findall(r'<a\s+(?:id|name)=["\']([^"\']+)', without_fences(text), re.I))
    seen: dict[str, int] = {}
    for heading in re.findall(r"(?m)^#{1,6}\s+(.+?)\s*#*\s*$", without_fences(text)):
        base = re.sub(r"[`*_]", "", heading.strip().lower())
        base = re.sub(r"[^\w\- ]", "", base, flags=re.UNICODE).replace(" ", "-")
        count = seen.get(base, 0)
        result.add(base if count == 0 else f"{base}-{count}")
        seen[base] = count + 1
    return result


def split_table_line(line: str) -> list[str] | None:
    stripped = line.strip()
    if not stripped.startswith("|"):
        return None
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", stripped.strip("|"))]


def pipe_tables(text: str):
    """Yield headers, data rows, and malformed row locations for simple pipe tables."""
    lines = without_fences(text).splitlines()
    i = 0
    while i + 1 < len(lines):
        header = split_table_line(lines[i])
        separator = split_table_line(lines[i + 1])
        if not header or not separator or len(header) != len(separator) or not all(
            re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in separator
        ):
            i += 1
            continue
        start = i
        rows = []
        malformed = []
        i += 2
        while i < len(lines):
            cells = split_table_line(lines[i])
            if not cells:
                break
            if len(cells) != len(header):
                malformed.append((i + 1, len(cells)))
            else:
                rows.append((i + 1, cells))
            i += 1
        yield start + 1, header, rows, malformed


def normalized_header(cell: str) -> str:
    return re.sub(r"[^a-z0-9]", "", cell.casefold())


HEADER_ALIASES = {
    "Görev": {"görev", "task", "taskid", "görevkimliği"},
    "Başlık": {"başlık", "title", "tasktitle", "amaç ve kapsam", "amac ve kapsam"},
    "Kapsam ve kabul ölçütü": {"kapsamvekabulölçütü", "kapsamvekabulolcutu", "scopeandacceptance", "scopeandacceptancecriteria", "acceptancecriteria"},
    "Genel durum": {"geneldurum", "status", "overallstatus", "durum"},
    "Kullanıcı kabulü": {"kullanıcıkabulü", "kullanıcıkabulu", "useracceptance", "kabul kaydı (kişi/tarih/kanıt)", "kabul kaydi (kisi/tarih/kanit)"},
    "Sıra": {"sıra", "sira", "order", "sequence"},
    "Faz": {"faz", "phase", "phaseid", "faz kimliği", "faz kimligi"},
    "Bağımlılıklar": {"bağımlılıklar", "bagimliliklar", "dependencies", "depends", "bağımlılık/başlangıç sha", "bagimlilik/baslangic sha"},
    "Ölçüt": {"ölçüt", "olcut", "criterion", "criteria"},
    "Durum": {"durum", "status", "state"},
    "Rapor/kanıt": {"rapor/kanıt", "rapor/kanit", "report/evidence", "evidence", "report", "kabul kanıtı", "kabul kaniti"},
    "Sürüm": {"sürüm", "surum", "version"},
    "Mimari belgesi": {"mimaribelgesi", "architecture", "architecturedocument"},
    "ADR": {"adr", "decision"},
    "Başlık ADR": {"başlık", "baslik", "title"},
    "Belge": {"belge", "document", "file"},
}


SCHEMAS = {
    "architecture": ["Sürüm", "Durum", "Mimari belgesi", "ADR"],
    "adr": ["ADR", "Başlık", "Durum", "Belge"],
    "task": ["Görev", "Başlık", "Kapsam ve kabul ölçütü", "Genel durum", "Kullanıcı kabulü"],
    "phase": ["Sıra", "Faz", "Başlık", "Bağımlılıklar", "Ölçüt", "Durum", "Rapor/kanıt"],
    "phase_light": ["Faz", "Başlık", "Bağımlılıklar", "Durum", "Rapor/kanıt"],
}


def _aliases(canonical: str) -> set[str]:
    return {normalized_header(canonical), *(normalized_header(x) for x in HEADER_ALIASES[canonical])}


def _find_table(
    path: str,
    text: str,
    schema: list[str],
    add,
    strict: bool = False,
    fallback_schemas: tuple[list[str], ...] = (),
) -> list[tuple[int, dict[str, str]]] | None:
    candidates = (schema, *fallback_schemas)
    for schema_index, active_schema in enumerate(candidates):
        for line, cells, body, malformed in pipe_tables(text):
            normalized = [normalized_header(cell) for cell in cells]
            mapping: dict[str, int] = {}
            for canonical in active_schema:
                matches = [i for i, value in enumerate(normalized) if value in _aliases(canonical)]
                if len(matches) == 1:
                    mapping[canonical] = matches[0]
            if len(mapping) != len(active_schema) or len(set(mapping.values())) != len(active_schema):
                continue
            expected = [normalized_header(c) for c in active_schema]
            if schema_index == 0 and normalized != expected:
                add("WARNING", "TABLE_LAYOUT", path, "recognizable table uses alternate headings or column order; parsed by column name", line)
            elif schema_index > 0:
                add("WARNING", "TABLE_LAYOUT", path, "recognizable table uses alternate profile column layout; parsed by column name", line)
            for row_line, count in malformed:
                add("WARNING", "TABLE_ROW_UNPARSEABLE", path, f"table row has {count} cells; expected {len(active_schema)}", row_line)
                if strict:
                    add("FAIL", "STRICT_TABLE_ROW", path, "integration validation cannot verify this malformed table row", row_line)
            rows: list[tuple[int, dict[str, str]]] = []
            for row_line, row in body:
                rows.append((row_line, {name: row[index] for name, index in mapping.items()}))
            return rows
    add("WARNING", "TABLE_UNPARSEABLE", path, "required table was not reliably recognized; checks depending on it were not performed")
    if strict:
        add("FAIL", "STRICT_TABLE_UNPARSEABLE", path, "integration validation cannot verify records in this required table")
    return None


def _validate_relative_parts(relative_parts: tuple[str, ...]) -> None:
    """Enforce allowed relative path components before any filesystem call."""
    for component in relative_parts:
        if (
            not component
            or component in {".", ".."}
            or "/" in component
            or "\\" in component
            or "\x00" in component
        ):
            raise RuntimeError(f"invalid relative path component: {relative_parts!r}")


def _resolve_relative_parts(
    source_parts: tuple[str, ...], raw_path: str
) -> tuple[str, ...] | None:
    """Lexically resolve a local relative path strictly within the profile root."""
    decoded = unquote(raw_path)
    if not decoded:
        return source_parts
    if decoded.startswith(("/", "\\")) or "\x00" in decoded:
        return None
    parts = list(source_parts[:-1])
    for component in decoded.split("/"):
        if component in {"", "."}:
            continue
        if component == "..":
            if not parts:
                return None
            parts.pop()
            continue
        if "\\" in component or "\x00" in component:
            return None
        parts.append(component)
    resolved = tuple(parts)
    _validate_relative_parts(resolved)
    return resolved


def _parse_local_target(
    source_parts: tuple[str, ...], raw_url: str
) -> LocalTarget | None:
    """Parse a Markdown destination; return None for external URLs."""
    url = _unwrap_link_destination(raw_url)
    try:
        parsed = urlsplit(url)
    except ValueError:
        return LocalTarget(parts=None, fragment="", escaped=True)
    if parsed.scheme or parsed.netloc:
        return None
    fragment = unquote(parsed.fragment)
    target_parts = _resolve_relative_parts(source_parts, parsed.path)
    if target_parts is None:
        return LocalTarget(parts=None, fragment=fragment, escaped=True)
    return LocalTarget(parts=target_parts, fragment=fragment, escaped=False)


def _safe_open_support() -> tuple[int, int]:
    """Return directory/file flags only when descriptor-relative no-follow access is supported."""
    if os.name != "posix":
        raise RuntimeError(
            "safe descriptor-relative filesystem access is unavailable on this platform"
        )
    nofollow = getattr(os, "O_NOFOLLOW", None)
    directory = getattr(os, "O_DIRECTORY", None)
    supports_dir_fd = getattr(os, "supports_dir_fd", set())
    supports_fd = getattr(os, "supports_fd", set())
    supports_follow_symlinks = getattr(os, "supports_follow_symlinks", set())
    if (
        nofollow is None
        or directory is None
        or os.open not in supports_dir_fd
        or os.stat not in supports_dir_fd
        or os.stat not in supports_follow_symlinks
        or os.listdir not in supports_fd
    ):
        raise RuntimeError(
            "safe descriptor-relative filesystem access is unavailable on this platform"
        )
    close_on_exec = getattr(os, "O_CLOEXEC", 0)
    nonblock = getattr(os, "O_NONBLOCK", 0)
    directory_flags = os.O_RDONLY | directory | nofollow | close_on_exec
    file_flags = os.O_RDONLY | nofollow | close_on_exec | nonblock
    return directory_flags, file_flags


def _open_root(root: Path | str | os.PathLike[str], directory_flags: int) -> int:
    """Open the profile root itself without resolving a final symlink first."""
    raw = os.fspath(root)
    if not raw:
        raise RuntimeError("profile root path is empty")
    expanded = Path(raw).expanduser()
    try:
        root_fd = os.open(expanded, directory_flags)
    except OSError as exc:
        raise RuntimeError(f"cannot safely open profile root: {exc}") from exc
    try:
        root_stat = os.fstat(root_fd)
    except OSError as exc:
        os.close(root_fd)
        raise RuntimeError(f"cannot inspect profile root: {exc}") from exc
    if not stat.S_ISDIR(root_stat.st_mode):
        os.close(root_fd)
        raise RuntimeError("profile root is not a directory")
    return root_fd


def _open_directory_from_root(
    root_fd: int, relative_parts: tuple[str, ...], directory_flags: int
) -> int:
    """Open one directory under root_fd component by component while closing prior handles."""
    _validate_relative_parts(relative_parts)
    try:
        current_fd = os.dup(root_fd)
    except OSError as exc:
        raise RuntimeError(f"cannot duplicate profile root descriptor: {exc}") from exc
    try:
        for index, component in enumerate(relative_parts):
            prefix = "/".join(relative_parts[: index + 1])
            next_fd: int | None = None
            try:
                next_fd = os.open(component, directory_flags, dir_fd=current_fd)
                if not stat.S_ISDIR(os.fstat(next_fd).st_mode):
                    raise RuntimeError(f"entry is not a directory under profile root: {prefix}")
            except OSError as exc:
                if next_fd is not None:
                    os.close(next_fd)
                raise RuntimeError(
                    f"cannot safely open directory under profile root {prefix}: {exc}"
                ) from exc
            except RuntimeError:
                if next_fd is not None:
                    os.close(next_fd)
                raise
            os.close(current_fd)
            current_fd = next_fd
        return current_fd
    except Exception:
        os.close(current_fd)
        raise


def _inspect_entry_from_root(
    root_fd: int, relative_parts: tuple[str, ...], directory_flags: int
) -> str | None:
    """Inspect one relative entry under root_fd without following symlinks.

    Returns 'dir', 'file', or None when absent. Raises RuntimeError on symlinks or
    unsupported special file types at any traversed component.
    """
    _validate_relative_parts(relative_parts)
    if not relative_parts:
        return "dir"
    try:
        current_fd = os.dup(root_fd)
    except OSError as exc:
        raise RuntimeError(f"cannot duplicate profile root descriptor: {exc}") from exc
    try:
        for index, component in enumerate(relative_parts[:-1]):
            prefix = "/".join(relative_parts[: index + 1])
            try:
                entry_stat = os.stat(component, dir_fd=current_fd, follow_symlinks=False)
            except FileNotFoundError:
                return None
            except OSError as exc:
                raise RuntimeError(
                    f"cannot inspect directory under profile root {prefix}: {exc}"
                ) from exc
            if stat.S_ISLNK(entry_stat.st_mode):
                raise RuntimeError(f"symlink is not allowed under profile root: {prefix}")
            if stat.S_ISREG(entry_stat.st_mode):
                return None
            if not stat.S_ISDIR(entry_stat.st_mode):
                raise RuntimeError(f"unsupported file type under profile root: {prefix}")
            next_fd: int | None = None
            try:
                next_fd = os.open(component, directory_flags, dir_fd=current_fd)
                if not stat.S_ISDIR(os.fstat(next_fd).st_mode):
                    raise RuntimeError(f"directory changed type under profile root: {prefix}")
            except OSError as exc:
                if next_fd is not None:
                    os.close(next_fd)
                raise RuntimeError(
                    f"cannot safely open directory under profile root {prefix}: {exc}"
                ) from exc
            except RuntimeError:
                if next_fd is not None:
                    os.close(next_fd)
                raise
            os.close(current_fd)
            current_fd = next_fd

        leaf = relative_parts[-1]
        full = "/".join(relative_parts)
        try:
            leaf_stat = os.stat(leaf, dir_fd=current_fd, follow_symlinks=False)
        except FileNotFoundError:
            return None
        except OSError as exc:
            raise RuntimeError(
                f"cannot inspect entry under profile root {full}: {exc}"
            ) from exc
        if stat.S_ISLNK(leaf_stat.st_mode):
            raise RuntimeError(f"symlink is not allowed under profile root: {full}")
        if stat.S_ISDIR(leaf_stat.st_mode):
            return "dir"
        if stat.S_ISREG(leaf_stat.st_mode):
            return "file"
        raise RuntimeError(f"unsupported file type under profile root: {full}")
    finally:
        os.close(current_fd)


def _walk_governed_markdown(
    root_fd: int, directory_flags: int
) -> list[tuple[str, ...]]:
    """Preflight governed paths without reading content; return sorted Markdown relative parts."""
    discovered: set[tuple[str, ...]] = set()
    for parts in TOP_LEVEL_GOVERNED_MARKDOWN:
        if _inspect_entry_from_root(root_fd, parts, directory_flags) == "file":
            discovered.add(parts)

    context_root = ("project_context",)
    if _inspect_entry_from_root(root_fd, context_root, directory_flags) == "dir":
        pending: list[tuple[str, ...]] = [context_root]
        while pending:
            parent = pending.pop()
            dir_fd = _open_directory_from_root(root_fd, parent, directory_flags)
            child_directories: list[tuple[str, ...]] = []
            try:
                try:
                    names = sorted(os.listdir(dir_fd))
                except OSError as exc:
                    raise RuntimeError(
                        f"cannot list directory under profile root {'/'.join(parent)}: {exc}"
                    ) from exc
                for name in names:
                    entry_parts = parent + (name,)
                    entry_rel = "/".join(entry_parts)
                    try:
                        entry_stat = os.stat(name, dir_fd=dir_fd, follow_symlinks=False)
                    except OSError as exc:
                        raise RuntimeError(
                            f"cannot inspect entry under profile root {entry_rel}: {exc}"
                        ) from exc
                    if stat.S_ISLNK(entry_stat.st_mode):
                        raise RuntimeError(
                            f"symlink is not allowed under profile root: {entry_rel}"
                        )
                    if stat.S_ISDIR(entry_stat.st_mode):
                        child_directories.append(entry_parts)
                    elif stat.S_ISREG(entry_stat.st_mode):
                        if name.endswith(".md"):
                            discovered.add(entry_parts)
                    else:
                        raise RuntimeError(
                            f"unsupported file type under profile root: {entry_rel}"
                        )
            finally:
                os.close(dir_fd)
            pending.extend(reversed(child_directories))

    return sorted(discovered)


def _read_regular_file_from_root(
    root_fd: int,
    relative_parts: tuple[str, ...],
    directory_flags: int,
    file_flags: int,
) -> str:
    """Safely read one UTF-8 regular file under root_fd with O_NOFOLLOW."""
    _validate_relative_parts(relative_parts)
    if not relative_parts:
        raise RuntimeError("cannot read profile root directory as a file")
    rel_display = "/".join(relative_parts)
    parent_fd = _open_directory_from_root(root_fd, relative_parts[:-1], directory_flags)
    try:
        try:
            file_fd = os.open(relative_parts[-1], file_flags, dir_fd=parent_fd)
        except OSError as exc:
            raise RuntimeError(
                f"cannot read governed Markdown {rel_display}: {exc}"
            ) from exc
        try:
            try:
                file_stat = os.fstat(file_fd)
            except OSError as exc:
                raise RuntimeError(
                    f"cannot inspect governed Markdown {rel_display}: {exc}"
                ) from exc
            if not stat.S_ISREG(file_stat.st_mode):
                raise RuntimeError(
                    f"entry is not a regular file under profile root: {rel_display}"
                )
            chunks: list[bytes] = []
            try:
                while True:
                    chunk = os.read(file_fd, 65536)
                    if not chunk:
                        break
                    chunks.append(chunk)
            except OSError as exc:
                raise RuntimeError(
                    f"cannot read governed Markdown {rel_display}: {exc}"
                ) from exc
        finally:
            os.close(file_fd)
    finally:
        os.close(parent_fd)

    try:
        return b"".join(chunks).decode("utf-8")
    except UnicodeError as exc:
        raise RuntimeError(
            f"cannot read governed Markdown {rel_display}: {exc}"
        ) from exc


def _is_light_profile(data: dict[tuple[str, ...], str]) -> bool:
    """Identify Tornex Light from its governed rule/entry headings without a new metadata schema."""
    for parts in (
        ("project_context", "AGENT_RULES.md"),
        ("PROJECT_WORKFLOW.md",),
        ("AGENTS.md",),
    ):
        text = data.get(parts, "")
        for line in text.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            if re.match(r"^#\s+Tornex\s+Light\b", stripped, re.I):
                return True
            break
    return False


def _has_dependency_cycle(graph: dict[str, list[str]]) -> bool:
    """Iteratively detect directed cycles without relying on Python recursion depth."""
    state: dict[str, int] = {}
    for start in graph:
        if state.get(start, 0) != 0:
            continue
        stack: list[tuple[str, int]] = [(start, 0)]
        state[start] = 1
        while stack:
            node, next_idx = stack[-1]
            children = graph.get(node, ())
            if next_idx < len(children):
                stack[-1] = (node, next_idx + 1)
                child = children[next_idx]
                child_state = state.get(child, 0)
                if child_state == 1:
                    return True
                if child_state == 0:
                    state[child] = 1
                    stack.append((child, 0))
            else:
                state[node] = 2
                stack.pop()
    return False


def check(root: Path | str, require_active: bool = False, strict: bool = False) -> list[Finding]:
    directory_flags, file_flags = _safe_open_support()
    root_fd = _open_root(root, directory_flags)
    findings: list[Finding] = []

    def add(level: str, code: str, path: str, message: str, line: int | None = None):
        findings.append(Finding(level, code, path, message, line))

    try:
        # Preflight required entries and governed tree before reading any file content.
        preflight_kinds: dict[str, str | None] = {}
        for req_rel, _ in REQUIRED_ENTRIES:
            req_parts = tuple(req_rel.split("/"))
            preflight_kinds[req_rel] = _inspect_entry_from_root(root_fd, req_parts, directory_flags)

        files = _walk_governed_markdown(root_fd, directory_flags)
        data = {
            parts: _read_regular_file_from_root(root_fd, parts, directory_flags, file_flags)
            for parts in files
        }
        required_for_profile = (
            COMMON_REQUIRED_ENTRIES if _is_light_profile(data) else REQUIRED_ENTRIES
        )
        for req_rel, expected_kind in required_for_profile:
            if preflight_kinds.get(req_rel) != expected_kind:
                add("FAIL", "REQUIRED_PATH", req_rel, "required entry path is missing")

        entry_kind_cache: dict[tuple[str, ...], str | None] = {}
        anchor_text_cache: dict[tuple[str, ...], str] = {}

        def rel(parts: tuple[str, ...]) -> str:
            return "/".join(parts)

        def inspect_cached(parts: tuple[str, ...]) -> str | None:
            if parts not in entry_kind_cache:
                entry_kind_cache[parts] = _inspect_entry_from_root(
                    root_fd, parts, directory_flags
                )
            return entry_kind_cache[parts]

        for path_parts, source in data.items():
            clean = without_fences(source)
            visible_clean = without_inline_code(clean)
            location = rel(path_parts)
            for line, content in enumerate(visible_clean.splitlines(), 1):
                if re.search(r"^\s*\[[^\]]+\]:\s*\S|(?<!!)\[[^\]]+\]\[[^\]]*\]|<a\s+[^>]*href=", content, re.I):
                    add("WARNING", "MARKDOWN_UNSUPPORTED", location, "reference-style or HTML links are outside the supported parser subset", line)
                    if strict:
                        add("FAIL", "STRICT_MARKDOWN_UNSUPPORTED", location, "integration validation cannot verify this link syntax", line)
            for link_match in LINK.finditer(visible_clean):
                url = _unwrap_link_destination(link_match.group(1) or link_match.group(2))
                target = _parse_local_target(path_parts, url)
                if target is None:
                    continue
                if target.escaped or target.parts is None:
                    add("FAIL", "LINK_OUTSIDE", location, f"local link escapes profile: {url}")
                    continue
                target_kind = inspect_cached(target.parts)
                if target_kind is None:
                    # Parallel branches can temporarily refer to an explicitly marked planned artifact.
                    if TEMPORARY.search(link_match.group(0)):
                        add("WARNING", "TEMPORARY_REFERENCE", location, f"explicitly temporary local target is not present yet: {url}")
                        if strict:
                            add("FAIL", "STRICT_REFERENCE", location, f"temporary target must resolve before integration: {url}")
                    else:
                        level = "FAIL" if strict else "WARNING"
                        code = "STRICT_BROKEN_LINK" if strict else "UNRESOLVED_LINK"
                        add(level, code, location, f"local target is not present (could be pending parallel work): {url}")
                elif (
                    target.fragment
                    and target_kind == "file"
                    and target.parts
                    and target.parts[-1].casefold().endswith(".md")
                ):
                    target_text = data.get(target.parts)
                    if target_text is None:
                        target_text = anchor_text_cache.get(target.parts)
                        if target_text is None:
                            target_text = _read_regular_file_from_root(
                                root_fd, target.parts, directory_flags, file_flags
                            )
                            anchor_text_cache[target.parts] = target_text
                    if target.fragment not in heading_anchors(target_text):
                        level = "FAIL" if strict else "WARNING"
                        code = "STRICT_UNKNOWN_ANCHOR" if strict else "UNKNOWN_ANCHOR"
                        add(level, code, location, f"anchor could not be resolved by the supported heading subset: {url}")

        # Discover record files only by their canonical paths; code examples and prose references are ignored.
        task_records: dict[str, str] = {}
        phase_records: dict[str, str] = {}
        dependencies: list[tuple[str, str, str, bool, int]] = []
        fixes: list[tuple[str, str, str, int]] = []
        report_ids: dict[str, str] = {}
        adrs: dict[str, str] = {}
        adr_docs: dict[str, tuple[str, ...]] = {}
        versions: dict[str, str] = {}
        active: list[str] = []

        registry_parts = ("project_context", "ARCHITECTURE.md")
        adr_parts = ("project_context", "adr", "INDEX.md")
        registry_path = rel(registry_parts)
        adr_path = rel(adr_parts)
        arch_rows = _find_table(registry_path, data.get(registry_parts, ""), SCHEMAS["architecture"], add, strict)
        adr_rows = _find_table(adr_path, data.get(adr_parts, ""), SCHEMAS["adr"], add, strict)

        if adr_rows is not None:
            for line, cells in adr_rows:
                aid, status = cells["ADR"].strip().strip("`"), cells["Durum"].strip().strip("`")
                links = list(inline_links(cells["Belge"]))
                if not re.fullmatch(r"ADR-\d{3}", aid) or aid in adrs:
                    add("FAIL", "ADR_ID", adr_path, f"invalid or duplicate persistent ADR identifier {aid!r}", line)
                if status not in {"PROPOSED", "ACCEPTED", "REJECTED", "SUPERSEDED"}:
                    add("FAIL", "ADR_STATUS", adr_path, f"invalid ADR status {status!r}", line)
                adrs[aid] = status
                if len(links) != 1:
                    add("FAIL", "ADR_LINK", adr_path, f"ADR {aid} must have one local document link", line)
                else:
                    target = _parse_local_target(adr_parts, links[0])
                    if not target or target.escaped or not target.parts or not target.parts[-1].startswith(aid + "-"):
                        add("FAIL", "ADR_LINK", adr_path, f"ADR document name does not match {aid}", line)
                    else:
                        adr_docs[aid] = target.parts

        if arch_rows is not None:
            for line, cells in arch_rows:
                version, status = cells["Sürüm"].strip().strip("`"), cells["Durum"].strip().strip("`")
                document_links, decision_links = list(inline_links(cells["Mimari belgesi"])), list(inline_links(cells["ADR"]))
                if not re.fullmatch(r"v\d+\.\d+", version) or version in versions:
                    add("FAIL", "ARCH_VERSION", registry_path, f"invalid or duplicate architecture version {version!r}", line)
                versions[version] = status
                if status not in {"ACTIVE", "ARCHIVED"}:
                    add("FAIL", "ARCH_STATUS", registry_path, f"invalid architecture status {status!r}", line)
                if status == "ACTIVE":
                    active.append(version)
                if len(document_links) == 1:
                    expected = (
                        ("project_context", "architecture", "archive", f"architecture_{version}.md")
                        if status == "ARCHIVED"
                        else ("project_context", "architecture", f"architecture_{version}.md")
                    )
                    resolved = _parse_local_target(registry_parts, document_links[0])
                    if not resolved or resolved.escaped or resolved.parts != expected:
                        add("FAIL", "ARCH_LINK", registry_path, f"architecture document path does not match {version}", line)
                else:
                    add("FAIL", "ARCH_LINK", registry_path, f"architecture {version} must have one document link", line)
                decision_id = re.search(r"ADR-\d{3}", cells["ADR"])
                if len(decision_links) != 1 or not decision_id or decision_id.group() not in adrs:
                    add("FAIL", "ARCH_ADR", registry_path, f"architecture {version} has no registered ADR", line)
                else:
                    aid = decision_id.group()
                    decision_target = _parse_local_target(registry_parts, decision_links[0])
                    expected_adr_doc = adr_docs.get(aid)
                    if (
                        not decision_target
                        or decision_target.escaped
                        or not decision_target.parts
                        or (expected_adr_doc is not None and decision_target.parts != expected_adr_doc)
                    ):
                        add("FAIL", "ARCH_ADR", registry_path, f"architecture {version} ADR link does not match registered document for {aid}", line)
                    elif status == "ACTIVE" and adrs[aid] != "ACCEPTED":
                        add("FAIL", "ACTIVE_ADR", registry_path, f"ACTIVE architecture {version} requires an ACCEPTED ADR", line)

        for path_parts, source in data.items():
            relative = rel(path_parts)
            file_name = path_parts[-1]
            if (
                len(path_parts) == 3
                and path_parts[:2] == ("project_context", "mvp_plans")
                and re.fullmatch(r"m\d{2}_w\d{2}_mvp_plan\.md", file_name)
            ):
                table = _find_table(relative, source, SCHEMAS["task"], add, strict)
                if table is not None:
                    for line, cells in table:
                        task = cells["Görev"].strip().strip("`")
                        if not re.fullmatch(TASK, task) or task in task_records:
                            add("FAIL", "TASK_ID", relative, f"invalid or duplicate persistent task identifier {task!r}", line)
                        task_records[task] = relative
            if (
                len(path_parts) == 3
                and path_parts[:2] == ("project_context", "prompt_plans")
                and re.fullmatch(r"m\d{2}_w\d{2}_prompt_plan\.md", file_name)
            ):
                table = _find_table(
                    relative,
                    source,
                    SCHEMAS["phase"],
                    add,
                    strict,
                    fallback_schemas=(SCHEMAS["phase_light"],),
                )
                if table is not None:
                    orders: set[str] = set()
                    for line, cells in table:
                        phase = cells["Faz"].strip().strip("`")
                        status = cells["Durum"].strip().strip("`")
                        base = status.split(" ", 1)[0]
                        if "Sıra" in cells:
                            order = cells["Sıra"].strip()
                            if not order or order in orders:
                                add("FAIL", "PHASE_ORDER", relative, f"empty or duplicate phase order {order!r}", line)
                            orders.add(order)
                        if not re.fullmatch(PHASE, phase) or phase in phase_records:
                            add("FAIL", "PHASE_ID", relative, f"invalid or duplicate persistent phase identifier {phase!r}", line)
                        phase_records[phase] = base
                        if base not in {"PLANNED", "IN_PROGRESS", "COMPLETED", "BLOCKED", "FIX_REQUIRED"}:
                            add("FAIL", "PHASE_STATUS", relative, f"invalid phase status {status!r}", line)
                        elif status != base and not re.fullmatch(r"FIX_REQUIRED \(tarihsel\) — düzeltme .+ ile COMPLETED", status):
                            add("FAIL", "PHASE_STATUS", relative, f"unrecognized phase status annotation {status!r}", line)
                        parent = phase.rsplit("-P", 1)[0]
                        if parent not in task_records:
                            level = "FAIL" if strict else "WARNING"
                            add(level, "PHASE_PARENT", relative, f"task {parent} is not in a parsed MVP table", line)
                        evidence = cells["Rapor/kanıt"]
                        evidence_links = list(inline_links(evidence))
                        if base == "COMPLETED" and not evidence_links:
                            add("FAIL", "COMPLETED_EVIDENCE", relative, f"COMPLETED phase {phase} requires a report/evidence link", line)
                        elif base in {"IN_PROGRESS", "BLOCKED", "FIX_REQUIRED"} and not evidence_links:
                            add("WARNING", "PENDING_EVIDENCE", relative, f"{base} phase {phase} has no evidence link yet", line)
                        if status != base and base == "FIX_REQUIRED":
                            refs = re.findall(PHASE, status)
                            if not refs or not status.endswith("COMPLETED"):
                                add("FAIL", "HISTORICAL_FIX", relative, f"invalid historical correction relation for {phase}", line)
                            fixes.extend((relative, phase, target, line) for target in refs)
                        raw_dependencies = cells["Bağımlılıklar"]
                        dependencies.extend((relative, phase, dependency, bool(TEMPORARY.search(raw_dependencies)), line) for dependency in re.findall(PHASE, raw_dependencies))
            report_match = (
                re.match(rf"({REPORT})(?!\d)", file_name)
                if len(path_parts) >= 3 and path_parts[:2] == ("project_context", "reports")
                else None
            )
            if report_match:
                report_id = report_match.group(1)
                if report_id in report_ids:
                    add("FAIL", "REPORT_ID", relative, f"duplicate persistent report identifier {report_id}")
                report_ids[report_id] = relative
                section_ids = re.findall(r"(?m)^#{1,6}\s+(S\d{2})\b", without_fences(source))
                if len(section_ids) != len(set(section_ids)):
                    add("FAIL", "REPORT_SECTION_ID", relative, "duplicate persistent SNN report section identifier")

        graph: dict[str, list[str]] = {phase: [] for phase in phase_records}
        for path, phase, dependency, temporary, line in dependencies:
            if dependency not in phase_records:
                if temporary:
                    add("WARNING", "TEMPORARY_DEPENDENCY", path, f"explicitly temporary phase dependency is unresolved: {phase} -> {dependency}", line)
                    if strict:
                        add("FAIL", "STRICT_DEPENDENCY", path, f"temporary dependency must resolve before integration: {phase} -> {dependency}", line)
                else:
                    level = "FAIL" if strict else "WARNING"
                    code = "STRICT_DEPENDENCY" if strict else "UNRESOLVED_DEPENDENCY"
                    add(level, code, path, f"phase dependency may belong to unmerged parallel work: {phase} -> {dependency}", line)
            elif dependency == phase:
                add("FAIL", "DEPENDENCY_SELF", path, f"phase cannot depend on itself: {phase}", line)
            else:
                graph[phase].append(dependency)

        if _has_dependency_cycle(graph):
            add("FAIL", "DEPENDENCY_CYCLE", "project_context/prompt_plans", "verified phase dependency cycle detected")

        for path, phase, corrected_by, line in fixes:
            if corrected_by == phase or phase_records.get(corrected_by) != "COMPLETED":
                add("FAIL", "HISTORICAL_FIX", path, f"correction relation must point to a different COMPLETED phase: {phase} -> {corrected_by}", line)

        if len(active) > 1 or ((require_active or versions) and len(active) != 1):
            add("FAIL", "ACTIVE_ARCHITECTURE", registry_path, "expected exactly one ACTIVE architecture version")
        return findings
    finally:
        os.close(root_fd)


def _non_empty_path(value: str) -> Path:
    if not value:
        raise argparse.ArgumentTypeError("root path cannot be empty")
    return Path(value)


def main(argv: list[str] | None = None) -> int:
    class ReportingParser(argparse.ArgumentParser):
        def error(self, message: str) -> None:
            print(f"ERROR CLI_USAGE: {message}", file=sys.stderr)
            print("SUMMARY PASS=0 WARNING=0 FAIL=0")
            raise SystemExit(2)

    parser = ReportingParser(description=__doc__)
    parser.add_argument("--root", type=_non_empty_path, default=Path(__file__).absolute().parent.parent, help="profile directory (defaults to this profile)")
    parser.add_argument("--require-active", action="store_true", help="require exactly one ACTIVE architecture")
    parser.add_argument("--strict", action="store_true", help="fail on unresolved references needed before integration")
    args = parser.parse_args(argv)
    try:
        findings = check(args.root, args.require_active, args.strict)
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"ERROR CHECKER_RUNTIME {args.root}: validator could not complete: {exc}", file=sys.stderr)
        print("SUMMARY PASS=0 WARNING=0 FAIL=0")
        return 2
    for finding in findings:
        print(finding.render())
    counts = {level: sum(f.level == level for f in findings) for level in ("PASS", "WARNING", "FAIL")}
    if not findings:
        print("PASS CHECKS_COMPLETE: mechanical checks completed (not technical review or user acceptance)")
        counts["PASS"] = 1
    print(f"SUMMARY PASS={counts['PASS']} WARNING={counts['WARNING']} FAIL={counts['FAIL']}")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
