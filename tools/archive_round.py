"""Move a finished round's research out of the working tree, reversibly.

    python -m tools.archive_round plan    # write archive/round2/manifest.json, move nothing
    python -m tools.archive_round apply   # git mv every manifest entry to archive/round2/<same path>
    python -m tools.archive_round restore # git mv everything back

Archived paths keep their repo-relative layout under archive/<round>/, so restoring is a
mechanical reverse move and links inside the archive stay valid. Units that live code,
non-archived tests or the active-model registry still reference by path stay in place,
together with their runs, configs, hypotheses and baseline curves. Markdown links in live
docs are repointed on apply and pointed back on restore; archived files stay byte-identical.
"""

import argparse
import json
import os.path
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ROUND = 'round2'
PREFIX = 'r2-'
ARCHIVE = Path('archive') / ROUND
MANIFEST = ARCHIVE / 'manifest.json'
# Round 2 campaign/research folders without the r2_ prefix.
RESEARCH = {'yx_20261107', 'ifjm67xx_20261107', 'ifj_astra_20261107', 'ifj_fast_gauntlet_20261107',
            'ifj_niche_wave_20261107', 'round2_preparation_20261107', 'ifj_deep_research_20261107'}
# Tests that only exercise scripts inside one Round 2 experiment, not shared tooling.
TESTS = {'test_burst_quote_pause.py', 'test_hb8_execution.py', 'test_hmm_remote.py',
         'test_hmm_runtime.py', 'test_hmm_training.py', 'test_huber_gate.py',
         'test_ifj_fifo_policy.py', 'test_information_first_pnl_reporting.py',
         'test_insert_anchor.py', 'test_insert_information.py', 'test_jump_risk_reporting.py',
         'test_passive_saturation.py', 'test_rioc.py', 'test_tail_buckets.py', 'test_yx_campaign.py'}
# Units live code references by bare id rather than by path.
PINNED = {'experiments/r2-20261107-183000z-top-three': 'dashboard/transfer.py'}
# Folders whose contents follow their experiment instead of being scanned for references.
FOLLOWERS = ('experiments/runs/', 'experiments/configs/', 'experiments/hypotheses/',
             'experiments/baseline-curves/')
# Only executable code and the active-model registry pin a unit; JSON records are provenance.
CODE = ('.py', '.ts', '.tsx', 'strategies/active.json')


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def units(files):
    """Candidate units: top-level Round 2 experiment, evidence and research folders, plus tests."""
    result = {}
    for name in files:
        parts = name.split('/')
        if parts[0] == 'experiments' and len(parts) > 2 and parts[1].startswith(PREFIX):
            result.setdefault('/'.join(parts[:2]), parts[1])
        elif parts[:2] == ['experiments', 'evidence'] and len(parts) > 3 and parts[2].startswith(PREFIX):
            result.setdefault('/'.join(parts[:3]), None)
        elif parts[0] == 'research' and len(parts) > 2 and (parts[1].startswith('r2_') or parts[1] in RESEARCH):
            result.setdefault('/'.join(parts[:2]), None)
        elif parts[0] == 'tests' and len(parts) == 2 and parts[1] in TESTS:
            result.setdefault(name, None)
    return result


def owner(path, unit_paths):
    return next((u for u in unit_paths if path == u or path.startswith(u + '/')), None)


def references(path, text, unit_paths):
    """Units a file references by repo path (or a sibling-relative ../r2-* path)."""
    found = set()
    for unit in unit_paths:
        tail = unit.split('/', 1)[1] if unit.startswith('tests/') else unit
        if unit in text or (unit.startswith('experiments/') and f'../{unit.split("/")[-1]}' in text) \
                or (unit.startswith('tests/') and f"'{tail}'" in text):
            found.add(unit)
    return found


def experiment_of(name):
    """Experiment id owning a run/config/hypothesis/curve file, from its recorded metadata."""
    parts = name.split('/')
    folder = parts[1]
    if folder == 'hypotheses':
        return parts[2]
    if folder == 'configs':
        data = json.loads((ROOT / name).read_text())
        return data['hypothesis_revision'].rsplit('-r', 1)[0]
    run = ROOT / 'experiments/runs' / parts[2] / 'request.json'
    return json.loads(run.read_text())['hypothesis']['id'] if run.exists() else None


def plan():
    files = git('ls-files').splitlines()
    candidates = units(files)
    unit_paths = sorted(candidates, key=len, reverse=True)
    by_unit, live = {}, []
    for name in files:
        unit = owner(name, unit_paths)
        if unit:
            by_unit.setdefault(unit, []).append(name)
        elif not name.startswith(FOLLOWERS) and not name.startswith('archive/') and name.endswith(CODE):
            live.append(name)
    kept = dict(PINNED)
    queue = [(name, None) for name in live] + [(f, u) for u in PINNED for f in by_unit.get(u, []) if f.endswith(CODE)]
    while queue:
        name, via = queue.pop()
        path = ROOT / name
        if not path.is_file() or path.stat().st_size > 2_000_000:
            continue
        text = path.read_text(errors='ignore')
        for unit in references(name, text, unit_paths) - set(kept):
            if owner(name, unit_paths) == unit:
                continue
            kept[unit] = name
            queue += [(f, unit) for f in by_unit.get(unit, []) if f.endswith(CODE)]
    archived = sorted(set(candidates) - set(kept))
    archived_ids = {candidates[u] for u in archived if candidates[u]}
    kept_ids = {candidates[u] for u in kept if candidates[u]}
    followers = {}
    for name in files:
        if name.startswith(FOLLOWERS):
            folder = '/'.join(name.split('/')[:3])
            if folder not in followers:
                followers[folder] = experiment_of(name) if not name.startswith('experiments/configs/') else None
            if name.startswith('experiments/configs/'):
                followers[name] = experiment_of(name)
    moved = [f for f, ident in followers.items() if ident in archived_ids]
    stray = sorted(f for f, ident in followers.items() if ident and ident.startswith(PREFIX)
                   and ident not in archived_ids | kept_ids)
    manifest = {'round': ROUND, 'archive': str(ARCHIVE),
                'kept': {u: f'referenced by {why}' for u, why in sorted(kept.items())},
                'moved': sorted(archived + moved), 'unmatched_followers': stray}
    (ROOT / MANIFEST).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / MANIFEST).write_text(json.dumps(manifest, indent=2) + '\n')
    print(f'{len(manifest["moved"])} paths to move, {len(kept)} units kept, {len(stray)} unmatched followers')


def move(sources, destination):
    for source in sources:
        target = destination(source)
        (ROOT / target).parent.mkdir(parents=True, exist_ok=True)
        git('mv', '-k', source, str(target))


LINK = re.compile(r'(\]\()([^)\s#]+)')


def relink(to_archive):
    """Repoint markdown links in live docs at moved paths (or back, when restoring)."""
    moved = {Path(m) for m in json.loads((ROOT / MANIFEST).read_text())['moved']}

    def target(path):
        try:
            relative = path.relative_to(ROOT)
        except ValueError:
            return None
        if not to_archive:
            if relative.parts[:2] != ARCHIVE.parts:
                return None
            relative = relative.relative_to(ARCHIVE)
        if not ({relative, *relative.parents} & moved):
            return None
        return ROOT / (ARCHIVE / relative if to_archive else relative)

    def rewrite(document, match):
        link = match.group(2)
        if '://' in link or link.startswith(('mailto:', '/')):
            return match.group(0)
        resolved = target(Path(os.path.normpath(document.parent / link)))
        return match.group(1) + os.path.relpath(resolved, document.parent) if resolved else match.group(0)

    for name in git('ls-files', '*.md').splitlines():
        if name.startswith(str(ARCHIVE) + '/'):
            continue
        document = ROOT / name
        if not document.is_file():
            continue
        text = document.read_text()
        updated = LINK.sub(lambda m: rewrite(document, m), text)
        if updated != text:
            document.write_text(updated)
            print('relinked', name)


def apply():
    manifest = json.loads((ROOT / MANIFEST).read_text())
    move([p for p in manifest['moved'] if (ROOT / p).exists()], lambda p: ARCHIVE / p)
    relink(to_archive=True)


def restore():
    manifest = json.loads((ROOT / MANIFEST).read_text())
    move([str(ARCHIVE / p) for p in manifest['moved'] if (ROOT / ARCHIVE / p).exists()],
         lambda p: Path(p).relative_to(ARCHIVE))
    relink(to_archive=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('command', choices=('plan', 'apply', 'restore'))
    {'plan': plan, 'apply': apply, 'restore': restore}[parser.parse_args().command]()
