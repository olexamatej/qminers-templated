"""Commit only the given paths, safely, in a checkout whose index other sessions share.

    uv run python tools/commit_paths.py -m "feat(research): screen order-flow follow" \
        experiments/<id> experiments/hypotheses/<id> experiments/configs/<id>-*.json \
        experiments/runs/<run> experiments/README.md

Several agent sessions work in the same main checkout. Staging with `git add` puts files in
the shared index, where another session's commit or merge can sweep them up (and theirs can
land in yours). This script never stages in the shared index:

1. builds a private index from HEAD and applies `git add -A -- <paths>` to it only
   (additions, modifications and deletions under those paths, honoring .gitignore);
2. writes the tree and a commit whose parent is HEAD, with your Git identity;
3. moves the branch with a compare-and-swap (`update-ref HEAD new old`); if another session
   committed meanwhile, it rebuilds on the new HEAD and tries again;
4. resets only those paths in the shared index to the new HEAD, so nobody's next commit
   reverts them. Everything else in the shared index and working tree is left alone.

It refuses while a merge/rebase is in progress and checks Conventional Commit syntax.
It never amends, rebases or pushes.
"""

import argparse
import os
import re
import subprocess
import sys
import tempfile
import time

CONVENTIONAL = re.compile(r'^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)(\([\w./-]+\))?!?: \S')


def git(*args, env=None, check=True, text=True):
    result = subprocess.run(['git', *args], capture_output=True, text=text, env=env)
    if check and result.returncode:
        raise SystemExit(f'git {" ".join(args)} failed:\n{result.stderr.strip()}')
    return result.stdout.strip() if text else result.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('-m', '--message', action='append', required=True,
                        help='Subject (first -m) and optional body paragraphs (more -m)')
    parser.add_argument('paths', nargs='+')
    parser.add_argument('--attempts', type=int, default=5)
    args = parser.parse_args()
    subject = args.message[0]
    if not CONVENTIONAL.match(subject):
        raise SystemExit(f'Not a Conventional Commit subject: {subject!r} (type(scope): description)')
    root = git('rev-parse', '--show-toplevel')
    os.chdir(root)
    git_dir = git('rev-parse', '--git-dir')
    for marker in ('MERGE_HEAD', 'REBASE_HEAD', 'CHERRY_PICK_HEAD', 'rebase-merge', 'rebase-apply'):
        if os.path.exists(os.path.join(git_dir, marker)):
            raise SystemExit(f'{marker} present: another operation is in progress in this checkout; wait and retry')
    message = '\n\n'.join(args.message) + '\n'
    for attempt in range(args.attempts):
        old = git('rev-parse', 'HEAD')
        with tempfile.TemporaryDirectory(prefix='commit-paths-') as temporary:
            env = {**os.environ, 'GIT_INDEX_FILE': os.path.join(temporary, 'index')}
            git('read-tree', old, env=env)
            git('add', '-A', '--', *args.paths, env=env)
            tree = git('write-tree', env=env)
        if tree == git('rev-parse', f'{old}^{{tree}}'):
            print('Nothing to commit for these paths.')
            return 0
        new = subprocess.run(['git', 'commit-tree', tree, '-p', old], input=message, capture_output=True,
                             text=True, check=True).stdout.strip()
        swapped = subprocess.run(['git', 'update-ref', '-m', f'commit: {subject}', 'HEAD', new, old],
                                 capture_output=True, text=True)
        if swapped.returncode == 0:
            break
        time.sleep(0.5 + attempt)
    else:
        raise SystemExit('HEAD kept moving; retry later')
    for wait in range(10):
        reset = subprocess.run(['git', 'reset', '-q', 'HEAD', '--', *args.paths], capture_output=True, text=True)
        if reset.returncode == 0:
            break
        time.sleep(0.5)
    else:
        print(f'Committed, but the shared index is locked; run: git reset -q HEAD -- {" ".join(args.paths)}',
              file=sys.stderr)
    print(git('log', '--oneline', '-1', new))
    print(git('show', '--stat', '--format=', new))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
