#!/usr/bin/env python3
"""Read-only local Git history export for a SharePoint history mirror."""
import argparse
import csv
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

FIELDS = ['FullHash', 'ParentHashes', 'Subject', 'GitAuthorName', 'GitAuthorEmail',
          'GitCommitterName', 'AuthorDateISO', 'CommitDateISO', 'Refs', 'SourceSnapshotUTC']


def git(repo, *args):
    p = subprocess.run(['git', '-C', str(repo), *args], capture_output=True, check=False)
    if p.returncode:
        raise RuntimeError(f"git {' '.join(args)} failed ({p.returncode}): {p.stderr.decode(errors='replace')[-800:]}")
    return p.stdout.decode('utf-8', errors='replace')


def collect(repo):
    root = git(repo, 'rev-parse', '--show-toplevel').strip()
    git(repo, 'fsck', '--full')  # fail closed on corruption
    head = git(repo, 'rev-parse', '--verify', 'HEAD').strip()
    refs = []
    for line in git(repo, 'for-each-ref', '--format=%(refname)').splitlines():
        if not line.startswith('refs/'):
            continue
        commit = git(repo, 'rev-parse', f'{line}^{{commit}}').strip()
        refs.append({'name': line, 'commit': commit})
    refmap = {}
    for r in refs:
        refmap.setdefault(r['commit'], []).append(r['name'])
    fmt = '%H%x1f%P%x1f%an%x1f%ae%x1f%cn%x1f%aI%x1f%cI%x1f%s%x1e'
    entries = git(repo, 'log', '--all', '--format=' + fmt)
    rows = []
    now = datetime.now(timezone.utc).isoformat(timespec='seconds')
    for rec in entries.split('\x1e'):
        rec = rec.strip('\n\r')
        if not rec:
            continue
        f = rec.split('\x1f')
        if len(f) != 8:
            raise ValueError(f'unexpected git log field count: {len(f)}')
        oid, parents, author, email, committer, adate, cdate, subject = f
        rows.append(dict(zip(FIELDS, [oid, parents, subject, author, email, committer,
                                      adate, cdate, '; '.join(sorted(refmap.get(oid, []))), now])))
    if len(set(r['FullHash'] for r in rows)) != len(rows):
        raise ValueError('duplicate FullHash')
    if head not in {r['FullHash'] for r in rows}:
        raise ValueError('HEAD not reachable from --all; export incomplete')
    return {'schemaVersion': 1, 'source': 'git --all', 'repository': Path(root).name,
            'generatedUTC': now, 'head': head, 'refs': refs, 'commits': rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, type=Path)
    parser.add_argument('--out-dir', required=True, type=Path)
    a = parser.parse_args()
    result = collect(a.repo)
    a.out_dir.mkdir(parents=True, exist_ok=True)
    (a.out_dir / 'history.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    with (a.out_dir / 'history.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(result['commits'])
    print(f"PASS: {len(result['commits'])} commits, {len(result['refs'])} refs, HEAD {result['head']} (no Git writes)")


if __name__ == '__main__':
    main()
