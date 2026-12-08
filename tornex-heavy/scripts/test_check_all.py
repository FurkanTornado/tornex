"""Regression tests use disposable copies; profile starter records stay empty."""

import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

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
    for current, directory_names, file_names in os.walk(root, followlinks=False):
        directory_names[:] = [name for name in directory_names if name not in {".git", "__pycache__"}]
        file_names = [name for name in file_names if name != ".DS_Store"]
        for name in directory_names + file_names:
            candidate = Path(current) / name
            if candidate.is_symlink():
                raise RuntimeError(f"B016 temporary safety gate: refusing checker fixture copy with symlink: {candidate}")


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
            outside = Path(temp) / "outside.md"
            outside.write_text("controlled sentinel", encoding="utf-8")
            try:
                (source / "linked.md").symlink_to(outside)
            except (NotImplementedError, OSError) as exc:
                self.skipTest(f"symlink creation is unavailable in this environment: {exc}")
            with self.assertRaisesRegex(RuntimeError, "B016 temporary safety gate"):
                require_symlink_free(source)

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
