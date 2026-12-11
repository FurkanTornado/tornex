# Optional Light checkers

Tornex Light's Markdown/Git workflow does not require Python or any checker; the profile works completely scripts-free even if `scripts/` is removed. The checker tools (`check_all.py` and `check_light.py`) are optional, read-only, network-free, Python 3.10+ standard-library helpers. Regression tests are separate: they write temporary fixture files, and one monorepo-only integration test copies profile trees to disposable directories after source checks. Run checker tools only on a trusted, symlink-free project root.

## Shared profile checker (`check_all.py`)

`scripts/check_all.py` and `scripts/test_check_all.py` are byte-identical across Tornex Heavy, Medium, and Light (verified in the monorepo with `python3 scripts/check_profiles.py`).

```sh
python3 -B scripts/check_all.py
python3 -B scripts/check_all.py --strict
python3 -B scripts/check_all.py --require-active
python3 -B scripts/check_all.py --strict --require-active
```

- Default mode passes on a fresh empty Light skeleton and accepts scripts-free Light roots via `--root`.
- `--require-active` requires exactly one `ACTIVE` architecture in `project_context/ARCHITECTURE.md` with an `ACCEPTED` registered ADR in `project_context/adr/INDEX.md`.
- `--strict` turns unresolved links, anchors, dependencies, and `TEMPORARY` markers into `FAIL`.
- Exit codes: `0` (PASS/WARNING), `1` (FAIL), `2` (CLI usage or runtime/preflight refusal).
- Scope boundaries: checks iterative deep DAG phase dependencies, duplicate `MNN-WNN-RPT-NNN` and per-report `SNN` headings directly under `project_context/reports/` or any subdirectory under it (without introducing a new hierarchy schema), and authoritative `ARCHITECTURE.md` / `adr/INDEX.md` catalog links. Free-form ADR body prose version mentions are outside mechanical scope (no new metadata schema is added) and remain covered by independent technical review.

## Lightweight link-only helper (`check_light.py`)

`check_light.py` remains available as a minimal link-only helper for simple local inline Markdown links under an explicit root:

```sh
python3 -B scripts/check_light.py .
```

It reads Markdown files below the explicit root and checks simple inline links such as `[guide](docs/guide.md)` and `[guide](<docs/Guide notes.md>)`. It ignores `.git/` and `.tornex-dev/`, rejects symlinks before reading Markdown, and fails closed when the platform lacks safe descriptor-relative file access. External URLs, reference-style links, HTML links, full Markdown parsing, and anchor existence are outside `check_light.py`'s scope.

## Synthetic regression tests

Most regression tests build synthetic fixtures in isolated, disposable temporary directories. The suite also has one monorepo-only cross-profile integration test, `test_profiles_can_run_from_independent_copies`. It requires `.git`, `scripts/check_profiles.py`, and `scripts/check_all.py` in all three profile trees at the repository root. Before copying, it checks the monorepo `scripts/` directory and all three profile trees for symlinks. It copies the real Heavy, Medium, and Light profile trees into disposable directories, then writes fixtures and runs checkers against those copies; the source profile tree digests are compared before and after. When `scripts/check_profiles.py` is absent, this integration test is skipped.

```sh
find . -type l -print
python3 -B -m unittest discover -s scripts -p 'test_*.py'
```

Run tests only when the source-tree precheck prints no symlinks.
