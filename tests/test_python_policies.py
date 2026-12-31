"""Python policy edge cases, run through run_python_qgis.py."""
import hashlib
import json
import sys
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace

from qgis.core import NULL, QgsFeature, QgsVariantUtils, QgsVectorLayer
from qgis.gui import QgsMapCanvas
from qgis.PyQt.QtWidgets import QToolButton
from support import MemorySettings

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
core = import_module('quick_field_keys.rust_core')
helpers = import_module('quick_field_keys.helpers')
navigation = import_module('quick_field_keys.navigation')
shortcut_config = import_module('quick_field_keys.shortcuts')

# Given real selected features, staging must preserve the edit buffer and targets.
layer = QgsVectorLayer('Point?field=status:string', 'Pending values', 'memory')
feature = QgsFeature(layer.fields())
feature.setAttributes(['original'])
assert layer.dataProvider().addFeatures([feature])[0]
fid = next(layer.getFeatures()).id()
layer.selectByIds([fid])
active = [layer]
messages = []
canvas = QgsMapCanvas()
bar = SimpleNamespace(pushWarning=lambda *args: messages.append(args),
                      pushSuccess=lambda *args: messages.append(args))
iface = SimpleNamespace(activeLayer=lambda: active[0], messageBar=lambda: bar,
                        setActiveLayer=lambda value: active.__setitem__(0, value),
                        mapCanvas=lambda: canvas)
plugin_module = import_module('quick_field_keys.plugin')
plugin = plugin_module.QuickFieldKeys(iface)
assert plugin._sanitize_preset('bad', {'field': 1}) is None
assert plugin._sanitize_preset('bad', {'null': 'yes'}) is None
assert plugin._sanitize_preset('ok', {'value': None, 'field': 'status'}) == {'value': '', 'field': 'status'}
assert plugin._sanitize_preset('bad', 'not a dict') is None
plugin.immediate = False
plugin.presets = {'1': {'field': 'status', 'null': True},
                  '2': {'field': 'status', 'value': 'second'}}
plugin.apply('1')
plugin.apply('2')
assert plugin.pending_changes == {(fid, 'status'): 'second'}
assert layer.getFeature(fid)['status'] == 'original' and not layer.isEditable()
assert plugin.undo_edit(layer)
assert not plugin.pending_changes and not plugin.pending_targets
assert layer.getFeature(fid)['status'] == 'original'
plugin.apply('1')
other = QgsVectorLayer('Point?field=status:string', 'Other target', 'memory')
feature = QgsFeature(other.fields())
feature.setAttributes(['untouched'])
assert other.dataProvider().addFeatures([feature])[0]
other.selectByIds([next(other.getFeatures()).id()])
active[0] = other
plugin.apply('2')
assert plugin.pending_layer is layer and plugin.pending_changes == {(fid, 'status'): None}
assert next(other.getFeatures())['status'] == 'untouched'
assert plugin.apply_pending()
assert QgsVariantUtils.isNull(layer.getFeature(fid)['status'])
assert next(layer.dataProvider().getFeatures())['status'] == 'original'
assert not plugin.pending_changes and not plugin.pending_undo and plugin.pending_layer is None
layer.rollBack()
plugin.unload()
print('PASS: staged NULL/repeated targets, grouped Undo, foreign-layer rejection, apply without file save', flush=True)

assert core.same_value(NULL, None)
assert core.same_value(0, False)
assert not core.same_value(0, None)
assert core.same_value(2 ** 100, 2 ** 100)
assert not core.same_value(float('nan'), float('nan'))
assert core.navigation_step(-1, -1, 4) == 3
assert core.navigation_step(3, 1, 4) == 0
assert core.navigation_step(0, 1, 0) is None
assert core.locked_names('["status", 1, null]') == {'status'}
assert core.locked_names('{"status": true}') == set()
assert core.locked_names('broken') == set()
print('PASS: NULL, zero, unbounded integers, empty navigation, malformed locks', flush=True)

assert helpers.same_text('a\0b', 'a\0b')
assert not helpers.same_text('1', 1)
assert helpers.source_hash('memory', '한글\0source') == hashlib.sha256('memory\n한글\0source'.encode()).hexdigest()
assert helpers.session_key('') == 'quick_field_keys/navigator/sessions/' + hashlib.sha256(b'__unsaved_project__').hexdigest()
state = json.loads(json.dumps(navigation.session_state(
    'id', '한글', 'hash', '', None, True, [9, 4], -1,
    [4], False, [9, 4, 9], 3, 1000), ensure_ascii=False))
assert state['feature_id'] is None and state['selection_snapshot'] == [4, 9]
assert state['layer_name'] == '한글' and state['selection'] == [4]
assert helpers.restore_index([], (99, 100)) == -1
assert helpers.restore_index([9, 4], (4, 0)) == 1
assert helpers.restore_index([9, 4], (99, 100)) == 1
assert helpers.validated_session_state({'auto_zoom': False})[0]['zoom_mode'] == 3
assert helpers.validated_session_state({'scale': 10 ** 1000})[0]['scale'] == 1000
assert helpers.choose([9, 4], {4}, (9, [4])) == ([4], 0)
assert helpers.choose([], None, (9, [])) == ([], -1)
assert helpers.theme_index(1, -1, []) is None
assert helpers.theme_index(-1, -1, [False, False]) == 1
print('PASS: exact identities, Unicode session schema, stale/ambiguous/empty restoration', flush=True)

locked = QToolButton()
locked.setCheckable(True)
locked.setChecked(True)
unlocked = QToolButton()
rows = {'status': (None, unlocked), 'note': (None, locked)}
assert helpers.refresh_fields([1, 2], rows, ({(1, 'status'): 'preset'}, {'status'})) == set()
assert helpers.refresh_fields([1, 2], rows, ({(1, 'status'): 'a', (2, 'status'): 'b'}, {'status'})) == {'status'}
assert helpers.applicable_fields(rows, {'status', 'note'}) == ['status']
assert not helpers.dirty(True, True) and helpers.dirty(False, True)
base_shortcuts = {name: value for name, (_, value) in shortcut_config.ACTIONS.items()}
assert shortcut_config.normalized(base_shortcuts)['preset_1'] == 'Alt+1'
try:
    shortcut_config.normalized(dict(base_shortcuts, preset_2='Alt+1'))
    raise AssertionError('Duplicate shortcut must be rejected')
except ValueError:
    pass
print('PASS: partial-draft protection, locks, rejection policies, duplicate shortcut ownership', flush=True)

shortcut_defaults = shortcut_config.normalized(base_shortcuts)
MemorySettings.reset()
assert shortcut_config.load(MemorySettings()) == shortcut_defaults
for raw in ('{broken', '[]', '"Alt+1"', 'null', '123'):
    MemorySettings.reset({'quick_field_keys/shortcuts': raw})
    assert shortcut_config.load(MemorySettings()) == shortcut_defaults, raw
MemorySettings.reset({
    'quick_field_keys/shortcuts': json.dumps({'preset_1': 'F1', 'unknown': 'Alt+X'}),
})
loaded = shortcut_config.load(MemorySettings())
assert loaded['preset_1'] == 'F1'
assert loaded['preset_2'] == shortcut_defaults['preset_2']
assert set(loaded) == set(shortcut_config.ACTIONS)
for saved in ({'preset_2': 'Alt+1'}, {'undo': 'A'}, {'preset_1': 5}):
    MemorySettings.reset({'quick_field_keys/shortcuts': json.dumps(saved)})
    assert shortcut_config.load(MemorySettings()) == shortcut_defaults, saved
print('PASS: shortcut load ignores unknown keys and falls back to defaults for corrupt, duplicate or bare keys', flush=True)
