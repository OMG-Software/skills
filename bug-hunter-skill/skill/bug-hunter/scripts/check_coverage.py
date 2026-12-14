#!/usr/bin/env python3
"""Check ledger reconciliation, not actual evidence or review quality."""
import argparse
import json
from collections import Counter
from pathlib import Path
import sys

FILE_STATES = {'inspected', 'partial', 'uninspected', 'excluded', 'unavailable'}
OBL_STATES = {'complete', 'partial', 'pending', 'blocked', 'not-applicable'}
KINDS = {'category', 'boundary', 'variant', 'test', 'pass', 'invariant', 'lifecycle', 'sweep', 'chain'}


def check(inventory, ledger):
    errors = []
    if ledger['snapshot'] != inventory['snapshot']:
        errors.append('snapshot mismatch')
    source = {f['path']: f for f in inventory['files']}
    if len(source) != len(inventory['files']):
        errors.append('duplicate inventory paths')
    seen = set()
    counts = Counter()
    for f in ledger['files']:
        path, status = f['path'], f['status']
        if path in seen:
            errors.append('duplicate ledger path: ' + path)
        seen.add(path)
        if path not in source:
            errors.append('unknown ledger path: ' + path)
        elif status == 'inspected' and source[path]['kind'] != 'regular':
            errors.append('nonregular or unavailable file marked inspected: ' + path)
        if status not in FILE_STATES:
            errors.append('invalid file status: ' + str(status))
        if not isinstance(f.get('reason'), str) or not f['reason'].strip():
            errors.append('missing file evidence/reason: ' + path)
        if not isinstance(f.get('component'), str) or not f['component'].strip():
            errors.append('missing component: ' + path)
        counts[status] += 1
    errors.extend('missing ledger path: ' + p for p in sorted(set(source) - seen))
    ids = set()
    obligations = Counter()
    for row in ledger['obligations']:
        oid, status = row['id'], row['status']
        if not isinstance(oid, str) or not oid.strip() or oid in ids:
            errors.append('empty or duplicate obligation ID: ' + str(oid))
        ids.add(oid)
        if row['kind'] not in KINDS or status not in OBL_STATES:
            errors.append('invalid obligation kind/status: ' + str(oid))
        if not isinstance(row.get('evidence'), str) or not row['evidence'].strip():
            errors.append('missing obligation evidence: ' + str(oid))
        obligations[status] += 1
    if not ids:
        errors.append('no investigation obligations')
    if inventory.get('errors'):
        errors.append('inventory contains enumeration errors')
    closed = not errors and not any(counts[x] for x in ('partial', 'uninspected', 'unavailable')) and not any(obligations[x] for x in ('partial', 'pending', 'blocked'))
    return {'mechanically_closed': closed, 'errors': errors, 'files': dict(counts), 'obligations': dict(obligations), 'warning': 'Mechanical closure only; does not validate scope, source drift, completeness of planned obligations, or evidence.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('inventory', type=Path)
    p.add_argument('ledger', type=Path)
    args = p.parse_args()
    try:
        result = check(json.loads(args.inventory.read_text(encoding='utf-8')), json.loads(args.ledger.read_text(encoding='utf-8')))
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        print('invalid input: ' + str(exc), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result['mechanically_closed'] else 1


if __name__ == '__main__':
    sys.exit(main())
