#!/usr/bin/env python3
"""Read-only, standard-library checks for a Tornex profile's Markdown records."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

REQUIRED = """AGENTS.md README.md PROJECT_WORKFLOW.md project_context/AGENT_RULES.md
project_context/ARCHITECTURE.md project_context/architecture/README.md
project_context/architecture/archive project_context/adr/INDEX.md
project_context/mvp_plans/backlog_unscheduled.md project_context/prompt_plans
project_context/reports/INDEX.md project_context/images/INDEX.md
project_context/post_mvp_plans scripts/check_all.py""".split()
TASK = r"M\d{2}-W\d{2}-G\d{2}"
PHASE = TASK + r"-P\d{2}"
REPORT = r"M\d{2}-W\d{2}-RPT-\d{3}"
LINK = re.compile(
    r"(?<!!)\[[^\]\n]*\]\((<[^>\n]+>|[^)\s]+)(?:\s+\"[^\"\n]*\")?\)"
    r"|!\[[^\]\n]*\]\((<[^>\n]+>|[^)\s]+)\)"
)
TEMPORARY = re.compile(r"\bTEMPORARY\b|\bT\s*E\s*M\s*P\b", re.I)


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
    """Remove fenced code blocks; inline and indented code are outside the subset."""
    return re.sub(r"(?ms)^\s*(```+|~~~+)[^\n]*\n.*?^\s*\1[^\n]*$", "", text)


def inline_links(text: str):
    for match in LINK.finditer(without_fences(text)):
        yield match.group(1) or match.group(2)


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
    "Başlık": {"başlık", "title", "tasktitle"},
    "Kapsam ve kabul ölçütü": {"kapsamvekabulölçütü", "kapsamvekabulolcutu", "scopeandacceptance", "scopeandacceptancecriteria", "acceptancecriteria"},
    "Genel durum": {"geneldurum", "status", "overallstatus"},
    "Kullanıcı kabulü": {"kullanıcıkabulü", "kullanıcıkabulu", "useracceptance"},
    "Sıra": {"sıra", "sira", "order", "sequence"},
    "Faz": {"faz", "phase", "phaseid"},
    "Bağımlılıklar": {"bağımlılıklar", "bagimliliklar", "dependencies", "depends"},
    "Ölçüt": {"ölçüt", "olcut", "criterion", "criteria"},
    "Durum": {"durum", "status", "state"},
    "Rapor/kanıt": {"rapor/kanıt", "rapor/kanit", "report/evidence", "evidence", "report"},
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
}


def _aliases(canonical: str) -> set[str]:
    return {normalized_header(canonical), *(normalized_header(x) for x in HEADER_ALIASES[canonical])}


def _find_table(path: str, text: str, schema: list[str], add, strict: bool = False) -> list[tuple[int, dict[str, str]]] | None:
    for line, cells, body, malformed in pipe_tables(text):
        normalized = [normalized_header(cell) for cell in cells]
        mapping: dict[str, int] = {}
        for canonical in schema:
            matches = [i for i, value in enumerate(normalized) if value in _aliases(canonical)]
            if len(matches) == 1:
                mapping[canonical] = matches[0]
        if len(mapping) != len(schema) or len(set(mapping.values())) != len(schema):
            continue
        expected = [normalized_header(c) for c in schema]
        if normalized != expected:
            add("WARNING", "TABLE_LAYOUT", path, "recognizable table uses alternate headings or column order; parsed by column name", line)
        for row_line, count in malformed:
            add("WARNING", "TABLE_ROW_UNPARSEABLE", path, f"table row has {count} cells; expected {len(schema)}", row_line)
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


def check(root: Path, require_active: bool = False, strict: bool = False) -> list[Finding]:
    root = Path(root).resolve(strict=True)
    findings: list[Finding] = []

    def add(level: str, code: str, path: str, message: str, line: int | None = None):
        findings.append(Finding(level, code, path, message, line))

    for rel in REQUIRED:
        if not (root / rel).exists():
            add("FAIL", "REQUIRED_PATH", rel, "required entry path is missing")

    files = sorted(
        set((root / "project_context").rglob("*.md"))
        | {root / rel for rel in ("README.md", "AGENTS.md", "PROJECT_WORKFLOW.md", "scripts/README.md") if (root / rel).is_file()}
    )
    try:
        data = {path: path.read_text(encoding="utf-8") for path in files}
    except (OSError, UnicodeError) as exc:
        raise RuntimeError(f"cannot read governed Markdown: {exc}") from exc

    def rel(path: Path) -> str:
        return path.relative_to(root).as_posix()

    def target_for(path: Path, url: str):
        parsed = urlsplit(url)
        if parsed.scheme or parsed.netloc:
            return None
        return ((path.parent / unquote(parsed.path)).resolve() if parsed.path else path, unquote(parsed.fragment))

    for path, source in data.items():
        clean = without_fences(source)
        for line, content in enumerate(clean.splitlines(), 1):
            if re.search(r"^\s*\[[^\]]+\]:\s*\S|(?<!!)\[[^\]]+\]\[[^\]]*\]|<a\s+[^>]*href=", content, re.I):
                add("WARNING", "MARKDOWN_UNSUPPORTED", rel(path), "reference-style or HTML links are outside the supported parser subset", line)
                if strict:
                    add("FAIL", "STRICT_MARKDOWN_UNSUPPORTED", rel(path), "integration validation cannot verify this link syntax", line)
        for link_match in LINK.finditer(clean):
            url = link_match.group(1) or link_match.group(2)
            target_data = target_for(path, url)
            if target_data is None:
                continue
            target, fragment = target_data
            location = rel(path)
            if not target.is_relative_to(root):
                add("FAIL", "LINK_OUTSIDE", location, f"local link escapes profile: {url}")
            elif not target.exists():
                # Parallel branches can temporarily refer to an explicitly marked planned artifact.
                if TEMPORARY.search(link_match.group(0)):
                    add("WARNING", "TEMPORARY_REFERENCE", location, f"explicitly temporary local target is not present yet: {url}")
                    if strict:
                        add("FAIL", "STRICT_REFERENCE", location, f"temporary target must resolve before integration: {url}")
                else:
                    level = "FAIL" if strict else "WARNING"
                    code = "STRICT_BROKEN_LINK" if strict else "UNRESOLVED_LINK"
                    add(level, code, location, f"local target is not present (could be pending parallel work): {url}")
            elif fragment and target.suffix.casefold() == ".md" and target.is_file():
                target_text = data.get(target)
                if target_text is None:
                    try:
                        target_text = target.read_text(encoding="utf-8")
                    except (OSError, UnicodeError) as exc:
                        raise RuntimeError(f"cannot read Markdown link target {rel(target)}: {exc}") from exc
                if fragment not in heading_anchors(target_text):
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
    versions: dict[str, str] = {}
    active: list[str] = []

    registry_path = "project_context/ARCHITECTURE.md"
    adr_path = "project_context/adr/INDEX.md"
    arch_rows = _find_table(registry_path, data.get(root / registry_path, ""), SCHEMAS["architecture"], add, strict)
    adr_rows = _find_table(adr_path, data.get(root / adr_path, ""), SCHEMAS["adr"], add, strict)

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
                target = target_for(root / adr_path, links[0])
                if not target or target[0].name.startswith(aid + "-") is False:
                    add("FAIL", "ADR_LINK", adr_path, f"ADR document name does not match {aid}", line)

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
                expected = root / "project_context/architecture" / ("archive" if status == "ARCHIVED" else "") / f"architecture_{version}.md"
                resolved = target_for(root / registry_path, document_links[0])
                if not resolved or resolved[0] != expected:
                    add("FAIL", "ARCH_LINK", registry_path, f"architecture document path does not match {version}", line)
            else:
                add("FAIL", "ARCH_LINK", registry_path, f"architecture {version} must have one document link", line)
            decision_id = re.search(r"ADR-\d{3}", cells["ADR"])
            if len(decision_links) != 1 or not decision_id or decision_id.group() not in adrs:
                add("FAIL", "ARCH_ADR", registry_path, f"architecture {version} has no registered ADR", line)
            elif status == "ACTIVE" and adrs[decision_id.group()] != "ACCEPTED":
                add("FAIL", "ACTIVE_ADR", registry_path, f"ACTIVE architecture {version} requires an ACCEPTED ADR", line)

    for path, source in data.items():
        relative = rel(path)
        if path.parent.name == "mvp_plans" and re.fullmatch(r"m\d{2}_w\d{2}_mvp_plan\.md", path.name):
            table = _find_table(relative, source, SCHEMAS["task"], add, strict)
            if table is not None:
                for line, cells in table:
                    task = cells["Görev"].strip().strip("`")
                    if not re.fullmatch(TASK, task) or task in task_records:
                        add("FAIL", "TASK_ID", relative, f"invalid or duplicate persistent task identifier {task!r}", line)
                    task_records[task] = relative
        if path.parent.name == "prompt_plans" and re.fullmatch(r"m\d{2}_w\d{2}_prompt_plan\.md", path.name):
            table = _find_table(relative, source, SCHEMAS["phase"], add, strict)
            if table is not None:
                orders: set[str] = set()
                for line, cells in table:
                    order, phase = cells["Sıra"].strip(), cells["Faz"].strip().strip("`")
                    status = cells["Durum"].strip().strip("`")
                    base = status.split(" ", 1)[0]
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
        if path.parent.name == "reports" and re.match(REPORT, path.name):
            report_id = re.match(REPORT, path.name).group()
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

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(phase: str) -> bool:
        if phase in visiting:
            return True
        if phase in visited:
            return False
        visiting.add(phase)
        cycle = any(visit(child) for child in graph.get(phase, []))
        visiting.remove(phase)
        visited.add(phase)
        return cycle

    if any(visit(phase) for phase in graph):
        add("FAIL", "DEPENDENCY_CYCLE", "project_context/prompt_plans", "verified phase dependency cycle detected")

    for path, phase, corrected_by, line in fixes:
        if corrected_by == phase or phase_records.get(corrected_by) != "COMPLETED":
            add("FAIL", "HISTORICAL_FIX", path, f"correction relation must point to a different COMPLETED phase: {phase} -> {corrected_by}", line)

    if len(active) > 1 or ((require_active or versions) and len(active) != 1):
        add("FAIL", "ACTIVE_ARCHITECTURE", registry_path, "expected exactly one ACTIVE architecture version")
    return findings


def main(argv: list[str] | None = None) -> int:
    class ReportingParser(argparse.ArgumentParser):
        def error(self, message: str) -> None:
            print(f"ERROR CLI_USAGE: {message}", file=sys.stderr)
            print("SUMMARY PASS=0 WARNING=0 FAIL=0")
            raise SystemExit(2)

    parser = ReportingParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1], help="profile directory (defaults to this profile)")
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
