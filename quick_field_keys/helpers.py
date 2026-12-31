"""SPDX-License-Identifier: GPL-3.0-or-later

Pure-Python helpers shared by navigation, themes and field editing.
"""
import hashlib


def session_key(normalized_path: str) -> str:
    """Build the persisted key from a normalized absolute path or empty observation."""
    identity = normalized_path or '__unsaved_project__'
    return 'quick_field_keys/navigator/sessions/' + hashlib.sha256(identity.encode('utf-8')).hexdigest()


def source_hash(provider: str, source: str) -> str:
    """Preserve SHA-256(provider + newline + source), with strict UTF-8."""
    return hashlib.sha256((provider + '\n' + source).encode('utf-8')).hexdigest()


def same_text(actual: str, saved) -> bool:
    """Keep Python string equality semantics; other saved JSON types never match."""
    return isinstance(saved, str) and actual == saved


def restore_index(ids, saved):
    fid, index = saved
    try:
        preferred = ids.index(fid)
    except ValueError:
        preferred = -1
    if preferred >= 0:
        return preferred
    return min(index, len(ids) - 1) if isinstance(index, int) and index >= 0 and ids else -1


def validated_session_state(state):
    """Validate saved navigator JSON, returning (validated_state, problem_keys)."""
    if not isinstance(state, dict):
        return {}, ['state']
    problems = []

    def get_string(key, default=''):
        value = state.get(key, default)
        if isinstance(value, str):
            return value
        problems.append(key)
        return default

    def get_bool(key, default):
        value = state.get(key, default)
        if isinstance(value, bool):
            return value
        problems.append(key)
        return default

    def get_int(key, default, optional=False):
        value = state.get(key)
        if value is None and optional:
            return None
        if isinstance(value, int) and not isinstance(value, bool):
            return value
        if key not in state:
            return default
        problems.append(key)
        return default

    def get_optional_string(key):
        value = state.get(key)
        if value is None or isinstance(value, str):
            return value
        problems.append(key)
        return None

    def get_ids(key):
        raw = state.get(key, [])
        if not isinstance(raw, list):
            problems.append(key)
            return []
        ids = [fid for fid in raw if isinstance(fid, int)]
        if len(ids) != len(raw):
            problems.append(key)
        return ids

    scale = state.get('scale', 1000)
    if isinstance(scale, bool) or not isinstance(scale, (int, float)) or not 1 <= scale <= 100000000:
        problems.append('scale')
        scale = 1000
    auto_zoom = state.get('auto_zoom')
    if auto_zoom is not None and not isinstance(auto_zoom, bool):
        problems.append('auto_zoom')
        auto_zoom = None
    zoom_mode = get_int('zoom_mode', 0)
    if not 0 <= zoom_mode <= 3:
        problems.append('zoom_mode')
        zoom_mode = 0
    if auto_zoom is False:
        zoom_mode = 3
    validated = {
        'layer_id': get_string('layer_id'),
        'layer_name': get_string('layer_name'),
        'source_hash': get_string('source_hash'),
        'filter': get_string('filter'),
        'sort_field': get_optional_string('sort_field'),
        'ascending': get_bool('ascending', True),
        'selected_only': get_bool('selected_only', False),
        'selection_snapshot': get_ids('selection_snapshot'),
        'selection': get_ids('selection'),
        'feature_id': get_int('feature_id', None, optional=True),
        'index': get_int('index', -1),
        'zoom_mode': zoom_mode,
        'scale': scale,
        'auto_zoom': auto_zoom,
    }
    return validated, list(dict.fromkeys(problems))


def choose(ids, scope, focus):
    previous, selected = focus
    ids = [fid for fid in ids if fid in scope] if scope is not None else ids
    current = previous if previous in ids else next((fid for fid in selected if fid in ids), None)
    return ids, ids.index(current) if current is not None else -1


def theme_index(direction, current, matches):
    if not matches:
        return None
    matching = [i for i, match in enumerate(matches) if match]
    selected = current if current in matching else next(iter(matching), None)
    index = selected if selected is not None else (-1 if direction > 0 else 0)
    return (index + direction) % len(matches)


def dirty(uniform, equal):
    return not (uniform and equal)


def refresh_fields(captured, rows, observations):
    changes, changed_fields = observations
    captured = set(captured)
    names = {name for fid, name in changes if fid in captured and name in rows}
    return {name for name in names if name not in changed_fields
            or all((fid, name) in changes for fid in captured)}


def applicable_fields(rows, changed_fields):
    return [name for name, (wrapper, lock) in rows.items()
            if name in changed_fields and not lock.isChecked()]
