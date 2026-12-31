"""Pure-Python unit tests that run without QGIS or Qt.

Run with:
    python3 -m unittest discover -s tests -p 'test_pure_python.py'
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from quick_field_keys import helpers


class FakeLock:
    def __init__(self, checked):
        self.checked = checked

    def isChecked(self):
        return self.checked


class IdentityTests(unittest.TestCase):
    def test_session_key_uses_empty_project_sentinel(self):
        key = helpers.session_key('')
        self.assertTrue(key.startswith('quick_field_keys/navigator/sessions/'))

    def test_session_key_distinguishes_paths(self):
        self.assertNotEqual(helpers.session_key('/a/plan.qgz'),
                            helpers.session_key('/a/other.qgz'))

    def test_source_hash_is_sha256_of_provider_newline_source(self):
        import hashlib
        expected = hashlib.sha256('memory\n한글\0source'.encode()).hexdigest()
        self.assertEqual(helpers.source_hash('memory', '한글\0source'), expected)

    def test_same_text_accepts_only_strings(self):
        self.assertTrue(helpers.same_text('a\0b', 'a\0b'))
        self.assertFalse(helpers.same_text('1', 1))
        self.assertFalse(helpers.same_text('x', None))
        self.assertFalse(helpers.same_text('x', ['x']))


class SessionTests(unittest.TestCase):
    def test_restore_index_prefers_saved_feature_id(self):
        self.assertEqual(helpers.restore_index([9, 4], (4, 0)), 1)

    def test_restore_index_clamps_or_rejects_stale_state(self):
        self.assertEqual(helpers.restore_index([9, 4], (99, 100)), 1)
        self.assertEqual(helpers.restore_index([], (99, 100)), -1)
        self.assertEqual(helpers.restore_index([9, 4], (99, -5)), -1)


class ValidationTests(unittest.TestCase):
    def test_empty_state_fills_defaults_without_problems(self):
        state, problems = helpers.validated_session_state({})
        self.assertEqual(problems, [])
        self.assertEqual(state, {
            'layer_id': '', 'layer_name': '', 'source_hash': '', 'filter': '',
            'sort_field': None, 'ascending': True, 'selected_only': False,
            'selection_snapshot': [], 'selection': [], 'feature_id': None,
            'index': -1, 'zoom_mode': 0, 'scale': 1000, 'auto_zoom': None,
        })

    def test_string_fields_force_text(self):
        state, problems = helpers.validated_session_state({
            'layer_id': 5, 'layer_name': None, 'source_hash': ['x'], 'filter': False,
        })
        self.assertEqual((state['layer_id'], state['layer_name'], state['source_hash'], state['filter']),
                         ('', '', '', ''))
        self.assertEqual(problems, ['layer_id', 'layer_name', 'source_hash', 'filter'])

    def test_sort_field_accepts_only_optional_text(self):
        state, problems = helpers.validated_session_state({'sort_field': 'rank'})
        self.assertEqual((state['sort_field'], problems), ('rank', []))
        state, problems = helpers.validated_session_state({'sort_field': 3})
        self.assertEqual((state['sort_field'], problems), (None, ['sort_field']))
        state, problems = helpers.validated_session_state({'sort_field': None})
        self.assertEqual((state['sort_field'], problems), (None, []))

    def test_boolean_fields_force_bool_and_keep_defaults(self):
        state, problems = helpers.validated_session_state({'ascending': 1, 'selected_only': 'yes'})
        self.assertEqual((state['ascending'], state['selected_only']), (True, False))
        self.assertEqual(problems, ['ascending', 'selected_only'])

    def test_selection_lists_drop_non_integers_with_problem(self):
        state, problems = helpers.validated_session_state({
            'selection': [1, '2', None], 'selection_snapshot': {1},
        })
        self.assertEqual(state['selection'], [1])
        self.assertEqual(state['selection_snapshot'], [])
        self.assertCountEqual(problems, ['selection', 'selection_snapshot'])

    def test_feature_id_and_index_force_integers(self):
        state, problems = helpers.validated_session_state({'feature_id': True, 'index': '3'})
        self.assertEqual((state['feature_id'], state['index']), (None, -1))
        self.assertEqual(problems, ['feature_id', 'index'])
        state, problems = helpers.validated_session_state({'feature_id': None, 'index': 4})
        self.assertEqual((state['feature_id'], state['index'], problems), (None, 4, []))

    def test_zoom_mode_legacy_false_forces_no_zoom(self):
        state, problems = helpers.validated_session_state({'auto_zoom': False})
        self.assertEqual((state['zoom_mode'], state['auto_zoom'], problems), (3, False, []))

    def test_zoom_mode_rejects_out_of_range_and_non_integer(self):
        state, problems = helpers.validated_session_state({'zoom_mode': 2})
        self.assertEqual((state['zoom_mode'], problems), (2, []))
        state, problems = helpers.validated_session_state({'zoom_mode': 9})
        self.assertEqual((state['zoom_mode'], problems), (0, ['zoom_mode']))
        state, problems = helpers.validated_session_state({'zoom_mode': '2', 'auto_zoom': True})
        self.assertEqual((state['zoom_mode'], state['auto_zoom'], problems), (0, True, ['zoom_mode']))
        state, problems = helpers.validated_session_state({'zoom_mode': True})
        self.assertEqual((state['zoom_mode'], problems), (0, ['zoom_mode']))

    def test_scale_range_and_type_fall_back_to_default(self):
        state, problems = helpers.validated_session_state({'scale': 5000})
        self.assertEqual((state['scale'], problems), (5000, []))
        for value in (0, 10 ** 1000, True, None, '1000'):
            with self.subTest(value=value):
                state, problems = helpers.validated_session_state({'scale': value})
                self.assertEqual((state['scale'], problems), (1000, ['scale']))

    def test_auto_zoom_type_and_non_dict_state(self):
        state, problems = helpers.validated_session_state({'auto_zoom': 'no', 'zoom_mode': 1})
        self.assertEqual((state['auto_zoom'], state['zoom_mode'], problems), (None, 1, ['auto_zoom']))
        state, problems = helpers.validated_session_state(['not', 'a', 'dict'])
        self.assertEqual((state, problems), ({}, ['state']))


class ViewTests(unittest.TestCase):
    def test_choose_filters_by_scope_and_prefers_previous(self):
        self.assertEqual(helpers.choose([9, 4], {4}, (9, [4])), ([4], 0))

    def test_choose_falls_back_to_previous_selection(self):
        self.assertEqual(helpers.choose([1, 2, 3], None, (9, [3, 1])), ([1, 2, 3], 2))

    def test_choose_handles_empty_list(self):
        self.assertEqual(helpers.choose([], None, (9, [])), ([], -1))


class ThemeTests(unittest.TestCase):
    def test_theme_index_returns_none_without_themes(self):
        self.assertIsNone(helpers.theme_index(1, -1, []))

    def test_theme_index_wraps_from_no_current_match(self):
        self.assertEqual(helpers.theme_index(1, -1, [False, False]), 0)
        self.assertEqual(helpers.theme_index(-1, -1, [False, False]), 1)

    def test_theme_index_steps_from_current_match(self):
        matches = [False, True, False, True]
        self.assertEqual(helpers.theme_index(1, 1, matches), 2)
        self.assertEqual(helpers.theme_index(1, 3, matches), 0)
        self.assertEqual(helpers.theme_index(-1, 1, matches), 0)


class DraftTests(unittest.TestCase):
    def test_dirty_reports_uniform_and_equal_state(self):
        self.assertFalse(helpers.dirty(True, True))
        self.assertTrue(helpers.dirty(True, False))
        self.assertTrue(helpers.dirty(False, True))

    def test_refresh_fields_keeps_partial_target_field_draft(self):
        rows = {'status': (None, FakeLock(False)), 'note': (None, FakeLock(True))}
        changes = {(1, 'status'): 'preset'}
        self.assertEqual(helpers.refresh_fields([1, 2], rows, (changes, {'status'})), set())

    def test_refresh_fields_releases_fully_covered_draft(self):
        rows = {'status': (None, FakeLock(False))}
        changes = {(1, 'status'): 'a', (2, 'status'): 'b'}
        self.assertEqual(helpers.refresh_fields([1, 2], rows, (changes, {'status'})), {'status'})

    def test_applicable_fields_skips_locked_and_unchanged(self):
        rows = {'status': (None, FakeLock(False)), 'note': (None, FakeLock(True))}
        self.assertEqual(helpers.applicable_fields(rows, {'status', 'note'}), ['status'])


if __name__ == '__main__':
    unittest.main()
