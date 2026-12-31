"""SPDX-License-Identifier: GPL-3.0-or-later

Restoration helpers for saved navigator settings.
"""


def zoom_mode(mode, legacy_auto_zoom):
    if legacy_auto_zoom is False:
        return 3
    return mode if isinstance(mode, int) and 0 <= mode <= 3 else 0


def scale(value):
    numeric = isinstance(value, (int, float))
    return value if numeric and 1 <= value <= 100000000 else 1000


def restore_index(ids, saved):
    fid, index = saved
    try:
        preferred = ids.index(fid)
    except ValueError:
        preferred = -1
    if preferred >= 0:
        return preferred
    return min(index, len(ids) - 1) if isinstance(index, int) and index >= 0 and ids else -1
