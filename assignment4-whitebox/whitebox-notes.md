# White-box testing notes: Section 6 (Aryan)

## Environment
- OS / Python version / pytest and coverage versions: Windows (win32), Python 3.14.7, pytest 9.2.0, pytest-cov 7.1.0 (config: setup.cfg)
- Branch and commit measured: a4/aryan-whitebox, created from origin/a4/matthew-preview-mode @ 1ae65ca (preview mode only, no album mode yet)
- Date of run: 2026-11-29
- Preview tests: test/plugins/test_titlecase_preview.py, 38 passed in 2.65s

## Class selected (POT-125)
- Class: TitlecasePlugin (beetsplug/titlecase.py), the only class with real logic in the file (PreservedText is a type declaration, complexity 1).
- Radon output (cyclomatic complexity; screenshot: radon-output.png):
  titlecase C (13), titlecase_fields B (9), _preview_item A (4), __init__/preserve/received_info_handler/imported A (3 each); 20 blocks analyzed, average A (2.75)
- Why this class: titlecase() has the highest complexity in the file (13). It has decisions on separators, all-lowercase and all-caps passthrough (each a compound condition), force-lowercase, a replacement loop, the "The artist" rule (compound) and a preserved-phrases loop. titlecase_fields() (9) branches on field type and on whether a value changed. _preview_item() is the method added for preview mode.

## Criterion (POT-126)
- Criterion chosen and why: Branch coverage (which includes statement coverage), measured by coverage.py through pytest-cov with --cov-branch, plus a hand-made MC/DC analysis of the six compound decisions in TitlecasePlugin. Branch coverage is the measured criterion because the tool reports it exactly and anyone can rerun it. It is not enough alone, because a decision like `A and B` can reach both outcomes without any test showing B's own effect.
- Control-flow sketch: titlecase-cfg.puml / titlecase-cfg.png (TitlecasePlugin.titlecase(), complexity 13)
- What the tool can and cannot show: coverage.py reports statement and branch coverage. It does not measure MC/DC, so the MC/DC table below is a manual analysis with each test vector matched to a named test. It is evidence of analysis, not a tool measurement.

## Coverage runs (POT-127)
- Command used: python -m pytest test/plugins/test_titlecase.py test/plugins/test_titlecase_preview.py --cov=beetsplug.titlecase --cov-branch --cov-report=term-missing --cov-report=html
- Run 1: a4/aryan-whitebox @ 1ae65ca (preview mode only, no -a), 50 passed (12 existing + 38 preview); statements 149, missed 0, branches 58, partial 0, cover 100.00%; coverage.py v7.17.5, Python 3.14.7
- Evidence: coverage-baseline-table.png, coverage-baseline-html.png, coverage-baseline-index.png
- Uncovered statements/branches: none in Run 1. The 6 lines coverage.py reports as excluded are all the `if TYPE_CHECKING:` import block (including the blank line shaded with it). These imports exist only for type checkers and do not run at runtime; setup.cfg lists `if TYPE_CHECKING` under `exclude_also` in the coverage settings. No runtime logic is excluded.
- Note: "No contexts were measured" warning comes from the HTML report option and does not affect results.

## Closing gaps (POT-128)
- Missing lines/branches sent to Rami (date, what exactly): [date], MC/DC gap D3 vector 3: a non-empty list whose first item is not a string; needs one test in titlecase_fields.
- Tests added (names, by whom): (pending)
- Final run: (pending, to be rerun on combined -p and -a code)

## MC/DC analysis (manual)
Python's `and` short-circuits, so each `A and B` needs three vectors: both true; A false (B not evaluated); A true and B false.

| ID | Decision | Required vectors | Tests covering them | Status |
|---|---|---|---|---|
| D1 | `not opts.preview and ui.should_write()` | normal run, writing on → True; preview run → False; normal run, writing off → False | test_cli_write, test_normal_command_still_saves_and_respects_tag_write_config[True]/[False], any -p test | Covered |
| D2 | `opts.preview and not matched` | preview, no matches → True; non-preview run → False; preview with matches → False | test_preview_handles_no_matches, test_cli_write, test_preview_handles_multiple_tracks | Covered |
| D3 | `isinstance(init_field, list) and isinstance(init_field[0], str)` | list of strings → True; non-list → False; non-empty list with a non-string first item → False | test_preview_handles_list_fields, test_titlecase_fields, tests with int/str fields. No test for the third vector | GAP (vector 3) |
| D4 | `self.all_lowercase and text.islower()` | option on + lowercase text → True; option off → False; option on + not lowercase → False | test_all_lowercase | Covered |
| D5 | `self.all_caps and text.isupper()` | option on + all-caps text → True; option off → False; option on + not all caps → False | test_all_caps | Covered |
| D6 | `self.the_artist and "artist" in field` | the_artist on + artist field → True; off → False; on + non-artist field → False | test_titlecase_fields, test_cli_write (album field) | Covered |

Result: 5 of 6 decisions fully covered. D3 vector 3 has no test. Branch coverage is still 100%, so this gap is invisible to the measured criterion. It is a coverage finding, not a defect.

## Defects found through coverage-driven checks
- Count: 0 so far. One MC/DC gap found (D3), not a defect. Update after the new test runs.

## Open questions / problems
- Final run must be on the combined -p and -a code; waiting for the album-mode branch (Xuanjia).