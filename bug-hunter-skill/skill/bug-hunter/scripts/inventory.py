#!/usr/bin/env python3
"""Read-only repository inventory. No target code is executed or imported."""
import argparse
import json
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import sys

LANG = {
    'python': '.py .pyi .pyw .ipynb', 'javascript-typescript': '.js .jsx .ts .tsx .mjs .cjs .mts .cts .vue .svelte .astro',
    'c-cpp': '.c .h .cc .cpp .cxx .hpp .hh .hxx .inl .ipp .m .mm', 'rust': '.rs', 'go': '.go',
    'java-kotlin': '.java .kt .kts .scala .groovy .gradle', 'csharp-dotnet': '.cs .fs .fsx .vb .csproj .fsproj .razor',
    'ruby': '.rb .erb .rake .gemspec', 'php': '.php .phtml', 'swift': '.swift .pbxproj',
    'shell': '.sh .bash .zsh .ksh .fish .ps1 .psm1 .bat .cmd', 'sql': '.sql .psql .ddl',
    'infrastructure': '.tf .tfvars .hcl .nix .bzl .dockerfile', 'schemas': '.proto .graphql .gql .prisma .avsc',
}
NAMES = {'python': 'pyproject.toml setup.py setup.cfg requirements.txt pipfile poetry.lock uv.lock',
         'javascript-typescript': 'package.json package-lock.json yarn.lock pnpm-lock.yaml tsconfig.json',
         'rust': 'cargo.toml cargo.lock', 'go': 'go.mod go.sum go.work', 'java-kotlin': 'pom.xml build.gradle settings.gradle',
         'csharp-dotnet': 'nuget.config directory.build.props global.json', 'c-cpp': 'cmakelists.txt meson.build makefile vcpkg.json conanfile.txt',
         'ruby': 'gemfile gemfile.lock rakefile', 'php': 'composer.json composer.lock', 'swift': 'package.swift package.resolved podfile',
         'infrastructure': 'dockerfile containerfile jenkinsfile chart.yaml kustomization.yaml docker-compose.yml compose.yaml build.bazel workspace',
         'instructions': 'agents.md claude.md skill.md'}
# Unambiguous infrastructure directories match at any depth; generic names (e.g. a UI "charts" folder) only at top level.
INFRA_DIRS = {'.circleci', 'k8s', 'kubernetes', 'helm', 'kustomize'}
INFRA_PREFIXES = ('.github/workflows/', '.github/actions/', 'charts/', 'manifests/', 'deploy/', 'deployment/', 'deployments/')
VENDOR_DIRS = {'vendor', 'vendored', 'node_modules', 'third_party', 'third-party', 'thirdparty'}
# Inherited repository-location variables would make git ignore -C and inspect another repository.
GIT_LOCATION_VARS = ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_COMMON_DIR', 'GIT_OBJECT_DIRECTORY',
                     'GIT_ALTERNATE_OBJECT_DIRECTORIES', 'GIT_PREFIX', 'GIT_NAMESPACE')
DOMAINS = {
    'web-api': 'api route router controller http grpc rest graphql endpoint middleware websocket',
    'identity-crypto-privacy': 'auth authn authz identity login token session crypto secret permission acl privacy tenant oauth oidc saml tls',
    'storage-migrations': 'db database sql migration migrations persistence storage repository backup restore schema',
    'distributed-messaging-cache': 'queue event events consumer producer worker broker cache redis kafka replication cluster distributed',
    'time-money': 'payment billing invoice currency money ledger clock time timezone schedule cron',
    'operations-dependencies': 'deploy ci workflow workflows docker kubernetes k8s helm terraform build release dependencies config observability',
    'ui-mobile-platform': 'ui frontend view component mobile android ios windows linux platform accessibility',
    'data-ml-agents': 'ml model inference prompt agent llm training dataset pipeline rag',
    'protocol-parsing': 'parser parse codec protocol serialize serializer deserialize wire binary format',
}


def git(root, *args):
    env = {k: v for k, v in os.environ.items() if k not in GIT_LOCATION_VARS}
    return subprocess.run(['git', '-c', 'core.fsmonitor=false', '-c', 'core.hooksPath=/dev/null', '--no-pager', '--no-optional-locks', '-C', str(root), *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env).stdout


def route(path):
    p = PurePosixPath(path)
    name = p.name.lower()
    low = path.lower()
    tokens = set(__import__('re').split(r'[^a-z0-9]+', low))
    dirs = set(low.split('/')[:-1])
    languages = {k for k, v in LANG.items() if p.suffix.lower() in v.split()}
    languages.update(k for k, v in NAMES.items() if name in v.split())
    if any(x in tokens for x in ('migration', 'migrations', 'alembic', 'flyway')):
        languages.add('sql')
    if low.startswith(INFRA_PREFIXES) or dirs.intersection(INFRA_DIRS) or name.startswith(('dockerfile', 'docker-compose', 'compose.')):
        languages.add('infrastructure')
    domains = {k for k, v in DOMAINS.items() if tokens.intersection(v.split())}
    if languages.intersection({'infrastructure', 'shell'}):
        domains.add('operations-dependencies')
    if languages.intersection({'sql'}):
        domains.add('storage-migrations')
    if languages.intersection({'schemas'}):
        domains.add('protocol-parsing')
    category = 'first-party'
    # Tokens split on punctuation, so match compound vendor directory names as whole path segments.
    if tokens.intersection({'vendor', 'vendored', 'thirdparty'}) or dirs.intersection(VENDOR_DIRS):
        category = 'vendor-candidate'
    elif tokens.intersection({'generated', 'dist'}):
        category = 'generated-candidate'
    elif tokens.intersection({'test', 'tests', 'spec', 'specs', 'fixtures'}):
        category = 'test'
    elif p.suffix.lower() in {'.md', '.rst', '.adoc'}:
        category = 'documentation'
    return {'languages': sorted(languages), 'domains': sorted(domains), 'category': category}


def path_entry(root, path, mode=None):
    row = {'path': path, **route(path)}
    if mode == '160000':
        return {**row, 'kind': 'submodule'}
    candidate = root / path
    # Never resolve or inspect data through symlinked ancestors.
    for parent in candidate.parents:
        if parent == root:
            break
        if parent.is_symlink():
            return {**row, 'kind': 'symlink-ancestor'}
    try:
        info = candidate.lstat()
    except OSError:
        return {**row, 'kind': 'missing-or-unreadable'}
    if stat.S_ISLNK(info.st_mode):
        return {**row, 'kind': 'symlink'}
    if not stat.S_ISREG(info.st_mode):
        return {**row, 'kind': 'nonregular'}
    return {**row, 'kind': 'regular', 'size': info.st_size, 'mtime_ns': info.st_mtime_ns}


def collect(root, ref=None):
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError('root must be a directory')
    try:
        top = Path(os.fsdecode(git(root, 'rev-parse', '--show-toplevel').rstrip(b'\n'))).resolve()
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        if (root / ".git").exists() or (root / ".git").is_symlink():
            raise ValueError("Git metadata exists but repository enumeration failed") from exc
        top = None
    if top is not None and top != root:
        raise ValueError('use the Git repository root; scope a subsystem in the ledger')
    files = []
    errors = []
    if ref is not None:
        if top is None:
            raise ValueError('--ref requires a Git repository')
        sha = git(root, 'rev-parse', '--verify', '--end-of-options', ref + '^{commit}').decode().strip()
        for item in git(root, 'ls-tree', '-r', '-z', sha).split(b'\0'):
            if not item:
                continue
            header, raw_path = item.split(b'\t', 1)
            mode, _, oid = header.decode().split()
            path = os.fsdecode(raw_path)
            kind = {'160000': 'submodule', '120000': 'symlink'}.get(mode, 'regular')
            files.append({'path': path, **route(path), 'kind': kind, 'object': oid})
        snapshot = {'kind': 'git-commit', 'root': str(root), 'commit': sha}
    elif top is not None:
        try:
            head = git(root, 'rev-parse', '--verify', 'HEAD').decode().strip()
        except (subprocess.CalledProcessError, FileNotFoundError):
            head = None
        index = {}
        for item in git(root, 'ls-files', '--stage', '-z').split(b'\0'):
            if item:
                header, name = item.split(b'\t', 1)
                mode, _, stage = header.decode().split()
                path = os.fsdecode(name)
                index.setdefault(path, mode)
                if stage != '0':
                    errors.append('unmerged index entry: ' + path)
        for item in git(root, 'ls-files', '--others', '--exclude-standard', '-z').split(b'\0'):
            if item:
                index.setdefault(os.fsdecode(item), None)
        files = [path_entry(root, path, mode) for path, mode in index.items()]
        snapshot = {'kind': 'working-tree', 'root': str(root), 'head': head, 'atomic': False}
    else:
        def onerror(err):
            errors.append(str(err))
        for base, dirs, names in os.walk(root, followlinks=False, onerror=onerror):
            for d in list(dirs):
                p = Path(base) / d
                if d == '.git':
                    dirs.remove(d)
                elif p.is_symlink():
                    dirs.remove(d)
                    files.append(path_entry(root, p.relative_to(root).as_posix()))
            for name in names:
                p = Path(base) / name
                files.append(path_entry(root, p.relative_to(root).as_posix()))
        snapshot = {'kind': 'filesystem', 'root': str(root), 'atomic': False}
    files.sort(key=lambda row: row['path'])
    # Bind coverage to this observed inventory, not only its root or HEAD.
    import hashlib
    snapshot['inventory_sha256'] = hashlib.sha256(json.dumps(files, sort_keys=True, ensure_ascii=True, separators=(',', ':')).encode()).hexdigest()
    return {'schema': 1, 'snapshot': snapshot, 'files': files, 'errors': errors,
            'routing': {'languages': sorted({v for f in files for v in f['languages']}), 'domains': sorted({v for f in files for v in f['domains']})},
            'limitations': ['Path routing only; inspect content and extensionless shebangs manually.', 'Working-tree metadata does not hash content or establish atomicity.', 'Ignored Git paths are not enumerated; check whether any contain relevant first-party code.', 'LFS pointer detection requires content inspection.']}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', default='.')
    p.add_argument('--ref')
    p.add_argument('--output', type=Path)
    args = p.parse_args()
    try:
        if args.output:
            # The target stays read-only: refuse output inside it (resolving symlinked ancestors).
            root = Path(args.root).resolve(strict=True)
            out = args.output.absolute().parent.resolve() / args.output.name
            if out == root or root in out.parents:
                raise ValueError('output must be outside the target root')
        result = collect(Path(args.root), args.ref)
        payload = json.dumps(result, indent=2, ensure_ascii=True) + '\n'
        if args.output:
            # Exclusive creation prevents accidental replacement of project data.
            with args.output.open('x', encoding='utf-8') as f:
                f.write(payload)
        else:
            sys.stdout.write(payload)
        return 1 if result['errors'] else 0
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print('inventory failed: ' + str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
