# Beets

Beets is a music library manager that catalogs audio, improves metadata, and
provides tools for organizing and accessing a music collection. The original
[upstream README](README.rst) is preserved, including its feature list,
installation guidance, contribution information, support links, and credits.

## ENGG 4450 — Group 12 Final Project

### 1. Project Overview

Our team extended the Beets music library application over four project phases:

| Phase | Work completed |
| --- | --- |
| 1 | Reverse engineering and UML architecture analysis. |
| 2 | Fixing Issue #7070 (synchronized lyrics) and Issue #6770 (Tidal search limits). |
| 3 | Requirements analysis for Issue #6285 (titlecase preview and album mode). |
| 4 | Implementing and verifying preview mode (`-p`), album mode (`-a`), and their combined operation. |

### 2. Installation and Dependencies

Prerequisites: Git and Python **3.10–3.14**, as specified in
[pyproject.toml](pyproject.toml). Python 3.13 was used for the Windows verification
below. Run these commands in **Windows PowerShell** to install the tagged source:

```powershell
git clone --branch final-release https://github.com/uoguelph-engg4450/F26-Group12-beets.git
cd F26-Group12-beets
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade "pip>=25.1"
python -m pip install -e ".[titlecase,lyrics,tidal]"
```

The clone checks out the release in detached HEAD state. If the Python launcher
is unavailable, use `python -m venv .venv` with a supported Python on PATH. If
PowerShell blocks activation, use `.\.venv\Scripts\python.exe` in place of
`python` and `.\.venv\Scripts\beet.exe` in place of `beet` throughout this guide.

The editable installation installs Beets and its declared runtime dependencies;
the extras add the titlecase, lyrics, and Tidal plugin dependencies. Install the
repository's test dependency group (including pytest, pytest-cov, and mocking
libraries) from the repository root:

```powershell
python -m pip install --group test
python -m pip check
beet version
beet help
```

`test` is a dependency group, not a package extra. The `--group` option requires
[pip 25.1 or newer](https://pip.pypa.io/en/stable/user_guide/#dependency-groups).
These pip commands use the requirements in `pyproject.toml`; the repository also
provides [uv.lock](uv.lock) and a uv workflow in
[CONTRIBUTING.rst](CONTRIBUTING.rst).

### 3. Plugin Configuration

Run `beet config -p` to locate your configuration file and `beet config -e` to
edit it. On Windows, the default is `%APPDATA%\beets\config.yaml`. Merge this
example with your configuration, retaining any other enabled plugins:

```yaml
plugins:
  - titlecase

titlecase:
  auto: false
  fields: [title, artist, album, albumartist]
  preserve: [DJ, AC/DC]
  force_lowercase: false
  small_first_last: true
  the_artist: true

import:
  write: false
```

`fields` explicitly selects metadata to capitalize; its default is empty, which
produces no changes. `auto: false` makes titlecasing a manual operation. With
`import.write: false`, applying changes saves library metadata without changing
audio tags. Set it to `true` if applied changes should also write tags. Preview
never saves metadata or writes tags, regardless of this setting.

Confirm setup with `beet titlecase --help`. To populate a library using existing
tags without copying or moving files, run:

```powershell
beet import -A -C -M -W "C:\Music\Sample Album"
beet list
```

Replace the sample path with an existing audio folder. See the
[configuration reference](docs/reference/config.rst) for library and music
directory settings.

### 4. Running Our Implemented Features

Run commands in the activated environment. `[QUERY]` is an optional Beets query;
replace it with a filter such as `"album:kind of blue"`, or omit it to select all
tracks or albums. Do not type the brackets. Put `-p` **after** `titlecase`;
Beets' global `-p` has a different meaning (plugin selection).

| Command | Expected behavior |
| --- | --- |
| `beet titlecase -p [QUERY]` | Preview configured track fields, showing original and proposed values without saving. |
| `beet titlecase -a [QUERY]` | Capitalize configured album fields and save album metadata. |
| `beet titlecase -a -p [QUERY]` | Preview album field changes without saving album or track metadata or writing tags. |
| `beet titlecase [QUERY]` | Capitalize configured fields on matching tracks and save library metadata. |

`--preview` and `--album` are the long options. Album mode propagates changed
album metadata, such as `album` and `albumartist`, to associated tracks through
`Album.store(inherit=True)`. Track-only fields such as `title` and `artist` are
not processed in album mode. Apply track mode separately to capitalize them.
Applied tag writes follow `import.write`; files are not moved.

For example, if a matching track has title `in a silent way`:

```powershell
beet titlecase -p "title:in a silent way"
# Shows: title: 'in a silent way' -> 'In a Silent Way'
beet list -f '$title' "title:in a silent way"
# Still shows: in a silent way
beet titlecase "title:in a silent way"
beet list -f '$title' "title:in a silent way"
# Now shows: In a Silent Way
```

Preview identifies each matching record and prints `No changes.` when its
configured fields already have the expected capitalization. An unmatched track
preview prints `No matching tracks.`; album mode prints `No matching albums.`

### 5. Phase 2 Bug Fixes

- **Issue #7070:** `LRCLyrics.verify_synced_lyrics()` in
  [beetsplug/lyrics.py](beetsplug/lyrics.py) strips trailing whitespace for
  validation, then checks the last timestamp against the duration. Valid
  synchronized lyrics ending in blank lines or whitespace are accepted without
  falling back to plain lyrics; the original lyrics are returned unchanged.
- **Issue #6770:** Album and track query searches in
  [beetsplug/tidal/__init__.py](beetsplug/tidal/__init__.py) respect the configured
  `search_limit`, request only the remaining candidate allowance, and stop
  issuing queries once the limit is reached. Direct barcode/ISRC lookups retain
  their existing early-return behavior.

### 6. Running Automated Tests

Run from the repository root after installing test dependencies. Individual
titlecase suites:

```powershell
python -m pytest test/plugins/test_titlecase.py -q -o cache_dir=.reports/pytest-cache
python -m pytest test/plugins/test_titlecase_preview.py -q -o cache_dir=.reports/pytest-cache
python -m pytest test/plugins/test_titlecase_album_review.py -q -o cache_dir=.reports/pytest-cache
```

Run all three together with statement and branch coverage using pytest-cov:

```powershell
python -m pytest test/plugins/test_titlecase.py test/plugins/test_titlecase_preview.py test/plugins/test_titlecase_album_review.py --cov=beetsplug.titlecase --cov-branch --cov-report=term-missing --cov-report=html:.reports/titlecase-html -q -o cache_dir=.reports/pytest-cache
```

Open `.reports/titlecase-html/index.html` after the command finishes. Coverage
applies to the titlecase module, not the entire repository. [setup.cfg](setup.cfg)
configures coverage data and JUnit output under `.reports/`; the cache override
also keeps pytest's cache inside the repository on Windows.

Phase 2 focused regressions and complete plugin suites:

```powershell
python -m pytest test/plugins/test_lyrics.py::TestLRCLyrics -q -o cache_dir=.reports/pytest-cache
python -m pytest test/plugins/test_tidal.py -k search_limit -q -o cache_dir=.reports/pytest-cache
python -m pytest test/plugins/test_lyrics.py test/plugins/test_tidal.py -q -o cache_dir=.reports/pytest-cache
```

The normal lyrics run skips live source checks marked `on_lyrics_update` unless
`LYRICS_UPDATED=true`. The focused whitespace regressions run without enabling
those network checks.

**Recorded Phase 4 evidence:** The team's reported **71 passing titlecase tests**
are supported by [Rhys's review evidence](rhys-review-evidence/README.txt) and
[recorded pytest output](rhys-review-evidence/pytest.txt), collected on macOS,
Python 3.12.14, at revision `d47b03f` before final integration.

**Rerun for this README (2 December 2026):** On Windows, Python 3.13.3,
pytest 9.1.1, at final integrated commit `c6e3e26`, the combined titlecase run
passed **71 tests**, with **100.00% statement and branch coverage** of
`beetsplug/titlecase.py` (173 statements, 70 branches). The full lyrics and Tidal
selection passed **217 tests**, with **16 skipped** live lyrics-source checks
and six pytest fixture deprecation warnings. The focused commands also passed:
**27 lyrics tests** and **3 Tidal search-limit tests**. No failures occurred.

Verification used the existing `.venv`: `pip check`, `beet version`, and titlecase
CLI help also passed. A fresh clone, virtual environment creation/activation,
pip upgrade, and dependency installation were not rerun. The installed pip was
25.0.1, so `pip install --group test` was not executable there without the
documented upgrade. Installation instructions were checked against project
metadata and pip documentation. The full repository test suite was not run.

### 7. Final Release

The annotated **`final-release`** tag resolves to
[`c6e3e263c1908c7f72ac29105fa815dfc38486e9`](https://github.com/uoguelph-engg4450/F26-Group12-beets/commit/c6e3e263c1908c7f72ac29105fa815dfc38486e9)
(`final merge then tag`, 1 December 2026). It matches the inspected HEAD and
includes both titlecase modes, their tests, and the Phase 2 fixes. The package
version remains **2.14.1**.

View the [tagged source](https://github.com/uoguelph-engg4450/F26-Group12-beets/tree/final-release).
A separately published GitHub Release could not be confirmed because the release
page was inaccessible during verification. Verify a checkout locally with:

```powershell
git show --no-patch final-release
git rev-parse HEAD 'final-release^{commit}'
```

The two hashes match for the inspected delivery; adding this README in a later
commit does not change the release tag.

### 8. Team and Course Information

**University of Guelph · ENGG*4450 — Software Engineering · Group 12 · Fall 2026**

Members, as listed in [ENGG4450-GROUP-INFO.md](ENGG4450-GROUP-INFO.md):
Ahmedjamil Karim, Aryan Duggal, Rhys Grover, Frank Zombre, Bashar Shaaban,
Xuanjia Peng, Matthew Francavilla, and Rami Dalati.

### 9. Project Documentation

- [Phase 1 architecture report](assignment1-analysis/REPORT.md) and
  [UML model index](assignment1-analysis/MODEL-INDEX.md).
- [Titlecase plugin documentation](docs/plugins/titlecase.rst),
  [lyrics documentation](docs/plugins/lyrics.rst), and
  [Tidal documentation](docs/plugins/tidal.rst). The titlecase manual covers
  track mode and preview; this README also documents integrated album mode.
- [Titlecase source](beetsplug/titlecase.py),
  [existing tests](test/plugins/test_titlecase.py),
  [preview tests](test/plugins/test_titlecase_preview.py), and
  [album review tests](test/plugins/test_titlecase_album_review.py).
- [Lyrics tests](test/plugins/test_lyrics.py) and
  [Tidal tests](test/plugins/test_tidal.py).
- Phase 4 [preview implementation report](A4_MATTHEW_IMPLEMENTATION.md) and
  [testing handoff](A4_PREVIEW_TEST_HANDOFF.md) (historical preview-only scope).
- Phase 4 [white-box analysis](assignment4-whitebox/whitebox-notes.md),
  [manual test results](docs/phase4/manual-test-results.csv),
  [defect log](docs/phase4/defect-log.csv), and
  [review findings](rhys-review-evidence/review-findings.txt).

No standalone combined final report file was found in the repository; the
available implementation reports and verification evidence are linked above.

## Upstream Beets Resources

Beets supports metadata lookup, album art, lyrics, audio conversion, duplicate
detection, and an extensible plugin system. See the preserved
[upstream README](README.rst), [installation guide](docs/guides/installation.rst),
[contributor guide](CONTRIBUTING.rst), and [MIT license](LICENSE).
Beets was created by Adrian Sampson with contributions from its community.
The [Beets website](https://beets.io/) provides upstream documentation and links
to support and development resources.
