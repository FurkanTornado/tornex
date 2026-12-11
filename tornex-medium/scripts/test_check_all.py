"""Regression tests use disposable copies; profile starter records stay empty."""

import errno
import hashlib
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import check_all
from check_all import check

SOURCE = Path(__file__).resolve().parents[1]
ROOT = SOURCE.parent
PROFILE_NAMES = ("tornex-heavy", "tornex-medium")


def require_tornex_monorepo(root, source):
    root = Path(root).resolve()
    source = Path(source).resolve()
    expected_sources = {root / name for name in PROFILE_NAMES}
    required_paths = [root / "scripts/check_profiles.py"]
    required_paths.extend(root / name / "scripts/check_all.py" for name in PROFILE_NAMES)
    if (
        not (root / ".git").exists()
        or source not in expected_sources
        or any(not path.is_file() for path in required_paths)
    ):
        raise RuntimeError(
            "B016 temporary safety gate: test suite requires the Tornex monorepo "
            "with Heavy and Medium profiles before fixture copy or checker execution"
        )


def require_symlink_free(root):
    root_path = Path(root)
    try:
        root_stat = os.lstat(root_path)
    except OSError as exc:
        raise RuntimeError(
            f"B016 fixture source gate: refusing unreadable or missing fixture source: {root_path}"
        ) from exc
    if stat.S_ISLNK(root_stat.st_mode):
        raise RuntimeError(
            f"B016 fixture source gate: refusing symlinked fixture source root: {root_path}"
        )
    if not stat.S_ISDIR(root_stat.st_mode):
        raise RuntimeError(
            f"B016 fixture source gate: refusing non-directory fixture source: {root_path}"
        )

    pending = [root_path]
    while pending:
        current = pending.pop()
        for name in sorted(os.listdir(current)):
            candidate = current / name
            try:
                entry_stat = os.lstat(candidate)
            except OSError as exc:
                raise RuntimeError(
                    f"B016 fixture source gate: refusing unreadable fixture source entry: {candidate}"
                ) from exc
            if stat.S_ISLNK(entry_stat.st_mode):
                raise RuntimeError(
                    f"B016 fixture source gate: refusing checker fixture copy with symlink: {candidate}"
                )
            if name in {".git", "__pycache__", ".DS_Store"}:
                continue
            if stat.S_ISDIR(entry_stat.st_mode):
                pending.append(candidate)
            elif not stat.S_ISREG(entry_stat.st_mode):
                raise RuntimeError(
                    f"B016 fixture source gate: refusing fixture copy with unsupported file type: {candidate}"
                )


class TestContextChecker(unittest.TestCase):
    def setUp(self):
        require_tornex_monorepo(ROOT, SOURCE)
        require_symlink_free(ROOT / "scripts")
        for profile_name in PROFILE_NAMES:
            require_symlink_free(ROOT / profile_name)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "profile"
        shutil.copytree(SOURCE, self.root, ignore=shutil.ignore_patterns("__pycache__", ".git", ".DS_Store"))

    def edit(self, rel, transform):
        path = self.root / rel
        path.write_text(transform(path.read_text(encoding="utf-8")), encoding="utf-8")

    def add_task(self, ident="M01-W01-G01"):
        self.edit("project_context/mvp_plans/m01_w01_mvp_plan.md", lambda s: s.replace(
            "|---|---|---|---|---|", "|---|---|---|---|---|\n| " + ident + " | Example | Scope | Open | Pending |", 1))

    def add_phase(self, ident="M01-W01-G01-P01", status="PLANNED", deps="—", evidence="—", extra=""):
        row = f"| 1 | {ident} | Example | {deps} | Criterion | {status} | {evidence} |"
        if extra:
            row += "\n" + extra
        self.edit("project_context/prompt_plans/m01_w01_prompt_plan.md", lambda s: s.replace(
            "|---|---|---|---|---|---|---|", "|---|---|---|---|---|---|---|\n" + row, 1))

    def add_active_architecture(self, status="ACCEPTED", second=False):
        rows = "| v1.0 | ACTIVE | [v1.0](architecture/architecture_v1.0.md) | [ADR-001](adr/ADR-001-first.md) |"
        if second:
            rows += "\n| v2.0 | ACTIVE | [v2.0](architecture/architecture_v2.0.md) | [ADR-002](adr/ADR-002-second.md) |"
        self.edit("project_context/ARCHITECTURE.md", lambda s: s.replace("|---|---|---|---|", "|---|---|---|---|\n" + rows, 1))
        adr_rows = f"| ADR-001 | First | {status} | [ADR-001](adr/ADR-001-first.md) |"
        if second:
            adr_rows += "\n| ADR-002 | Second | ACCEPTED | [ADR-002](adr/ADR-002-second.md) |"
        self.edit("project_context/adr/INDEX.md", lambda s: s.replace("|---|---|---|---|", "|---|---|---|---|\n" + adr_rows, 1))
        (self.root / "project_context/architecture/architecture_v1.0.md").write_text("# Architecture v1\n", encoding="utf-8")
        (self.root / "project_context/adr/ADR-001-first.md").write_text("# ADR-001\n", encoding="utf-8")
        if second:
            (self.root / "project_context/architecture/architecture_v2.0.md").write_text("# Architecture v2\n", encoding="utf-8")
            (self.root / "project_context/adr/ADR-002-second.md").write_text("# ADR-002\n", encoding="utf-8")

    def codes(self):
        return [f.code for f in check(self.root)]

    def test_empty_profile_bootstrap_passes(self):
        self.assertFalse(check(self.root))

    def test_symlinked_source_is_refused_before_fixture_copy(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "source"
            source.mkdir()
            child = source / "linked.md"
            child.write_text("harmless placeholder", encoding="utf-8")
            real_lstat = os.lstat

            def synthetic_symlink_child(path, *args, **kwargs):
                if Path(path) == child:
                    return os.stat_result((stat.S_IFLNK | 0o777, 0, 0, 1, 0, 0, 0, 0, 0, 0))
                return real_lstat(path, *args, **kwargs)

            def synthetic_symlink_root(path, *args, **kwargs):
                if Path(path) == source:
                    return os.stat_result((stat.S_IFLNK | 0o777, 0, 0, 1, 0, 0, 0, 0, 0, 0))
                return real_lstat(path, *args, **kwargs)

            def synthetic_fifo_child(path, *args, **kwargs):
                if Path(path) == child:
                    return os.stat_result((stat.S_IFIFO | 0o600, 0, 0, 1, 0, 0, 0, 0, 0, 0))
                return real_lstat(path, *args, **kwargs)

            with mock.patch.object(os, "lstat", side_effect=synthetic_symlink_child):
                with self.assertRaisesRegex(RuntimeError, "B016 fixture source gate"):
                    require_symlink_free(source)

            with mock.patch.object(os, "lstat", side_effect=synthetic_symlink_root):
                with self.assertRaisesRegex(RuntimeError, "B016 fixture source gate"):
                    require_symlink_free(source)

            with mock.patch.object(os, "lstat", side_effect=synthetic_fifo_child):
                with self.assertRaisesRegex(RuntimeError, "B016 fixture source gate"):
                    require_symlink_free(source)

            with self.assertRaisesRegex(RuntimeError, "B016 fixture source gate"):
                require_symlink_free(Path(temp) / "missing-source")

            with self.assertRaisesRegex(RuntimeError, "B016 fixture source gate"):
                require_symlink_free(child)

    def test_unsuitable_fixture_source_stops_setup_before_copy_or_checker(self):
        module = sys.modules[__name__]
        isolated_case = TestContextChecker("test_empty_profile_bootstrap_passes")
        result = unittest.TestResult()
        with (
            mock.patch.object(
                module,
                "require_symlink_free",
                side_effect=RuntimeError("B016 fixture source gate: synthetic refusal"),
            ),
            mock.patch.object(shutil, "copytree") as copytree,
            mock.patch.object(module, "check") as checker,
        ):
            unittest.TestSuite([isolated_case]).run(result)
        self.assertEqual(len(result.errors), 1)
        self.assertIn("B016 fixture source gate", result.errors[0][1])
        copytree.assert_not_called()
        checker.assert_not_called()

    def test_unavailable_safe_open_support_fails_closed(self):
        with mock.patch.object(check_all.os, "name", "nt"):
            with self.assertRaises(RuntimeError):
                check_all._safe_open_support()
        with mock.patch.object(check_all.os, "O_NOFOLLOW", None):
            with self.assertRaises(RuntimeError):
                check_all._safe_open_support()
        with mock.patch.object(check_all.os, "supports_dir_fd", set()):
            with self.assertRaises(RuntimeError):
                check_all._safe_open_support()

    def test_root_open_refusal_stops_before_walking_or_reading(self):
        safe_flags = check_all._safe_open_support()
        real_open = check_all.os.open

        def refuse_selected_root(path, flags, *args, **kwargs):
            if Path(path) == self.root:
                self.assertTrue(flags & check_all.os.O_NOFOLLOW)
                self.assertTrue(flags & check_all.os.O_DIRECTORY)
                raise OSError(errno.ELOOP, "synthetic no-follow refusal")
            return real_open(path, flags, *args, **kwargs)

        with (
            mock.patch.object(check_all, "_safe_open_support", return_value=safe_flags),
            mock.patch.object(check_all.os, "open", side_effect=refuse_selected_root) as open_spy,
            mock.patch.object(check_all, "_walk_governed_markdown") as walk_spy,
            mock.patch.object(check_all, "_read_regular_file_from_root") as read_spy,
        ):
            with self.assertRaises(RuntimeError):
                check(self.root)

        open_spy.assert_called_once()
        walk_spy.assert_not_called()
        read_spy.assert_not_called()

        with self.assertRaises(RuntimeError):
            check("")
        with self.assertRaises(RuntimeError):
            check(self.root / "AGENTS.md")

    def test_access_policy_rejects_invalid_relative_components_and_root_escape(self):
        for bad_parts in (("",), (".",), ("..",), ("a/b",), ("a\\b",), ("a\x00b",)):
            with self.subTest(bad_parts=bad_parts):
                with self.assertRaises(RuntimeError):
                    check_all._validate_relative_parts(bad_parts)

        source = ("project_context", "AGENT_RULES.md")
        for escaping in (
            "../../outside.md",
            "%2e%2e/%2e%2e/outside.md",
            "/abs/path.md",
            "\\abs\\path.md",
            "..\\..\\outside.md",
            "note%00.md",
        ):
            with self.subTest(escaping=escaping):
                parsed = check_all._parse_local_target(source, escaping)
                self.assertIsNotNone(parsed)
                self.assertTrue(parsed.escaped)
                self.assertIsNone(parsed.parts)

        self.assertIsNone(check_all._parse_local_target(source, "https://example.invalid/doc"))

    def test_preflight_refuses_symlink_or_special_file_before_reading_markdown(self):
        real_stat = check_all.os.stat

        def stat_with_synthetic_mode(mode):
            def wrapper(path, *args, **kwargs):
                if path == "AGENT_RULES.md":
                    return os.stat_result((mode, 0, 0, 1, 0, 0, 0, 0, 0, 0))
                return real_stat(path, *args, **kwargs)

            return wrapper

        for mode in (stat.S_IFLNK | 0o777, stat.S_IFIFO | 0o600):
            with self.subTest(mode=oct(mode)):
                with (
                    mock.patch.object(check_all.os, "stat", side_effect=stat_with_synthetic_mode(mode)),
                    mock.patch.object(check_all, "_read_regular_file_from_root") as read_spy,
                ):
                    with self.assertRaises(RuntimeError):
                        check(self.root)
                read_spy.assert_not_called()

    def test_link_target_inspection_refuses_symlink_or_special_file(self):
        linked = self.root / "docs/linked.md"
        linked.parent.mkdir(parents=True, exist_ok=True)
        linked.write_text("# Target\n", encoding="utf-8")
        self.edit("README.md", lambda s: s + "\n[linked](docs/linked.md#target)\n")

        safe_flags = check_all._safe_open_support()
        real_stat = check_all.os.stat
        real_read = check_all._read_regular_file_from_root

        def stat_with_target_mode(mode):
            def wrapper(path, *args, **kwargs):
                if path == "linked.md":
                    return os.stat_result((mode, 0, 0, 1, 0, 0, 0, 0, 0, 0))
                return real_stat(path, *args, **kwargs)

            return wrapper

        for mode in (stat.S_IFLNK | 0o777, stat.S_IFIFO | 0o600):
            with self.subTest(mode=oct(mode)):
                read_calls: list[tuple[str, ...]] = []

                def recording_read(root_fd, relative_parts, directory_flags, file_flags):
                    read_calls.append(relative_parts)
                    return real_read(root_fd, relative_parts, directory_flags, file_flags)

                with (
                    mock.patch.object(check_all, "_safe_open_support", return_value=safe_flags),
                    mock.patch.object(check_all.os, "stat", side_effect=stat_with_target_mode(mode)),
                    mock.patch.object(check_all, "_read_regular_file_from_root", side_effect=recording_read),
                ):
                    with self.assertRaises(RuntimeError):
                        check(self.root)
                self.assertNotIn(("docs", "linked.md"), read_calls)

    def test_read_regular_file_refuses_non_regular_fstat_before_reading(self):
        directory_flags, file_flags = check_all._safe_open_support()
        root_fd = check_all._open_root(self.root, directory_flags)
        try:
            fake_fifo = os.stat_result((stat.S_IFIFO | 0o600, 0, 0, 1, 0, 0, 0, 0, 0, 0))
            with (
                mock.patch.object(check_all.os, "fstat", return_value=fake_fifo),
                mock.patch.object(check_all.os, "read") as read_spy,
            ):
                with self.assertRaises(RuntimeError):
                    check_all._read_regular_file_from_root(
                        root_fd, ("README.md",), directory_flags, file_flags
                    )
            read_spy.assert_not_called()
        finally:
            os.close(root_fd)

    def test_allowed_read_set_stays_within_temporary_fixture_root(self):
        extra_linked = self.root / "docs/extra guide.md"
        extra_linked.parent.mkdir(parents=True, exist_ok=True)
        extra_linked.write_text("# Extra Heading\n", encoding="utf-8")

        unrelated = self.root / "unrelated/never_read.md"
        unrelated.parent.mkdir(parents=True, exist_ok=True)
        unrelated.write_text("[broken](missing-unrelated.md)\n", encoding="utf-8")

        self.edit(
            "README.md",
            lambda s: s
            + "\n[extra](<docs/extra guide.md#extra-heading>)\n"
            + "[outside](../../outside.md)\n"
            + "[encoded-outside](%2e%2e/outside.md)\n",
        )

        read_calls: list[tuple[str, ...]] = []
        real_read = check_all._read_regular_file_from_root

        def recording_read(root_fd, relative_parts, directory_flags, file_flags):
            read_calls.append(relative_parts)
            return real_read(root_fd, relative_parts, directory_flags, file_flags)

        with mock.patch.object(
            check_all, "_read_regular_file_from_root", side_effect=recording_read
        ):
            findings = check(self.root)

        self.assertIn(("docs", "extra guide.md"), read_calls)
        self.assertNotIn(("unrelated", "never_read.md"), read_calls)
        self.assertNotIn(("scripts", "check_all.py"), read_calls)
        for parts in read_calls:
            self.assertTrue(parts and parts[-1].endswith(".md"))
            self.assertTrue((self.root.joinpath(*parts)).is_relative_to(self.root))
            self.assertFalse(any(part in {"..", "."} for part in parts))

        outside_findings = [f for f in findings if f.code == "LINK_OUTSIDE"]
        self.assertEqual(len(outside_findings), 2)

    def test_walk_and_check_release_all_temporary_descriptors(self):
        for subdir in ("project_context/evidence/a", "project_context/evidence/b/nested", "project_context/evidence/c"):
            p = self.root / subdir / "note.md"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("# Note\n", encoding="utf-8")

        safe_flags = check_all._safe_open_support()
        real_open = check_all.os.open
        real_dup = check_all.os.dup
        real_close = check_all.os.close
        opened: set[int] = set()
        peak_open = 0

        def tracked_open(*args, **kwargs):
            nonlocal peak_open
            fd = real_open(*args, **kwargs)
            opened.add(fd)
            peak_open = max(peak_open, len(opened))
            return fd

        def tracked_dup(fd):
            nonlocal peak_open
            dup_fd = real_dup(fd)
            opened.add(dup_fd)
            peak_open = max(peak_open, len(opened))
            return dup_fd

        def tracked_close(fd):
            opened.discard(fd)
            real_close(fd)

        with (
            mock.patch.object(check_all, "_safe_open_support", return_value=safe_flags),
            mock.patch.object(check_all.os, "open", side_effect=tracked_open),
            mock.patch.object(check_all.os, "dup", side_effect=tracked_dup),
            mock.patch.object(check_all.os, "close", side_effect=tracked_close),
        ):
            findings = check(self.root)

        self.assertEqual(findings, [])
        self.assertEqual(opened, set())
        self.assertLessEqual(peak_open, 4)

    def test_non_utf8_governed_markdown_fails_closed(self):
        (self.root / "project_context/reports/bad_utf8.md").write_bytes(b"\xff\xfe")
        with self.assertRaises(RuntimeError):
            check(self.root)
        result = subprocess.run(
            [sys.executable, "-B", str(self.root / "scripts/check_all.py"), "--root", str(self.root)],
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("ERROR CHECKER_RUNTIME", result.stderr)

    def test_empty_root_cli_option_uses_exit_two(self):
        result = subprocess.run(
            [sys.executable, "-B", str(self.root / "scripts/check_all.py"), "--root", ""],
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("ERROR CLI_USAGE", result.stderr)

    def test_angle_bracket_local_links_with_spaces_pass_normal_and_strict(self):
        evidence = self.root / "project_context/evidence/space note.md"
        evidence.parent.mkdir(parents=True, exist_ok=True)
        evidence.write_text(
            "# Space Heading\n\n"
            "## Bölüm 1\n\n"
            '<a id="explicit-anchor"></a>\n\n'
            "[same-file](<#space-heading>)\n",
            encoding="utf-8",
        )
        image = self.root / "project_context/images/arch diagram.png"
        image.write_bytes(b"synthetic-image")
        guide = self.root / "docs/user guide.md"
        guide.parent.mkdir(parents=True, exist_ok=True)
        guide.write_text("# Getting Started\n", encoding="utf-8")

        self.edit(
            "README.md",
            lambda s: s
            + "\n"
            + "[kanıt](<project_context/evidence/space note.md>)\n"
            + '[kanıt başlık]( <project_context/evidence/space note.md> "Kanıt" )\n'
            + "[kodlu](<project_context/evidence/space%20note.md#b%C3%B6l%C3%BCm-1>)\n"
            + "[düz kodlu](project_context/evidence/space%20note.md#space-heading)\n"
            + "[rehber](<docs/user guide.md#getting-started>)\n"
            + "![şema](<project_context/images/arch diagram.png>)\n"
            + "[dış](<https://example.invalid/space path>)\n",
        )
        self.edit(
            "project_context/reports/INDEX.md",
            lambda s: s
            + "\n"
            + "[göreli](<../evidence/space note.md>)\n"
            + "[göreli anchor](<../evidence/space note.md#space-heading>)\n"
            + "[html anchor](<../evidence/space note.md#explicit-anchor>)\n",
        )

        self.assertEqual(check(self.root), [])
        self.assertEqual(check(self.root, strict=True), [])

        for extra_args in ([], ["--strict"]):
            with self.subTest(extra_args=extra_args):
                result = subprocess.run(
                    [sys.executable, "-B", str(self.root / "scripts/check_all.py"), "--root", str(self.root), *extra_args],
                    text=True,
                    capture_output=True,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("SUMMARY PASS=1 WARNING=0 FAIL=0", result.stdout)

    def test_angle_bracket_missing_target_bad_anchor_and_escape_behave_correctly(self):
        evidence = self.root / "project_context/evidence/space note.md"
        evidence.parent.mkdir(parents=True, exist_ok=True)
        evidence.write_text("# Valid Heading\n", encoding="utf-8")

        self.edit(
            "README.md",
            lambda s: s
            + "\n"
            + "[eksik](<project_context/evidence/missing space.md>)\n"
            + "[TEMPORARY: gelecek](<project_context/evidence/planned space.md>)\n"
            + "[kırık anchor](<project_context/evidence/space note.md#not-present>)\n"
            + "[dışarı](<../../outside space.md>)\n",
        )

        normal_codes = [f.code for f in check(self.root)]
        self.assertIn("UNRESOLVED_LINK", normal_codes)
        self.assertIn("TEMPORARY_REFERENCE", normal_codes)
        self.assertIn("UNKNOWN_ANCHOR", normal_codes)
        self.assertIn("LINK_OUTSIDE", normal_codes)

        strict_codes = [f.code for f in check(self.root, strict=True)]
        self.assertIn("STRICT_BROKEN_LINK", strict_codes)
        self.assertIn("STRICT_REFERENCE", strict_codes)
        self.assertIn("STRICT_UNKNOWN_ANCHOR", strict_codes)
        self.assertIn("LINK_OUTSIDE", strict_codes)

    def test_angle_bracket_links_work_in_adr_and_phase_evidence_tables(self):
        self.add_task()
        report = self.root / "project_context/reports/M01-W01-RPT-001-space report.md"
        report.write_text("# S01 — Space Report\n", encoding="utf-8")
        self.add_phase(
            status="COMPLETED",
            evidence="[rapor](<../reports/M01-W01-RPT-001-space report.md#s01--space-report>)",
        )
        adr_doc = self.root / "project_context/adr/ADR-001-space decision.md"
        adr_doc.write_text("# ADR-001\n", encoding="utf-8")
        self.edit(
            "project_context/adr/INDEX.md",
            lambda s: s.replace(
                "|---|---|---|---|",
                "|---|---|---|---|\n| ADR-001 | Space | ACCEPTED | [ADR-001](<ADR-001-space decision.md>) |",
                1,
            ),
        )
        self.assertEqual(check(self.root), [])
        self.assertEqual(check(self.root, strict=True), [])

    def test_suite_refuses_non_monorepo_before_copy_or_checker(self):
        with tempfile.TemporaryDirectory() as temp:
            module = sys.modules[__name__]
            isolated_case = TestContextChecker("test_empty_profile_bootstrap_passes")
            result = unittest.TestResult()
            with mock.patch.object(module, "ROOT", Path(temp)):
                with mock.patch.object(shutil, "copytree") as copytree:
                    with mock.patch.object(module, "check") as checker:
                        unittest.TestSuite([isolated_case]).run(result)
            self.assertEqual(len(result.errors), 1)
            self.assertIn("Tornex monorepo", result.errors[0][1])
            copytree.assert_not_called()
            checker.assert_not_called()

    def test_required_active_fails_only_when_requested(self):
        self.assertFalse(check(self.root))
        self.assertIn("ACTIVE_ARCHITECTURE", [f.code for f in check(self.root, require_active=True)])

    def test_valid_task_phase_and_evidence(self):
        self.add_task()
        self.add_phase(status="COMPLETED", evidence="[report](../reports/INDEX.md)")
        self.assertNotIn("PHASE_PARENT", self.codes())
        self.assertNotIn("COMPLETED_EVIDENCE", self.codes())

    def test_duplicate_task_and_phase_ids_fail(self):
        self.add_task()
        self.edit("project_context/mvp_plans/m01_w01_mvp_plan.md", lambda s: s.replace("| M01-W01-G01 | Example | Scope | Open | Pending |", "| M01-W01-G01 | Example | Scope | Open | Pending |\n| M01-W01-G01 | Duplicate | Scope | Open | Pending |"))
        self.add_phase(extra="| 2 | M01-W01-G01-P01 | Duplicate | — | Criterion | PLANNED | — |")
        codes = self.codes()
        self.assertIn("TASK_ID", codes)
        self.assertIn("PHASE_ID", codes)

    def test_invalid_phase_status_fails(self):
        self.add_task(); self.add_phase(status="DONE")
        self.assertIn("PHASE_STATUS", self.codes())

    def test_dependency_cycle_fails(self):
        self.add_task()
        self.add_phase(deps="M01-W01-G01-P02", extra="| 2 | M01-W01-G01-P02 | Example | M01-W01-G01-P01 | Criterion | PLANNED | — |")
        self.assertIn("DEPENDENCY_CYCLE", self.codes())

    def test_multiple_active_architectures_fail(self):
        self.add_active_architecture(second=True)
        self.assertIn("ACTIVE_ARCHITECTURE", self.codes())

    def test_active_architecture_requires_accepted_adr(self):
        self.add_active_architecture(status="PROPOSED")
        self.assertIn("ACTIVE_ADR", self.codes())

    def test_broken_markdown_link_warns_normal_and_fails_strict(self):
        with (self.root / "README.md").open("a", encoding="utf-8") as f:
            f.write("\n[broken](planned-output.md)\n")
        self.assertIn("UNRESOLVED_LINK", [f.code for f in check(self.root)])
        self.assertIn("STRICT_BROKEN_LINK", [f.code for f in check(self.root, strict=True)])
        result = subprocess.run([sys.executable, str(self.root / "scripts/check_all.py"), "--root", str(self.root)], text=True, capture_output=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn("SUMMARY PASS=0 WARNING=1 FAIL=0", result.stdout)

    def test_unrecognized_anchor_is_warning_and_strict_failure(self):
        with (self.root / "README.md").open("a", encoding="utf-8") as f:
            f.write("\n[unknown](AGENTS.md#not-a-heading)\n")
        self.assertIn("UNKNOWN_ANCHOR", [f.code for f in check(self.root)])
        self.assertIn("STRICT_UNKNOWN_ANCHOR", [f.code for f in check(self.root, strict=True)])

    def test_reference_style_markdown_is_reported_and_strict_fails(self):
        self.edit("README.md", lambda s: s + "\n[reference][target]\n[target]: missing.md\n")
        self.assertIn("MARKDOWN_UNSUPPORTED", [f.code for f in check(self.root)])
        self.assertIn("STRICT_MARKDOWN_UNSUPPORTED", [f.code for f in check(self.root, strict=True)])

    def test_column_order_is_supported(self):
        self.add_task()
        p = self.root / "project_context/mvp_plans/m01_w01_mvp_plan.md"
        text = p.read_text(encoding="utf-8")
        text = text.replace("| Görev | Başlık | Kapsam ve kabul ölçütü | Genel durum | Kullanıcı kabulü |", "| Title | Task ID | Status | User acceptance | Scope and acceptance criteria |")
        text = text.replace("| M01-W01-G01 | Example | Scope | Open | Pending |", "| Example | M01-W01-G01 | Open | Pending | Scope |")
        p.write_text(text, encoding="utf-8")
        self.assertNotIn("TASK_ID", self.codes())
        self.assertIn("TABLE_LAYOUT", self.codes())

    def test_unrecognized_table_is_reported_as_warning(self):
        self.edit("project_context/ARCHITECTURE.md", lambda s: s.replace("| Sürüm | Durum | Mimari belgesi | ADR |", "| Unknown | Columns | Here | Nope |"))
        self.assertIn("TABLE_UNPARSEABLE", self.codes())
        self.assertIn("STRICT_TABLE_UNPARSEABLE", [f.code for f in check(self.root, strict=True)])

    def test_malformed_table_row_is_visible_and_strict_fails(self):
        self.add_task()
        self.edit("project_context/mvp_plans/m01_w01_mvp_plan.md", lambda s: s.replace("| M01-W01-G01 | Example | Scope | Open | Pending |", "| M01-W01-G01 | Example | Scope | Open | Pending |\n| broken | row |"))
        self.assertIn("TABLE_ROW_UNPARSEABLE", self.codes())
        self.assertIn("STRICT_TABLE_ROW", [f.code for f in check(self.root, strict=True)])

    def test_code_fence_examples_are_not_records(self):
        self.edit("README.md", lambda s: s + "\n```text\nM01-W01-G01 M01-W01-G01-P01\n```\n")
        self.assertNotIn("TASK_ID", self.codes())
        self.assertNotIn("PHASE_ID", self.codes())

    def test_missing_in_progress_evidence_is_warning(self):
        self.add_task(); self.add_phase(status="IN_PROGRESS")
        self.assertIn("PENDING_EVIDENCE", self.codes())
        self.assertNotIn("COMPLETED_EVIDENCE", self.codes())

    def test_missing_required_entry_is_fail(self):
        (self.root / "AGENTS.md").unlink()
        self.assertIn("REQUIRED_PATH", self.codes())

    def test_duplicate_report_and_section_ids_fail(self):
        reports = self.root / "project_context/reports"
        (reports / "M01-W01-RPT-001-one.md").write_text("# S01 — First\n# S01 — Duplicate\n", encoding="utf-8")
        (reports / "M01-W01-RPT-001-two.md").write_text("# S02 — Another\n", encoding="utf-8")
        codes = self.codes()
        self.assertIn("REPORT_ID", codes)
        self.assertIn("REPORT_SECTION_ID", codes)

    def test_duplicate_adr_ids_fail(self):
        self.add_active_architecture()
        self.edit("project_context/adr/INDEX.md", lambda s: s.replace("| ADR-001 | First | ACCEPTED | [ADR-001](adr/ADR-001-first.md) |", "| ADR-001 | First | ACCEPTED | [ADR-001](adr/ADR-001-first.md) |\n| ADR-001 | Duplicate | ACCEPTED | [ADR-001](adr/ADR-001-first.md) |"))
        self.assertIn("ADR_ID", self.codes())

    def test_strict_and_require_active_combine(self):
        result = subprocess.run([sys.executable, str(self.root / "scripts/check_all.py"), "--strict", "--require-active", "--root", str(self.root)], text=True, capture_output=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("ACTIVE_ARCHITECTURE", result.stdout)

    def test_invalid_cli_option_uses_exit_two(self):
        result = subprocess.run([sys.executable, str(self.root / "scripts/check_all.py"), "--unknown"], text=True, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("SUMMARY PASS=0 WARNING=0 FAIL=0", result.stdout)

    def test_completed_phase_without_evidence_fails(self):
        self.add_task(); self.add_phase(status="COMPLETED")
        self.assertIn("COMPLETED_EVIDENCE", self.codes())

    def test_historical_fix_must_point_to_completed_phase(self):
        self.add_task()
        self.add_phase(status="FIX_REQUIRED (tarihsel) — düzeltme M01-W01-G01-P02 ile COMPLETED", evidence="[report](../reports/INDEX.md)", extra="| 2 | M01-W01-G01-P02 | Fix | — | Criterion | IN_PROGRESS | [report](../reports/INDEX.md) |")
        self.assertIn("HISTORICAL_FIX", self.codes())

    def test_unmerged_dependency_warns_normal_and_fails_strict(self):
        self.add_task(); self.add_phase(deps="M01-W01-G01-P02")
        self.assertIn("UNRESOLVED_DEPENDENCY", self.codes())
        self.assertIn("STRICT_DEPENDENCY", [f.code for f in check(self.root, strict=True)])

    def test_explicit_temporary_dependency_is_visible_and_strict_fails(self):
        self.add_task(); self.add_phase(deps="TEMPORARY M01-W01-G01-P02")
        self.assertIn("TEMPORARY_DEPENDENCY", self.codes())
        self.assertIn("STRICT_DEPENDENCY", [f.code for f in check(self.root, strict=True)])

    def test_explicit_temporary_link_is_visible_and_strict_fails(self):
        self.edit("README.md", lambda s: s + "\n[TEMPORARY: planned report](future-report.md)\n")
        self.assertIn("TEMPORARY_REFERENCE", [f.code for f in check(self.root)])
        self.assertIn("STRICT_REFERENCE", [f.code for f in check(self.root, strict=True)])

    def test_cli_exit_codes_summary_and_read_only_behavior(self):
        def digest():
            h = hashlib.sha256()
            for p in sorted(self.root.rglob("*")):
                if p.is_file(): h.update(p.relative_to(self.root).as_posix().encode() + p.read_bytes())
            return h.hexdigest()
        before = digest()
        script = self.root / "scripts/check_all.py"
        ok = subprocess.run([sys.executable, str(script), "--root", str(self.root)], text=True, capture_output=True)
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        self.assertIn("SUMMARY PASS=1 WARNING=0 FAIL=0", ok.stdout)
        self.assertEqual(digest(), before)
        self.add_task(); self.add_phase(status="COMPLETED")
        before_failure_check = digest()
        failed = subprocess.run([sys.executable, str(script), "--root", str(self.root)], text=True, capture_output=True)
        self.assertEqual(failed.returncode, 1)
        self.assertRegex(failed.stdout, r"SUMMARY PASS=0 WARNING=\d+ FAIL=\d+")
        self.assertEqual(digest(), before_failure_check)

    def test_checker_runtime_error_uses_exit_two(self):
        result = subprocess.run([sys.executable, str(self.root / "scripts/check_all.py"), "--root", str(self.root / "absent")], text=True, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("ERROR CHECKER_RUNTIME", result.stderr)

    def test_profiles_can_run_from_independent_copies(self):
        if not (ROOT / "scripts/check_profiles.py").is_file():
            self.skipTest("cross-profile copies are only tested from the Tornex monorepo")
        for profile in (ROOT / "tornex-heavy", ROOT / "tornex-medium"):
            if not (profile / "scripts/check_all.py").is_file():
                continue
            require_symlink_free(profile)
            copied = Path(self.tmp.name) / (profile.name + "-standalone")
            shutil.copytree(profile, copied, ignore=shutil.ignore_patterns("__pycache__", ".git", ".DS_Store"))
            result = subprocess.run([sys.executable, str(copied / "scripts/check_all.py")], text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
