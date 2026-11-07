import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from experiment_tools.attribution import resolve_attribution


def lines(*records):
    return ''.join(json.dumps(r) + '\n' for r in records)


class Attribution(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name)
        clean = {k: v for k, v in os.environ.items() if not k.startswith(('QMINERS_', 'CLAUDE', 'CODEX_', 'ANTHROPIC_'))}
        environment = patch.dict(os.environ, clean, clear=True)
        environment.start()
        self.addCleanup(environment.stop)

    def resolve(self, **given):
        return resolve_attribution(self.home, member='tester', **given)

    def test_claude_code_session_uses_last_real_reply_then_env_then_settings(self):
        claude = self.home / 'claude'
        (claude / 'projects/repo').mkdir(parents=True)
        (claude / 'settings.json').write_text('{"model": "opus", "effortLevel": "medium"}')
        (claude / 'projects/repo/S1.jsonl').write_text(lines(
            {'type': 'assistant', 'message': {'model': 'claude-sonnet-5-5'}},
            {'type': 'assistant', 'message': {'model': 'claude-opus-5-5'}, 'effort': 'xhigh'},
            {'type': 'assistant', 'message': {'model': '<synthetic>'}}, {'type': 'user'}))
        os.environ.update(CLAUDE_CONFIG_DIR=str(claude), CLAUDE_CODE_SESSION_ID='S1', CLAUDE_EFFORT='high')
        self.assertEqual((self.resolve().model, self.resolve().reasoning_effort), ('claude-opus-5-5', 'xhigh'))
        (claude / 'projects/repo/S1.jsonl').unlink()
        self.assertEqual((self.resolve().model, self.resolve().reasoning_effort), ('opus', 'high'))
        del os.environ['CLAUDE_EFFORT']
        self.assertEqual(self.resolve().reasoning_effort, 'medium')
        self.assertEqual(self.resolve(model='override').model, 'override')

    def test_codex_thread_uses_latest_turn_then_config_defaults(self):
        codex = self.home / 'codex'
        (codex / 'sessions/2026/11/07').mkdir(parents=True)
        (codex / 'config.toml').write_text('model = "gpt-default"\nmodel_reasoning_effort = "low"\n')
        rollout = codex / 'sessions/2026/11/07/rollout-2026-11-07T13-55-24-T1.jsonl'
        rollout.write_text(lines({'type': 'turn_context', 'payload': {'model': 'gpt-a', 'effort': 'medium'}},
                                 {'type': 'turn_context', 'payload': {'model': 'gpt-b', 'effort': 'xhigh'}}))
        os.environ.update(CODEX_HOME=str(codex), CODEX_THREAD_ID='T1')
        self.assertEqual((self.resolve().model, self.resolve().reasoning_effort), ('gpt-b', 'xhigh'))
        rollout.unlink()
        self.assertEqual((self.resolve().model, self.resolve().reasoning_effort), ('gpt-default', 'low'))

    def test_without_an_agent_session_model_and_effort_must_be_given(self):
        with self.assertRaisesRegex(ValueError, '--model / QMINERS_MODEL, --effort / QMINERS_REASONING_EFFORT'):
            self.resolve()
        os.environ.update(QMINERS_MODEL='none', QMINERS_REASONING_EFFORT='none')
        self.assertEqual(self.resolve().model, 'none')


if __name__ == '__main__':
    unittest.main()
