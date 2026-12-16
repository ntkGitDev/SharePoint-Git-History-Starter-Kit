#!/usr/bin/env python3
"""Compare a history CSV against actual Git history without modifying either."""
import argparse
import csv
from pathlib import Path
from git_history_export import collect, FIELDS


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', required=True, type=Path)
    p.add_argument('--csv', required=True, type=Path)
    a = p.parse_args()
    actual = collect(a.repo)['commits']
    with a.csv.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        required = set(FIELDS) - {'SourceSnapshotUTC'}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f'missing CSV columns: {sorted(required - set(reader.fieldnames or []))}')
        expected = list(reader)
    e = {row['FullHash']: row for row in expected}
    v = {row['FullHash']: row for row in actual}
    issues = []
    if len(e) != len(expected):
        issues.append('duplicate FullHash in CSV')
    for oid in sorted(e.keys() ^ v.keys()):
        issues.append(f'only in one source: {oid}')
    for oid in sorted(e.keys() & v.keys()):
        for key in required - {'FullHash'}:
            if e[oid][key] != v[oid][key]:
                issues.append(f'{oid}: {key} differs')
    if issues:
        for issue in issues[:40]:
            print('FAIL:', issue)
        if len(issues) > 40:
            print(f'... {len(issues) - 40} additional differences')
        raise SystemExit(1)
    print(f'PASS: {len(e)} FullHash records, parents, refs, author/committer, timestamps match Git')


if __name__ == '__main__':
    main()
