"""Migrate an isolated SQLite copy and compare the old records. Never modifies the source."""
import argparse
from contextlib import closing
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
TABLES = ('auth_user', 'EIS_userprofile', 'EIS_course', 'EIS_category', 'EIS_course_categories', 'auth_user_groups', 'auth_user_user_permissions', 'auth_group_permissions')


def snapshot(path):
    with closing(sqlite3.connect(path)) as db:
        result = {}
        for table in TABLES:
            columns = [row[1] for row in db.execute(f'PRAGMA table_info({table})')]
            if not columns:
                raise RuntimeError(f'Missing table: {table}')
            rows = db.execute(f'SELECT * FROM {table} ORDER BY 1').fetchall()
            result[table] = (columns, rows)
        result['content_types'] = dict(db.execute('SELECT id, app_label || "." || model FROM django_content_type'))
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('database', type=Path)
    args = parser.parse_args()
    if not args.database.is_file():
        parser.error('Database file does not exist.')
    with tempfile.TemporaryDirectory() as temporary:
        copy = Path(temporary) / 'upgrade.sqlite3'
        with (
            closing(sqlite3.connect(args.database.resolve().as_uri() + '?mode=ro', uri=True)) as source,
            closing(sqlite3.connect(copy)) as target,
        ):
            source.backup(target)
        before = snapshot(copy)
        env = {**os.environ, 'DJANGO_DB_PATH': str(copy), 'DJANGO_DEBUG': '1'}
        for command in [('migrate', '--noinput'), ('check',), ('makemigrations', '--check', '--dry-run')]:
            subprocess.run([sys.executable, str(ROOT / 'manage.py'), *command], cwd=ROOT, env=env, check=True)
        after = snapshot(copy)
        for table in TABLES:
            old_columns, old_rows = before[table]
            new_columns, new_rows = after[table]
            new_index = {row[new_columns.index(old_columns[0])]: dict(zip(new_columns, row)) for row in new_rows}
            for row in old_rows:
                expected = dict(zip(old_columns, row))
                if table == 'EIS_userprofile' and expected['role'] not in ('student', 'teacher'):
                    expected['role'] = 'student'
                actual = new_index.get(row[0], {})
                if any(actual.get(key) != value for key, value in expected.items()):
                    raise RuntimeError(f'Record mismatch in {table}; ID={row[0]}')
            if table != 'EIS_userprofile' and len(old_rows) != len(new_rows):
                raise RuntimeError(f'Unexpected record count in {table}')
            print(f'OK: {table}: {len(old_rows)} -> {len(new_rows)}')
        mapping = {'EIS.userprofile': 'accounts.userprofile', 'EIS.course': 'courses.course', 'EIS.category': 'courses.category'}
        for key, old in before['content_types'].items():
            if after['content_types'].get(key) != mapping.get(old, old):
                raise RuntimeError('Content type ID changed unexpectedly.')
        with closing(sqlite3.connect(copy)) as db:
            if db.execute('PRAGMA integrity_check').fetchone()[0] != 'ok' or db.execute('PRAGMA foreign_key_check').fetchall():
                raise RuntimeError('SQLite integrity or foreign key check failed.')
        print('Upgrade verified. Source database was not modified.')


if __name__ == '__main__':
    main()
