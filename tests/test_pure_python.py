"""Pure-Python unit tests that run without QGIS or Qt.

Run with:
    python3 -m unittest discover -s tests -p 'test_pure_python.py'
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from quick_field_keys import (
    rust_drafts,
    rust_identity,
    rust_session,
    rust_themes,
    rust_view,
)


class FakeLock:
    def __init__(self, checked):
        self.checked = checked

    def isChecked(self):
        return self.checked


class IdentityTests(unittest.TestCase):
    def test_session_key_uses_empty_project_sentinel(self):
        key = rust_identity.session_key('')
        self.assertTrue(key.startswith('quick_field_keys/navigator/sessions/'))

    def test_session_key_distinguishes_paths(self):
        self.assertNotEqual(rust_identity.session_key('/a/plan.qgz'),
                            rust_identity.session_key('/a/other.qgz'))

    def test_source_hash_is_sha256_of_provider_newline_source(self):
        import hashlib
        expected = hashlib.sha256('memory\n한글\0source'.encode()).hexdigest()
        self.assertEqual(rust_identity.source_hash('memory', '한글\0source'), expected)

    def test_same_text_accepts_only_strings(self):
        self.assertTrue(rust_identity.same_text('a\0b', 'a\0b'))
        self.assertFalse(rust_identity.same_text('1', 1))
        self.assertFalse(rust_identity.same_text('x', None))
        self.assertFalse(rust_identity.same_text('x', ['x']))


class SessionTests(unittest.TestCase):
    def test_zoom_mode_legacy_false_forces_no_zoom(self):
        self.assertEqual(rust_session.zoom_mode(0, False), 3)

    def test_zoom_mode_rejects_out_of_range_and_non_integer(self):
        self.assertEqual(rust_session.zoom_mode(2, None), 2)
        self.assertEqual(rust_session.zoom_mode(9, None), 0)
        self.assertEqual(rust_session.zoom_mode('2', True), 0)

    def test_scale_falls_back_outside_range(self):
        self.assertEqual(rust_session.scale(5000), 5000)
        self.assertEqual(rust_session.scale(0), 1000)
        self.assertEqual(rust_session.scale(10 ** 1000), 1000)

    def test_restore_index_prefers_saved_feature_id(self):
        self.assertEqual(rust_session.restore_index([9, 4], (4, 0)), 1)

    def test_restore_index_clamps_or_rejects_stale_state(self):
        self.assertEqual(rust_session.restore_index([9, 4], (99, 100)), 1)
        self.assertEqual(rust_session.restore_index([], (99, 100)), -1)
        self.assertEqual(rust_session.restore_index([9, 4], (99, -5)), -1)


class ViewTests(unittest.TestCase):
    def test_choose_filters_by_scope_and_prefers_previous(self):
        self.assertEqual(rust_view.choose([9, 4], {4}, (9, [4])), ([4], 0))

    def test_choose_falls_back_to_previous_selection(self):
        self.assertEqual(rust_view.choose([1, 2, 3], None, (9, [3, 1])), ([1, 2, 3], 2))

    def test_choose_handles_empty_list(self):
        self.assertEqual(rust_view.choose([], None, (9, [])), ([], -1))


class ThemeTests(unittest.TestCase):
    def test_theme_index_returns_none_without_themes(self):
        self.assertIsNone(rust_themes.theme_index(1, -1, []))

    def test_theme_index_wraps_from_no_current_match(self):
        self.assertEqual(rust_themes.theme_index(1, -1, [False, False]), 0)
        self.assertEqual(rust_themes.theme_index(-1, -1, [False, False]), 1)

    def test_theme_index_steps_from_current_match(self):
        matches = [False, True, False, True]
        self.assertEqual(rust_themes.theme_index(1, 1, matches), 2)
        self.assertEqual(rust_themes.theme_index(1, 3, matches), 0)
        self.assertEqual(rust_themes.theme_index(-1, 1, matches), 0)


class DraftTests(unittest.TestCase):
    def test_dirty_reports_uniform_and_equal_state(self):
        self.assertFalse(rust_drafts.dirty(True, True))
        self.assertTrue(rust_drafts.dirty(True, False))
        self.assertTrue(rust_drafts.dirty(False, True))

    def test_refresh_fields_keeps_partial_target_field_draft(self):
        rows = {'status': (None, FakeLock(False)), 'note': (None, FakeLock(True))}
        changes = {(1, 'status'): 'preset'}
        self.assertEqual(rust_drafts.refresh_fields([1, 2], rows, (changes, {'status'})), set())

    def test_refresh_fields_releases_fully_covered_draft(self):
        rows = {'status': (None, FakeLock(False))}
        changes = {(1, 'status'): 'a', (2, 'status'): 'b'}
        self.assertEqual(rust_drafts.refresh_fields([1, 2], rows, (changes, {'status'})), {'status'})

    def test_applicable_fields_skips_locked_and_unchanged(self):
        rows = {'status': (None, FakeLock(False)), 'note': (None, FakeLock(True))}
        self.assertEqual(rust_drafts.applicable_fields(rows, {'status', 'note'}), ['status'])


if __name__ == '__main__':
    unittest.main()
