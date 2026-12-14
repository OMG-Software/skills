#!/usr/bin/env python3
"""Initialize/check/export durable bug-hunt records; never reads or runs target code."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import shutil
import sys

from check_coverage import check as check_coverage

CATEGORIES = set('COR CONTRACT SEC MEM CONC REL DATA PERF COMPAT OPS ARCH TEST'.split())
SWEEPS = {'sweep:' + s for s in ('obvious', 'business-logic', 'wildcard', 'assumptions', 'absence', 'failure-composition')}
CHECKS = set('surfaces invariants files thin-evidence lifecycle leads-variants chains limits'.split())
ACTIVE = {'confirmed', 'regressed'}
STATUSES = ACTIVE | {'proposed', 'needs-validation', 'rejected', 'fixed'}


def read(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError('expected regular run file: ' + str(path))
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, value):
    text = json.dumps(value, indent=2, ensure_ascii=True) + '\n'
    f = path.open('x', encoding='utf-8')
    try:
        with f:
            f.write(text)
    except BaseException:
        # Never leave a truncated record behind under a final name.
        path.unlink()
        raise


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def initialize(path, inventory, profile, tier, subagents=False):
    if inventory['schema'] != 1 or not isinstance(inventory['files'], list):
        raise ValueError('unsupported inventory')
    root = Path(inventory['snapshot']['root']).resolve()
    dest = path.resolve()
    if dest == root or root in dest.parents:
        raise ValueError('run must be outside target; choose external output')
    plan = (Path(__file__).resolve().parents[1] / 'assets/plan-template.md').read_text(encoding='utf-8')
    path.mkdir(parents=True, exist_ok=False)
    try:
        _populate(path, inventory, profile, tier, subagents, plan)
    except BaseException:
        # A partial run is unusable and blocks a retry; remove only the directory created above.
        shutil.rmtree(path, ignore_errors=True)
        raise


def _populate(path, inventory, profile, tier, subagents, plan):
    write(path / 'inventory.json', inventory)
    write(path / 'run.json', {'schema': 2, 'snapshot': inventory['snapshot'], 'profile': profile,
                             'tier': tier, 'subagents': subagents, 'scope': 'Whole inventory; refine during recon',
                             'snapshot_checked': False, 'model_complete': False, 'history_checked': False,
                             'chain_sweep_complete': False, 'execution_policy': 'Static only until separately authorized',
                             'second_hunt': ''})
    write(path / 'coverage.json', {'snapshot': inventory['snapshot'], 'files': [
        {'path': f['path'], 'status': 'uninspected' if f['kind'] == 'regular' else 'unavailable',
         'component': 'unassigned', 'reason': 'Not investigated'} for f in inventory['files']], 'obligations': []})
    for name in ('leads', 'chains', 'critiques'):
        write(path / (name + '.json'), [])
    (path / 'findings').mkdir()
    (path / 'plan.md').write_text(plan, encoding='utf-8')
    for name in ('system-model', 'invariants', 'assumptions', 'execution-log'):
        (path / (name + '.md')).write_text('# ' + name + '\n\nPending investigation.\n', encoding='utf-8')


def load_run(path):
    directory = path / 'findings'
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError('findings must be a regular directory')
    return (read(path / 'run.json'), read(path / 'inventory.json'), read(path / 'coverage.json'),
            read(path / 'leads.json'), read(path / 'chains.json'), read(path / 'critiques.json'),
            [(p.stem, read(p)) for p in sorted(directory.glob('*.json'))])


def validate(data):
    run, inventory, coverage, leads, chains, critiques, records = data
    errors, gaps = [], []
    def require(condition, message):
        if not condition:
            errors.append(message)
    def close(condition, message):
        if not condition:
            gaps.append(message)
    snapshot = inventory['snapshot']
    require(run['schema'] == 2 and inventory['schema'] == 1, 'unsupported schema')
    require(run['snapshot'] == snapshot, 'run snapshot mismatch')
    profile = run['profile']
    require(profile in {'quick', 'standard', 'deep'}, 'invalid profile')
    require(run['tier'] in {'T0', 'T1', 'T2', 'T3'}, 'invalid tier')
    require(type(run['subagents']) is bool, 'invalid subagents flag')
    for k in ('scope', 'execution_policy'):
        require(nonempty(run[k]), 'missing ' + k)
    for k in ('snapshot_checked', 'model_complete', 'history_checked', 'chain_sweep_complete'):
        require(type(run[k]) is bool, 'invalid ' + k)
        close(run[k] is True, k + ' not established')
    close(profile != 'quick', 'quick profile is partial')
    if profile == 'deep':
        close(nonempty(run['second_hunt']), 'missing deep second-hunt record')
    cv = check_coverage(inventory, coverage)
    # No obligations yet is unfinished work, not corrupt data.
    errors.extend(e for e in cv['errors'] if e not in {'no investigation obligations', 'inventory contains enumeration errors'})
    close(not inventory.get('errors'), 'inventory enumeration errors')
    close(cv['mechanically_closed'], 'file/obligation coverage open')
    paths = {f['path'] for f in inventory['files']}
    components = {f['component'] for f in coverage['files'] if f['status'] != 'excluded'}
    close('unassigned' not in components, 'unassigned components')
    units = {u['id']: u for u in coverage['obligations']}
    cats = set()
    for key, u in units.items():
        require(nonempty(u.get('owner')), key + ': missing owner')
        inspected = u.get('paths', [])
        require(isinstance(inspected, list) and all(p in paths for p in inspected), key + ': invalid paths')
        if u['status'] == 'complete':
            require(bool(inspected), key + ': complete without paths')
        if u['kind'] == 'category':
            pair = (u.get('component'), u.get('category'))
            require(pair[0] in components and pair[1] in CATEGORIES and pair not in cats, key + ': invalid or duplicate category')
            cats.add(pair)
    for comp in sorted(components):
        close(all((comp, c) in cats for c in CATEGORIES), comp + ': missing core category obligations')
    for s in sorted(SWEEPS):
        close(s in units and units[s]['kind'] == 'sweep', 'missing mandatory ' + s)
    fs = {}
    active_roots = set()
    for filename, f in records:
        key = f['fingerprint']
        prefix = key + ': '
        require(filename == key and re.fullmatch(r'[a-z0-9]+(?:[.-][a-z0-9]+)*', key) is not None and key not in fs, prefix + 'invalid fingerprint')
        fs[key] = f
        status, level = f['status'], f['evidence_level']
        require(status in STATUSES and level in {'E0', 'E1', 'E2', 'E3'}, prefix + 'invalid status/evidence')
        require(f['kind'] in {'defect', 'quality'}, prefix + 'invalid kind')
        for field in ('root_cause_at', 'failed_contract', 'title', 'first_seen', 'found_by', 'trigger', 'expected', 'actual', 'impact'):
            require(nonempty(f.get(field)), prefix + 'missing ' + field)
        loc = f['location']
        require(loc['path'] in paths and type(loc['start_line']) is int and type(loc['end_line']) is int and 1 <= loc['start_line'] <= loc['end_line'], prefix + 'invalid location')
        require(bool(f['units']) and all(u in units for u in f['units']), prefix + 'unknown/missing units')
        require(type(f['runtime_required']) is bool, prefix + 'invalid runtime_required')
        v = f['verification']
        require(type(v['independent']) is bool, prefix + 'invalid independence')
        if v['independent']:
            require(run['subagents'] is True and v['by'] != f['found_by'], prefix + 'invalid independent verifier')
        facts = f['facts']
        for fact in facts:
            require(nonempty(fact['claim']) and fact['status'] in {'established', 'unknown', 'refuted'} and nonempty(fact['evidence']), prefix + 'invalid fact')
        if status != 'proposed':
            require(f['source_ref'] == snapshot, prefix + 'stale verdict')
            require(nonempty(v['by']) and bool(v['disprove_attempts']) and all(nonempty(x) for x in v['disprove_attempts']), prefix + 'missing disprove pass')
            expected_verdict = {'confirmed': 'confirmed', 'regressed': 'confirmed', 'rejected': 'refuted', 'fixed': 'fixed', 'needs-validation': 'unresolved'}[status]
            require(v['verdict'] == expected_verdict, prefix + 'verdict/status mismatch')
            if profile == 'deep' and run['subagents']:
                require(v['independent'], prefix + 'deep independent verification missing')
            if profile == 'standard' and run['subagents'] and (status == 'needs-validation' or f['severity'] in {'P1', 'P2'}):
                require(v['independent'], prefix + 'standard independent verification missing')
        if status in ACTIVE:
            root = (f['root_cause_at'], f['failed_contract'])
            require(root not in active_roots, prefix + 'duplicate active root cause')
            active_roots.add(root)
            require(f['severity'] in ({'P1', 'P2', 'P3'} if f['kind'] == 'defect' else {'P4', 'P5'}), prefix + 'invalid severity')
            require(level != 'E0' and bool(facts) and all(x['status'] == 'established' for x in facts), prefix + 'unproven facts')
            require(not f['blocker'], prefix + 'confirmed blocker')
            require(not f['runtime_required'] or level == 'E3', prefix + 'runtime evidence required')
            if level in {'E1', 'E2'}:
                require(nonempty(f['static_proof']), prefix + 'missing static proof rationale')
            for field in ('remediation', 'regression_test'):
                require(nonempty(f[field]), prefix + 'missing ' + field)
        else:
            require(f['severity'] is None, prefix + 'nonconfirmed severity')
        if level == 'E2':
            require(nonempty(f['tool_evidence']), prefix + 'missing tool support')
        if level == 'E3':
            require(run['tier'] in {'T2', 'T3'}, prefix + 'E3 requires execution capability')
            r = f['reproduction'] or {}
            require(r.get('completed') is True and r.get('snapshot') == f['source_ref'] and type(r.get('exit_status')) is int and all(nonempty(r.get(k)) for k in ('command', 'input_hash', 'expected', 'observed', 'assertions', 'environment', 'limits', 'authorization')), prefix + 'incomplete reproduction')
        if status in ACTIVE | {'fixed', 'needs-validation', 'rejected'}:
            require(all(nonempty(f['variants'].get(k)) for k in ('lexical', 'structural', 'semantic')) and isinstance(f['variants']['instances'], list), prefix + 'missing variant sweep')
        if status == 'regressed':
            require(f['prior_status'] == 'fixed' and bool(f['prior_snapshot']), prefix + 'missing regression lineage')
        if status == 'fixed':
            require(not f['runtime_required'] or level == 'E3', prefix + 'runtime evidence required for fix')
            if level in {'E1', 'E2'}:
                require(nonempty(f['static_proof']), prefix + 'missing static proof of fix')
            require(f['prior_status'] in ACTIVE and bool(f['prior_snapshot']) and level != 'E0' and bool(facts) and all(x['status'] == 'established' for x in facts) and not f['blocker'], prefix + 'unproven fix or lineage')
        if status == 'rejected':
            require(bool(facts) and any(x['status'] == 'refuted' for x in facts), prefix + 'missing refuted fact')
        if status == 'needs-validation':
            require(nonempty(f['blocker']), prefix + 'missing blocker')
        if status in {'proposed', 'needs-validation'}:
            close(False, prefix + 'unresolved finding')
    for key, u in units.items():
        require(all(x in fs for x in u.get('finding_ids', [])), key + ': unknown finding')
    lead_ids = set()
    for lead in leads:
        key = lead['id']
        require(nonempty(key) and key not in lead_ids and lead['unit'] in units, 'invalid lead: ' + str(key))
        lead_ids.add(key)
        for field in ('location', 'hypothesis', 'source', 'owner'):
            require(nonempty(lead[field]), key + ': missing ' + field)
        require(type(lead['priority']) is int and 1 <= lead['priority'] <= 5, key + ': invalid priority')
        status = lead['status']
        require(status in {'open', 'in-progress', 'traced', 'merged', 'dropped', 'blocked', 'deferred'}, key + ': invalid lead status')
        if status not in {'open', 'in-progress'}:
            require(nonempty(lead['disposition']), key + ': missing disposition')
        close(status in {'traced', 'merged', 'dropped'}, key + ': unresolved lead')
    chain_ids = set()
    for chain in chains:
        key = chain['id']
        require(nonempty(key) and key not in chain_ids, 'invalid chain ID')
        chain_ids.add(key)
        require(nonempty(chain['outcome']) and len(chain['steps']) >= 2 and all(all(nonempty(s[k]) for k in ('condition', 'effect', 'evidence')) for s in chain['steps']), key + ': invalid steps')
        require(all(x in fs for x in chain['components']) and len(set(chain['components'])) == len(chain['components']), key + ': invalid component links')
        linked = chain['finding']
        require(not linked or (linked in fs and linked not in chain['components']), key + ': invalid chain finding')
        status = chain['status']
        require(status in {'proposed', 'confirmed', 'needs-validation', 'rejected'}, key + ': invalid chain status')
        if status == 'confirmed':
            require(not chain['blocker'] and all(fs.get(x, {}).get('status') in ACTIVE for x in chain['components']) and (not linked or fs.get(linked, {}).get('status') in ACTIVE), key + ': unverified chain link')
        if status == 'needs-validation':
            require(nonempty(chain['blocker']), key + ': missing chain blocker')
        if linked and fs.get(linked, {}).get('status') in ACTIVE:
            require(status == 'confirmed', key + ': confirmed finding on unresolved chain')
        close(status in {'confirmed', 'rejected'}, key + ': unresolved chain')
    # Chain findings cannot depend on themselves indirectly.
    graph = {c['finding']: set(c['components']) for c in chains if c['finding']}
    def cyclic(start):
        todo = list(graph[start]); seen = set()
        while todo:
            node = todo.pop()
            if node == start:
                return True
            if node not in seen:
                seen.add(node); todo.extend(graph.get(node, ()))
        return False
    require(len(graph) == sum(bool(c['finding']) for c in chains), 'duplicate linked chain finding')
    require(not any(cyclic(node) for node in graph), 'cyclic chain dependencies')
    stable = []
    for i, c in enumerate(critiques, 1):
        require(c['round'] == i and nonempty(c['critic']) and type(c['independent']) is bool, 'invalid critique round ' + str(i))
        require(not c['independent'] or run['subagents'] is True, 'critique independence unavailable')
        require({x['name'] for x in c['checks']} == CHECKS and len(c['checks']) == len(CHECKS) and all(nonempty(x['result']) for x in c['checks']), 'incomplete critique checks ' + str(i))
        require(all(x in units for x in c['added'] + c['reopened']), 'unknown critique unit')
        if c['added'] or c['reopened']:
            stable = []
        else:
            stable.append(c)
    close(bool(stable), 'no stable critique round')
    if profile == 'deep':
        close(len(stable) >= 2 and stable[-1]['critic'] != stable[-2]['critic'], 'deep needs two distinct stable critiques')
        if run['subagents'] and stable:
            close(stable[-1]['independent'], 'deep final independent critique missing')
    return {'mechanically_closed': not errors and not gaps, 'errors': errors, 'gaps': gaps,
            'files': cv['files'], 'obligations': cv['obligations'], 'findings': dict(Counter(f['status'] for f in fs.values())),
            'severity': dict(Counter(f['severity'] for f in fs.values() if f['status'] in ACTIVE)),
            'leads': dict(Counter(l['status'] for l in leads)), 'chains': dict(Counter(c['status'] for c in chains)),
            'warning': 'Record consistency only; does not establish actual evidence, execution authorization, source stability or completeness of investigation.'}


def export(data, output):
    result = validate(data)
    if result['errors']:
        raise ValueError('inconsistent records: ' + '; '.join(result['errors']))
    findings = [f for _, f in data[-1] if f['status'] in ACTIVE]
    from urllib.parse import quote
    sarif = {'version': '2.1.0', '$schema': 'https://json.schemastore.org/sarif-2.1.0.json', 'runs': [{
        'tool': {'driver': {'name': 'bug-hunter', 'version': '2.0.0'}}, 'results': [
            {'ruleId': f['failed_contract'], 'level': 'error' if f['severity'] in {'P1', 'P2'} else 'warning' if f['severity'] == 'P3' else 'note',
             'message': {'text': f['title']}, 'partialFingerprints': {'rootCause': f['fingerprint']},
             'locations': [{'physicalLocation': {'artifactLocation': {'uri': quote(f['location']['path'], safe='/')},
                            'region': {'startLine': f['location']['start_line'], 'endLine': f['location']['end_line']}}}],
             'properties': {k: f[k] for k in ('fingerprint', 'evidence_level', 'kind', 'severity', 'status', 'source_ref')}} for f in findings]}]}
    for name in ('findings.json', 'findings.sarif'):
        if (output / name).exists() or (output / name).is_symlink():
            raise ValueError('export already exists: ' + name)
    created = []
    try:
        for name, value in (('findings.json', {'schema': 2, 'snapshot': data[0]['snapshot'], 'mechanically_closed': result['mechanically_closed'], 'snapshot_checked': data[0]['snapshot_checked'], 'findings': findings}),
                            ('findings.sarif', sarif)):
            write(output / name, value)
            created.append(output / name)
    except BaseException:
        # Publish both exports or neither, so a failed export can simply be retried.
        for path in created:
            path.unlink()
        raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='action', required=True)
    init = sub.add_parser('init'); init.add_argument('run', type=Path); init.add_argument('inventory', type=Path)
    init.add_argument('--profile', choices=['quick', 'standard', 'deep'], default='deep')
    init.add_argument('--tier', choices=['T0', 'T1', 'T2', 'T3'], default='T0'); init.add_argument('--subagents', action='store_true')
    check = sub.add_parser('check'); check.add_argument('run', type=Path)
    exp = sub.add_parser('export'); exp.add_argument('run', type=Path); exp.add_argument('--output-dir', type=Path)
    a = p.parse_args()
    try:
        if a.action == 'init':
            initialize(a.run, read(a.inventory), a.profile, a.tier, a.subagents)
        elif a.action == 'check':
            result = validate(load_run(a.run)); print(json.dumps(result, indent=2)); return 0 if result['mechanically_closed'] else 1
        else:
            output = a.output_dir or a.run
            if output.is_symlink() or not output.is_dir():
                raise ValueError('export directory must exist and not be a symlink')
            root = Path(read(a.run / 'inventory.json')['snapshot']['root']).resolve()
            if output.resolve() == root or root in output.resolve().parents:
                raise ValueError('export must be outside target')
            export(load_run(a.run), output)
        return 0
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as e:
        print('invalid run: ' + str(e), file=sys.stderr); return 2


if __name__ == '__main__':
    sys.exit(main())
