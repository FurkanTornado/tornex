# Optional Light checker

`check_light.py` is an optional, standard-library helper. Tornex Light's Markdown/Git workflow does not require Python or this checker. Run it only on a trusted, symlink-free project root.

From that project root, run:

```sh
python3 -B scripts/check_light.py .
```

The checker reads Markdown files below the explicit root and checks simple inline links such as `[guide](docs/guide.md)` and `[guide](<docs/Guide notes.md>)`. It does not access the network or write files. It ignores `.git/` and `.tornex-dev/`, rejects symlinks in the scanned tree before reading Markdown, and fails closed when the platform lacks safe descriptor-relative file access.

External URLs, reference-style links, HTML links, full Markdown parsing, and anchor existence are outside its scope. A missing local target or a link path that leaves the selected root produces a non-zero result. Validation tests use disposable synthetic fixtures only:

```sh
find . -type l -print
python3 -B -m unittest discover -s scripts -p 'test_*.py'
```

Run the test command only when the source-tree precheck prints no symlinks. The suite does not scan a real project or user data.
