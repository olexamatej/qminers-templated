"""Work out who ran an experiment command and with which AI model and reasoning effort.

Precedence per field: CLI flag > QMINERS_* variable > the calling agent's live session >
that agent's configured default. The member falls back to Git `user.name`. Agent files are read
only when the agent's own environment marker is present, so a human's terminal never inherits
an agent's configuration.
"""

import json
import os
from pathlib import Path
import subprocess
import tomllib

from .models import Attribution

# Field -> (CLI flag, environment variable); experiment.py defines the matching flags.
SOURCES = {'member': ('--member', 'QMINERS_MEMBER'), 'model': ('--model', 'QMINERS_MODEL'),
           'reasoning_effort': ('--effort', 'QMINERS_REASONING_EFFORT')}


def last_record(path, marker, pick):
    """Return pick(record) for the last JSONL line containing marker for which pick is truthy."""
    found = None
    with path.open(encoding='utf-8', errors='replace') as stream:
        for line in stream:
            if marker in line:
                try:
                    found = pick(json.loads(line)) or found
                except (ValueError, AttributeError, TypeError):
                    continue
    return found


def read_config(path, parse):
    try:
        return parse(path.read_text())
    except (OSError, ValueError):
        return {}


def claude_code():
    """Claude Code: each reply in the CLAUDE_CODE_SESSION_ID transcript logs its model and effort."""
    session = os.environ.get('CLAUDE_CODE_SESSION_ID')
    if not (session or os.environ.get('CLAUDECODE')):
        return {}
    home = Path(os.environ.get('CLAUDE_CONFIG_DIR') or Path.home() / '.claude')
    reply = {}
    for transcript in (home / 'projects').glob(f'*/{session}.jsonl') if session else ():
        # Synthetic replies (e.g. "<synthetic>") carry no real model.
        reply = last_record(transcript, '"assistant"', lambda r: r['type'] == 'assistant'
                            and not r['message']['model'].startswith('<') and r) or reply
    settings = read_config(home / 'settings.json', json.loads)
    return {'model': reply.get('message', {}).get('model') or os.environ.get('ANTHROPIC_MODEL') or settings.get('model'),
            'reasoning_effort': reply.get('effort') or os.environ.get('CLAUDE_EFFORT') or settings.get('effortLevel')}


def codex():
    """Codex: the rollout of CODEX_THREAD_ID logs model and effort per turn; config.toml has defaults."""
    thread = os.environ.get('CODEX_THREAD_ID')
    if not thread:
        return {}
    home = Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex')
    turn = {}
    for rollout in (home / 'sessions').glob(f'*/*/*/rollout-*{thread}.jsonl'):
        turn = last_record(rollout, '"turn_context"', lambda r: r['type'] == 'turn_context' and r['payload']) or turn
    config = read_config(home / 'config.toml', tomllib.loads)
    return {'model': turn.get('model') or config.get('model'),
            'reasoning_effort': turn.get('effort') or config.get('model_reasoning_effort')}


def resolve_attribution(root, **given):
    """Build the required attribution; a value that cannot be found is an error, never `unknown`."""
    detected = claude_code() or codex()
    values = {field: given.get(field) or os.environ.get(variable) or detected.get(field)
              for field, (_, variable) in SOURCES.items()}
    if not values['member']:
        git = subprocess.run(['git', '-C', str(root), 'config', 'user.name'], capture_output=True, text=True)
        values['member'] = git.stdout.strip()
    missing = [' / '.join(SOURCES[field]) for field, value in values.items() if not value]
    if missing:
        raise ValueError('Record who ran this and with which AI model/effort; missing ' + ', '.join(missing)
                         + " (a human without an AI assistant uses 'none')")
    return Attribution.model_validate(values)
