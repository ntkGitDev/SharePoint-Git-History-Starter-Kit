#!/usr/bin/env python3
"""Render a standalone read-only snapshot; NEVER overwrites a live SharePoint view."""
import argparse
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data', required=True, type=Path)
    p.add_argument('--out', required=True, type=Path)
    a = p.parse_args()
    data = json.loads(a.data.read_text(encoding='utf-8'))
    if not isinstance(data.get('commits'), list) or not isinstance(data.get('refs'), list):
        raise ValueError('expected history export JSON')
    html = Path(__file__).resolve().parent.parent / 'dashboard' / 'template.html'
    # Prevent a subject/author from breaking out of a script element.
    encoded = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    out = html.read_text(encoding='utf-8').replace('/*__REPOSITORY_DATA__*/null', encoded)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(out, encoding='utf-8')
    print(f'Wrote {a.out} ({len(data["commits"])} commits); snapshot only')


if __name__ == '__main__':
    main()
