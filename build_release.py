"""Package validated public source files into a QGIS installation ZIP."""
import ast
import configparser
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

STAMP = (2026, 1, 1, 0, 0, 0)


def build(output):
    root = Path(__file__).resolve().parent
    package = root / 'quick_field_keys'
    metadata = configparser.ConfigParser(interpolation=None)
    metadata.read(package / 'metadata.txt', encoding='utf-8')
    general = metadata['general']
    for key in ('name', 'description', 'version', 'qgisMinimumVersion',
                'qgisMaximumVersion', 'author', 'email', 'homepage', 'repository',
                'tracker', 'license', 'icon', 'changelog'):
        if not general.get(key, '').strip():
            raise ValueError(f'Missing required metadata: {key}')
    for key in ('homepage', 'repository', 'tracker'):
        if not general[key].startswith('https://github.com/HaYanJongSeong/qgis-quick-field-keys'):
            raise ValueError(f'Invalid public URL: {key}')
    assert general['license'] == 'GPL-3.0-or-later'
    files = {f'quick_field_keys/{name}': package / name
             for name in ('__init__.py', 'plugin.py', 'bulk_reads.py', 'navigation.py', 'field_editor.py', 'shortcuts.py', 'map_themes.py', 'rust_core.py', 'rust_session.py', 'rust_drafts.py', 'rust_shortcuts.py', 'rust_themes.py', 'metadata.txt', 'icon.svg', 'previous_view.svg', 'visible_fields.svg', 'field_locked.svg', 'field_unlocked.svg', 'settings.svg', 'flash_features.svg')}
    files['quick_field_keys/rust_view.py'] = package / 'rust_view.py'
    files['quick_field_keys/rust_save.py'] = package / 'rust_save.py'
    files['quick_field_keys/rust_store.py'] = package / 'rust_store.py'
    files['quick_field_keys/rust_identity.py'] = package / 'rust_identity.py'
    files['quick_field_keys/rust_presets.py'] = package / 'rust_presets.py'
    files['quick_field_keys/rust_edits.py'] = package / 'rust_edits.py'
    files.update({f'quick_field_keys/{name}': root / name
                  for name in ('README.md', 'LICENSE', 'LICENSE.FeatureNavEd', 'CHANGELOG.md')})
    for archive_name, source in files.items():
        if not source.is_file():
            raise FileNotFoundError(source)
        if source.suffix == '.py':
            ast.parse(source.read_text(encoding='utf-8'), filename=str(source))
        if '__pycache__' in archive_name or (source.name not in {'LICENSE', 'LICENSE.FeatureNavEd'}
                and source.suffix.lower() not in {'.py', '.txt', '.svg', '.md'}):
            raise ValueError('Generated files must not be included in the release.')
    license_text = (root / 'LICENSE').read_text(encoding='utf-8')
    assert 'GNU GENERAL PUBLIC LICENSE' in license_text
    assert 'Version 3, 29 June 2007' in license_text
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    archive = output / f'quick_field_keys_{general["version"]}.zip'
    # Never overwrite an existing release archive.
    # Fixed entry timestamps keep the bytes stable for a given source tree, so a rebuild can be
    # compared with a release record.
    with ZipFile(archive, 'x', ZIP_DEFLATED, compresslevel=9) as zipped:
        for archive_name, source in files.items():
            info = ZipInfo(archive_name, STAMP)
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zipped.writestr(info, source.read_bytes(), compresslevel=9)
    with ZipFile(archive) as zipped:
        assert zipped.testzip() is None
        assert set(zipped.namelist()) == set(files)
        assert len(zipped.namelist()) == len(files)
        for archive_name, source in files.items():
            assert zipped.read(archive_name) == source.read_bytes(), archive_name
    assert archive.stat().st_size < 25 * 1024 * 1024
    print(archive)
    return archive


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python build_release.py <output-directory>')
    build(sys.argv[1])
