# Contributing

Issues and pull requests are welcome. Keep reporting logic standard-library-only;
the existing `requirements.txt` provides IANA time-zone data where needed.
Project-specific rules and state entrypoints are in [AGENTS.md](AGENTS.md).

Before opening a pull request, run:

```bash
python3 -m pip install -r requirements-dev.txt
python3 -m compileall -q skills/computer-usage-summary/scripts tests
python3 -m unittest discover -s tests -v
```

When available, run the repository's static checks as well:

```bash
ruff check skills/computer-usage-summary/scripts tests
git diff --check
```

For manifest/package changes, use the installed host validator when available;
otherwise report it as unavailable and check JSON, referenced paths, and the
skill tree manually. A copied validator path does not prove it is installed.

Do not add real ActivityWatch databases, window titles, browsing history, or
other personal activity records to fixtures, issues, or pull requests.

## Regression lessons by boundary

Before changing a relevant module, search the cases below and their named tests
in `tests/test_activitywatch_summary.py`. Extend the existing regression rather
than copying this guidance into another checklist. These causes were confirmed
during the 2026-11-10 optimization; they are not universal ActivityWatch guarantees.

| Boundary / trigger | Confirmed cause | Prevention and verification | Scope / limitation |
| --- | --- | --- | --- |
| `reports`: multi-day active totals exceeded 24h | A one-day cap was applied to the entire range | Keep daily bounds separate from range totals; run `test_multi_day_summary_preserves_full_range_totals` and `test_dst_fallback_day_is_capped_at_twenty_four_hours` | Current daily DST cap is a product contract, not an assertion that every local day lasts 24h |
| `source`: several devices' buckets coexist | First matching bucket selected a stopped device | Inspect selection before trusting empty-looking output; run `test_latest_activitywatch_buckets_are_selected` | Latest-updated selection is tested; mixed-host pairing and historical-device selection are not established by that test |
| `render` / CLI: unavailable data or invalid threshold | Success-shaped rows assumed required fields; NaN bypassed ordinary numeric comparisons | Verify format-aware unavailable rows and reject non-finite/negative thresholds; run `test_unavailable_report_respects_requested_format`, `test_empty_activitywatch_events_are_unavailable`, `test_invalid_browser_threshold_is_rejected` | Empty-list test does not prove every nonempty payload overlaps the requested range |
| Compatibility wrapper cleanup | An automated unused-import fix removed the `os` compatibility attribute | Preserve intentional exports; run the full suite after mechanical cleanup, especially `test_system_timezone_takes_precedence_over_tz_environment` | Public wrapper import surface, not only direct execution |

For catalog updates, follow the upstream contribution guide and generator.
PR #329 was closed without merge after the maintainer identified an older
hand-copied bundle; PR #693 used a one-line README update instead. Before another
update, compare current upstream/source versions and include only author-owned
inputs. Verify generated artifacts and checks; a passing PR is not a merged PR.
