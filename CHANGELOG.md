# Changelog

Notable product changes are recorded here. Version numbers follow Semantic Versioning and apply across the profile packages.

## [2.1.0] - 2026-12-12

### Added

- Added Tornex Light as a third independently installable profile alongside Heavy and Medium.
- Added a portable prompt preparation guide to all three profiles.

### Changed

- Renamed the project, repository, and profile packages to Tornex while preserving the original Lean v2.0 snapshot as v2.0.0.
- Documented the single-repository, independently installable profile model and the optional Python standard-library checker. The core Markdown/Git workflows remain usable without Python.

### Fixed

- Corrected shared checker path and link handling, deep report-graph traversal, report and architecture reference checks, and test fixture isolation; synchronized checker and test behavior across all three profiles.

### Verification and scope

- The final independent technical review verified all 42 critical scenarios. The 123-scenario historical distribution is 64 VERIFIED, 2 EXCLUDED, and 57 N/A; EXCLUDED and N/A are not passes.
- The final macOS and package review passed for its recorded scope. All 59 packaged files matched the recorded source, manifest, and clean-extraction hashes. This release does not claim a 132/132 result or a complete macOS test-suite run.
- The controlled Light/Medium comparison completed 4/4 runs for one synthetic task, with two runs per profile. This is descriptive evidence only; it does not establish general performance or token savings.
- No new Linux validation was performed. The earlier Debian 13 smoke result remains historical preliminary evidence. Windows was not validated for this release and is not a v2.1.0 release gate.

## [2.0.0] - 2026-12-07

### Archived

- Original Lean v2.0 Heavy and Medium snapshot at commit 278af1c349a7f0807c62e12520eb69887ee925ad.
- Historical benchmark report and checked-in summary data. The report's validation results refer to implementation commit 526b35647e091d93ce9aaa7a983a68baa3d21515, not a fresh run of the v2.0.0 tag.

The release archive is available at https://github.com/FurkanTornado/tornex/releases/tag/v2.0.0.
