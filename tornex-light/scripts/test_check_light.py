"""Synthetic, temporary-fixture tests for the optional Light checker."""

from __future__ import annotations

import errno
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import check_light


class CheckLightTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tempdir.cleanup)
        self.root = Path(self.tempdir.name) / "project"
        self.root.mkdir()

    def write(self, relative: str, text: str) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_checks_local_inline_links_and_skips_external_or_code_examples(self) -> None:
        self.write("README.md", "# Fixture\n")
        self.write("docs/Guide notes.md", "# Notes\n")
        self.write(
            "docs/index.md",
            "[guide](<Guide notes.md>)\n"
            "[web](https://example.invalid/docs)\n"
            "`[inline example](missing-inline.md)`\n"
            "```md\n[block example](missing-block.md)\n```\n",
        )

        result = check_light.check_project(self.root)

        self.assertEqual(result.markdown_files, 3)
        self.assertEqual(result.local_links, 1)
        self.assertEqual(result.findings, ())

    def test_matching_code_spans_and_fence_closers_preserve_ordinary_links(self) -> None:
        self.write("docs/guide.md", "# Guide\n")
        self.write(
            "README.md",
            "```inline``` [guide](docs/guide.md)\n"
            "``code with ` inside`` [missing](missing.md)\n"
            "~~~python\n"
            "[inside](fenced.md)\n"
            "~~~ info\n"
            "[still inside](still-fenced.md)\n"
            "~~~  \t\n"
            "[ordinary missing](missing-after.md)\n",
        )

        result = check_light.check_project(self.root)

        self.assertEqual(result.local_links, 3)
        self.assertEqual(
            [finding.target for finding in result.findings],
            ["missing.md", "missing-after.md"],
        )

    def test_reports_a_missing_local_target(self) -> None:
        self.write("README.md", "[missing](docs/not-here.md)\n")

        result = check_light.check_project(self.root)

        self.assertEqual(result.local_links, 1)
        self.assertEqual(len(result.findings), 1)
        self.assertEqual(result.findings[0].source, "README.md")
        self.assertEqual(result.findings[0].line, 1)
        self.assertEqual(result.findings[0].reason, "target not found")

    def test_target_above_root_fails_without_opening_a_target_file(self) -> None:
        self.write("README.md", "[outside](../../outside.md)\n")
        read_markdown = check_light._read_markdown_file

        with patch.object(
            check_light, "_read_markdown_file", wraps=read_markdown
        ) as read_spy:
            result = check_light.check_project(self.root)

        self.assertEqual(len(result.findings), 1)
        self.assertEqual(result.findings[0].reason, "target escapes root")
        self.assertEqual(read_spy.call_count, 1)
        self.assertEqual(read_spy.call_args.args[1], ("README.md",))

    def test_root_open_refusal_stops_before_walking_or_reading(self) -> None:
        self.write("README.md", "# Fixture\n")
        safe_flags = check_light._safe_open_support()
        real_open = check_light.os.open

        def refuse_selected_root(path, flags, *args, **kwargs):
            if Path(path) == self.root:
                self.assertTrue(flags & check_light.os.O_NOFOLLOW)
                raise OSError(errno.ELOOP, "synthetic no-follow refusal")
            return real_open(path, flags, *args, **kwargs)

        with (
            patch.object(
                check_light, "_safe_open_support", return_value=safe_flags
            ),
            patch.object(check_light.os, "open", side_effect=refuse_selected_root) as open_spy,
            patch.object(check_light, "_walk_root") as walk_spy,
        ):
            with self.assertRaises(check_light.CheckerError):
                check_light.check_project(self.root)

        open_spy.assert_called_once()
        walk_spy.assert_not_called()

    def test_missing_and_non_directory_roots_fail_closed(self) -> None:
        non_directory = self.write("root-file", "synthetic file\n")
        for root in (self.root / "missing", non_directory):
            with self.subTest(root=root.name):
                with self.assertRaises(check_light.CheckerError):
                    check_light.check_project(root)

    def test_unavailable_safe_open_support_fails_closed(self) -> None:
        with patch.object(check_light.os, "name", "nt"):
            with self.assertRaises(check_light.CheckerError):
                check_light._safe_open_support()

    def test_checker_does_not_change_fixture_files(self) -> None:
        self.write("README.md", "[guide](docs/guide.md)\n")
        self.write("docs/guide.md", "# Guide\n")
        self.write("docs/asset.bin", "synthetic asset\n")

        def snapshot() -> dict[str, tuple[bytes, int, int]]:
            state: dict[str, tuple[bytes, int, int]] = {}
            for path in sorted(self.root.rglob("*")):
                if path.is_file():
                    info = path.stat()
                    relative = path.relative_to(self.root).as_posix()
                    state[relative] = (
                        path.read_bytes(),
                        info.st_size,
                        info.st_mtime_ns,
                    )
            return state

        before = snapshot()
        result = check_light.check_project(self.root)
        after = snapshot()

        self.assertEqual(result.findings, ())
        self.assertEqual(before, after)

    def test_local_technical_memory_directory_is_not_read(self) -> None:
        self.write("README.md", "# Fixture\n")
        self.write(".tornex-dev/notes.md", "[missing](not-checked.md)\n")
        self.write(".git/notes.md", "[missing](also-not-checked.md)\n")
        read_markdown = check_light._read_markdown_file

        with patch.object(
            check_light, "_read_markdown_file", wraps=read_markdown
        ) as read_spy:
            result = check_light.check_project(self.root)

        self.assertEqual(result.markdown_files, 1)
        self.assertEqual(read_spy.call_count, 1)
        self.assertEqual(read_spy.call_args.args[1], ("README.md",))

    def test_walk_releases_directory_descriptors_across_nested_siblings(self) -> None:
        self.write("README.md", "# Fixture\n")
        for directory in (
            "docs/a/nested",
            "docs/b",
            "docs/c/nested/deeper",
            "docs/d",
            "docs/e",
        ):
            self.write(f"{directory}/guide.md", "# Guide\n")

        directory_flags, _ = check_light._safe_open_support()
        root_fd = check_light._open_root(self.root, directory_flags)
        real_open = check_light.os.open
        real_dup = check_light.os.dup
        real_close = check_light.os.close
        opened: set[int] = set()
        peak_open = 0

        def tracked_open(*args, **kwargs):
            nonlocal peak_open
            descriptor = real_open(*args, **kwargs)
            opened.add(descriptor)
            peak_open = max(peak_open, len(opened))
            return descriptor

        def tracked_dup(descriptor):
            nonlocal peak_open
            duplicate = real_dup(descriptor)
            opened.add(duplicate)
            peak_open = max(peak_open, len(opened))
            return duplicate

        def tracked_close(descriptor):
            opened.discard(descriptor)
            real_close(descriptor)

        try:
            with (
                patch.object(check_light.os, "open", side_effect=tracked_open),
                patch.object(check_light.os, "dup", side_effect=tracked_dup),
                patch.object(check_light.os, "close", side_effect=tracked_close),
            ):
                markdown_files, known_paths = check_light._walk_root(
                    root_fd, directory_flags
                )
        finally:
            check_light.os.close(root_fd)

        self.assertEqual(len(markdown_files), 6)
        self.assertIn(("docs", "c", "nested", "deeper"), known_paths)
        self.assertLessEqual(peak_open, 2)
        self.assertEqual(opened, set())

    def test_non_utf8_markdown_stops_with_checker_error(self) -> None:
        path = self.root / "README.md"
        path.write_bytes(b"\xff\xfe")

        with self.assertRaises(check_light.CheckerError):
            check_light.check_project(self.root)

    def test_read_error_stops_with_checker_error(self) -> None:
        self.write("README.md", "# Fixture\n")

        with patch.object(
            check_light.os, "read", side_effect=PermissionError("synthetic read refusal")
        ):
            with self.assertRaises(check_light.CheckerError):
                check_light.check_project(self.root)

    def test_cli_uses_explicit_root_and_reports_pass(self) -> None:
        self.write("README.md", "[docs](docs)\n")
        (self.root / "docs").mkdir()
        output = StringIO()

        with redirect_stdout(output):
            exit_code = check_light.main([str(self.root)])

        self.assertEqual(exit_code, 0)
        self.assertIn("PASS: checked 1 local inline links", output.getvalue())


if __name__ == "__main__":
    unittest.main()
