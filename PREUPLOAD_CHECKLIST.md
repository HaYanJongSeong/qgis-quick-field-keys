# QGIS repository pre-upload checklist

## 2.0.0 release record (2026-11-17, recorded 2026-11-28)

The sections below describe 1.7.9 and earlier. This is the record for the published 2.0.0.

- Source: commit `e2a427743eda4d07ab53760b986fc9103f0af4b6`, tag `v2.0.0`, Python-only.
- Tests: `tests/run_python_qgis.py` ran `test_python_ui_lifecycle.py`, `test_python_policies.py`,
  `test_qgis.py`, `test_navigation.py`, `test_optimization.py`, `test_bulk_reads.py` on Windows with
  QGIS 4.2.3 / Qt 6.11 / PyQt 6.11. Result: pass.
- Build: `build_release.py` produced `quick_field_keys_2.0.0.zip`, 68,105 bytes, SHA-256
  `d2258322b8de1c13d71d2b3f8cbabd7c5eb6237786ec0b8b6aaee0d112dd3d1d`. The archive holds 30 entries
  under a single `quick_field_keys/` top level, with no compiled files or backups.
- Portal: uploaded 2026-11-17; the version page reported `Approved yes` when checked on 2026-11-28.
  The portal's security/Qt6 scan output is not stored in this repository.
- Re-verification: `release/2.0.0.json` records the archive hash and every entry's hash;
  `tools/verify_release.py` checks a downloaded archive against it and reported `RESULT OK`.
- **Not done for 2.0.0:** QGIS 3.44 LTR, Linux/macOS, physical keyboard use, Plugin Manager
  installation, large real-world layers, and any user acceptance testing. Do not claim them.

## 1.7.9 release checks (2026-11-12)

- Update existing plugin **6547**, `quick_field_keys`; do not create a new listing.
- Include whole-map-theme cycling, applied-preset form synchronization, the two verified lookup optimizations and `map_themes.py` in the installation ZIP. Retain designated-layer writes, locks, captured drafts, feature Undo and manual layer-wide Save.
- The tested runtime source passed all three regression scripts, nine focused tests, actual Qt Alt+Up/Down and Alt+1 key events, and temporary GeoPackage save/reopen checks on Windows with QGIS 4.2.3 / Qt 6.11 / PyQt 6.11. Final release gates must run against the 1.7.9 candidate and compare the packaged modules with that tested source.
- The wrapper exits with `os._exit(0)` only after test return. Normal teardown is not verified. QGIS 3.44 LTR support is retained but not retested for 1.7.9. Linux/macOS execution, physical-keyboard use and Plugin Manager installation are not verified in this release.
- Korean 1.7.9 notes completed the actual humanize-korean light path, modality/comma restoration checks and structural gate. Gate exit 0; character change rate 0.2%, five commas removed, self-check 6/6. Numbers, conditions, warnings and headings are unchanged. No manual substitute was used. The conservative result is grade B; deeper `--strict` review is optional, not silently performed.
- Build a fresh `quick_field_keys_1.7.9.zip`; preserve existing release archives. Check CRC, a single top-level package, metadata version/range, all six Python modules, source-byte equality, licenses, size and absence of compiled files or backups. Keep generated ZIPs out of Git.
- Publish the matching source, `v1.7.9` tag and exact ZIP on GitHub before submitting that ZIP to QGIS. Recheck public source/download equality and version absence immediately before submission.
- Use the existing authenticated add-version page. Review all portal checklist statements and leave every security rule enabled. Verify receipt, security results, Qt6 results and administrator approval separately; submission does not imply approval.
- Do not restart the user's QGIS, replace live editing methods, save or discard their project edits during publication. Disk changes take effect on the next user-controlled launch.

## Historical 1.7.8 review (2026-10-16)

- Update the existing plugin **6547**, not a new plugin listing.
- The caller directly verified both regression scripts and the temporary GeoPackage navigation/Save/reopen check on Windows with QGIS 4.2.2 / Qt 6.11 before publication. The standalone test runner hangs during teardown; its wrapper exits with `os._exit(0)` only after test return. This is not a clean teardown pass.
- QGIS 3.44 LTR support is retained. No QGIS 3 runtime is currently available, so 1.7.8 was not retested on QGIS 3.44. All QGIS 3 test claims below refer to 1.7.7.
- Navigation applies captured drafts to the edit buffer without committing. Validation, lock and write failures retain input and block movement. Save remains layer-wide, including other tools' edits; saved edits cannot be restored by feature Undo.
- Rebuild the installation ZIP in a new temporary output directory after documentation changes. Preserve the existing Downloads ZIP. Check CRC, required metadata, source-byte equality and absence of compiled files before publication.
- GitHub publication and public ZIP/README verification are tracked separately from QGIS submission.
- The initial publishing attempt recorded a browser-helper/port blocker. This is historical, not a current submission block: the public 1.7.8 version page was rechecked on 2026-11-12 and reports Approved: yes. This approval is not evidence for 1.7.9 or a fresh security/Qt6 scan.
- The 1.7.8 Korean notes received limited manual style editing and meaning comparison using humanize-korean rules. The formal pipeline and quantitative gates were not run for that version. The 1.7.9 formal run above supersedes this method for current release notes.

## Historical 1.7.7 review

Release reviewed: **1.7.7**, on **2026-10-07**. This release adds QGIS 3.44 LTR / Qt5 compatibility and retains QGIS 4 / Qt6 support.

The authenticated add-version form for plugin **6547** was inspected in the existing
browser session. All six checklist statements were reviewed. The 68 mandatory
security rules and all 61 skippable rules remain enabled; no security rule is bypassed.

| Official checklist item | Review result |
| --- | --- |
| Correct ZIP structure, including metadata.txt and __init__.py in a top-level folder | Verified: a single `quick_field_keys/` folder; required files are present. |
| Non-empty public source repository matching the ZIP, without compiled files | Verified locally by byte comparison; the repository is public. No ZIP or compiled files are committed. |
| Meaningful description written in English | Verified: English comes first in `description` and `about`, followed by Korean. README and button tooltips are bilingual; source comments are English. |
| Public, valid homepage, tracker and repository URLs | Public GitHub README, source repository and enabled issue tracker are configured. |
| This version has been tested with QGIS and works as expected | Both regression scripts and a temporary GeoPackage plugin Save/reopen check passed in standalone QGIS Python on Windows with QGIS 3.44.15 / Qt 5.15.13 / PyQt 5.15.11 and QGIS 4.2.2 / Qt 6.11 / PyQt 6.11. The temporary QGIS 3 runtime was extracted without installation; existing profiles and projects were not changed. Physical keyboard input and Plugin Manager installation remain manual checks. |
| Consent to email contact and ongoing maintenance correspondence | The maintainer supplied `kjs4075@live.com`, previously submitted this plugin and authorized the latest upload. The portal reports Email confirmed. Mailbox delivery has not been tested. |

## Additional publishing requirements

- GPL-3.0-or-later metadata and full GPL v3 license text are included.
- The package is below the 25 MB limit and contains no binaries or external dependencies.
- Navigation design attribution and the original FeatureNavEd MIT license are included.
- Compatibility and restrictions are documented: QGIS 3.44 LTR and QGIS 4.2+ in the 4.x series;
  Windows/QGIS 3.44.15 and 4.2.2 tested; Linux and macOS unverified; earlier QGIS 3 releases unsupported.
- Runtime code does not make network requests or require credentials.
- The official server's scan and manual approval status must be verified after submission; submission is not approval.
- English code comments and a self-contained memory test are provided.
- The plugin currently uses the Plugins menu; the publishing guide recommends
  the domain-specific Vector menu, but this is a recommendation rather than a checklist requirement.

## Manual test before submission

1. Install `quick_field_keys_1.7.7.zip` using **Install from ZIP** and restart QGIS.
2. Use a disposable layer, not production data. Configure all nine presets.
3. Select two features out of three. Try each Alt+1 through Alt+9 shortcut.
4. Confirm only selected features change and QGIS does not save automatically.
5. Undo a change, clear the selection and check that a shortcut makes no changes.
6. Restart QGIS and confirm presets are retained.
7. Confirm the contact mailbox is monitored and accept the maintenance commitment.
8. Test navigator sorting, manual filter refresh, captured selection, zoom and previous-view history.
9. Test inline column editing, locks, the feature-save icon, grouped feature Undo and both shortcut application modes.
10. Test the shortcut-settings gear, remapping and persistence. Disable FeatureNavEd for overlapping navigation keys.
11. Activate another QGIS layer and confirm preset writes still affect only the navigator's designated target.
12. Confirm the disk button saves all target-layer edits, including external edits, and leaves editing enabled. Saved changes must not be restored by feature Undo.
13. Test the bulb button and automatic flashes, including No zoom mode and empty selections.

## Runtime checks completed for 1.7.7 on both QGIS versions

- Selected-feature preset writes, type/NULL conversion and failed-operation rollback.
- Navigator order, wrap-around, previous-view history, CRS zoom and manual-only filter evaluation.
- Inline modified-field tracking, visible columns, persistent locks and save/Undo icon order.
- Grouped feature Undo, focus/flash calls, conflict protection, atomic retry and edit-session/save boundaries.
- Shortcut configuration, duplicate/external conflicts, registration-failure rollback and settings persistence.
- Designated-target behavior independent of active layer or hidden panel state.
- Explicit Save activation for immediate, staged, form and external edits; commit failure retention and saved Undo boundaries.
- Manual multi-selection flash and automatic navigation flash, including No zoom; empty selection and shortcut remapping.

## Packaging checks for 1.7.7

- Check ZIP CRC, metadata, source-file equality and absence of compiled files before uploading.
- Check the README screenshots and identify test fields/bindings as examples.
- Run im-not-ai v2.3.2 text metrics and change-rate checks without installing it globally.

## Sources

- https://plugins.qgis.org/plugins/add/
- https://plugins.qgis.org/docs/publish
- https://plugins.qgis.org/docs/approval
- https://github.com/qgis/QGIS-Plugins-Website/blob/master/qgis-app/plugins/templates/plugins/form_snippet.html
- https://github.com/qgis/QGIS-Plugins-Website/blob/master/qgis-app/plugins/templates/plugins/plugin_upload.html
