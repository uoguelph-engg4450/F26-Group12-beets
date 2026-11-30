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
- Criterion chosen and why:
- Control-flow sketch: (file name, once drawn)
- What the tool can and cannot show (branch coverage vs MC/DC):

## Coverage runs (POT-127)
- Command used: python -m pytest test/plugins/test_titlecase.py test/plugins/test_titlecase_preview.py --cov=beetsplug.titlecase --cov-branch --cov-report=term-missing --cov-report=html
- Run 1: a4/aryan-whitebox @ 1ae65ca (preview mode only, no -a), 50 passed (12 existing + 38 preview); statements 149, missed 0, branches 58, partial 0, cover 100.00%; coverage.py v7.17.5, Python 3.14.7
- Evidence: coverage-baseline-table.png, coverage-baseline-html.png, coverage-baseline-index.png
- Uncovered statements/branches: none in Run 1. The 6 lines coverage.py reports as excluded are all the `if TYPE_CHECKING:` import block (lines 16 to 22, including the blank line shaded with it). These imports exist only for type checkers and do not run at runtime, and the project's coverage configuration ([file and section]) excludes them. No runtime logic is excluded.
- Note: "No contexts were measured" warning comes from the HTML report option and does not affect results.

## Closing gaps (POT-128)
- Missing lines/branches sent to Rami (date, what exactly):
- Tests added (names, by whom):
- Final run: [branch/commit], result, evidence file

## Defects found through coverage-driven checks
- Count: 0 so far (Run 1 had nothing uncovered). Update after the final run and the MC/DC analysis.

## Open questions / problems
- Final run must be on the combined -p and -a code; waiting for the album-mode branch (Xuanjia).