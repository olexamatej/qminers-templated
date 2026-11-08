"""Contract tests execute generated strategies; all weights here are synthetic."""
import ast
import copy
import importlib.util
import itertools
import json
import math
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from simulator.models import BookOrderView, OrderBookSnapshot, Side
from simulator import simulator

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT = ROOT / 'experiments/r2-20261107-225600z-hmm-regimes'


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


BUILD = module(EXPERIMENT / 'build.py', 'hmm_build_tests')


def synthetic_models():
    models = {}
    for name in BUILD.VARIANTS:
        k = 1 if name == 'a01_one_state' else 2 if name == 'a10_two_states' else 3
        dims = [3, 4, 5] if name == 'a08_no_price' else [0, 1, 2, 3] if name == 'a09_no_flow_depth' else list(range(6))
        models[name] = dict(n_states=k, dims=dims, center=[0.] * 6, scale=[1.] * 6,
                            means=[[s * .5 + d * .1 for d in dims] for s in range(k)],
                            vars=[[.8 + s * .1] * len(dims) for s in range(k)],
                            transition=[[(.8 if i == j else .2 / (k - 1)) if k > 1 else 1.
                                         for j in range(k)] for i in range(k)],
                            prior=[1 / k] * k, occupancy=[2 * (i + 1) / (k * (k + 1)) for i in range(k)],
                            calibration_a=[0. if name == 'a04_no_intercept' else .15 * (s - 1) for s in range(k)],
                            calibration_b=[1. if name == 'a05_no_gain' else .8 + s * .2 for s in range(k)],
                            iid=name == 'a02_iid', hard=name == 'a03_hard',
                            passive=name != 'a07_takes_only', takes=name != 'a06_passive_only')
    return models


def snapshot(ts, bid=99, ask=101, bq=50, aq=60):
    return OrderBookSnapshot(ts, [BookOrderView('1', Side.BUY, bid, bq, 'market')],
                             [BookOrderView('2', Side.SELL, ask, aq, 'market')])


def observe(strategy):
    strategy.QUOTE = strategy.TAKE_TH = strategy.SNIPE = strategy.IMPJ_K = 0
    strategy.start_recording()
    return strategy


def path_oracle(model, observations):
    """Enumerate latent paths, independently of the runtime forward recurrence."""
    k = model['n_states']
    masses = [0.] * k
    for path in itertools.product(range(k), repeat=len(observations)):
        probability = 1.
        for t, state in enumerate(path):
            probability *= (model['occupancy'][state] if model['iid'] else
                            model['prior'][state] if t == 0 else model['transition'][path[t - 1]][state])
            for value, mean, variance in zip(observations[t], model['means'][state], model['vars'][state]):
                probability *= math.exp(-(value - mean) ** 2 / (2 * variance)) / math.sqrt(2 * math.pi * variance)
        masses[path[-1]] += probability
    return [mass / sum(masses) for mass in masses]


class HMMRuntimeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.directory = Path(cls.tmp.name)
        cls.models = synthetic_models()
        cls.models_path = cls.directory / 'models.json'
        cls.models_path.write_text(json.dumps(cls.models))
        cls.out = cls.directory / 'sources'
        cls.manifest = BUILD.build(cls.models_path, cls.out)
        cls.classes = {row['name']: module(cls.out / row['file'], 'hmm_' + row['name']).InsertFairMM
                       for row in cls.manifest['variants']}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_generator_cli_deterministic_manifest_and_allowed_source(self):
        other = self.directory / 'repeat'
        subprocess.run([sys.executable, str(EXPERIMENT / 'build.py'), '--models', str(self.models_path),
                        '--out', str(other), '--baseline', str(EXPERIMENT / 'baseline.py')], check=True)
        self.assertEqual(self.manifest, json.loads((other / 'manifest.json').read_text()))
        self.assertEqual(len(self.manifest['variants']), 13)
        self.assertEqual(self.manifest['models_sha256'], BUILD.sha256(self.models_path.read_bytes()))
        for row in self.manifest['variants']:
            data = (self.out / row['file']).read_bytes()
            self.assertEqual(data, (other / row['file']).read_bytes())
            self.assertEqual(BUILD.sha256(data), row['sha256'])
            self.assertLess(len(data), 1024 * 1024)
            tree = ast.parse(data)
            self.assertEqual(len([node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]), 1)
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom):
                    self.assertIn(node.module, ('math', 'simulator.models', 'simulator.strategy'))
                self.assertNotIsInstance(node, ast.Import)
            self.assertIsNone(self.classes[row['name']].COEF_T)
        self.assertEqual((self.out / 'baseline.py').read_bytes(), (EXPERIMENT / 'baseline.py').read_bytes())

    def test_original_features_risk_and_execution_methods_are_unchanged(self):
        baseline = ast.parse((EXPERIMENT / 'baseline.py').read_text())
        original_class = next(node for node in baseline.body if isinstance(node, ast.ClassDef))
        changed_class = next(node for node in ast.parse((self.out / 'full.py').read_text()).body
                             if isinstance(node, ast.ClassDef))
        methods = {node.name: node for node in changed_class.body if isinstance(node, ast.FunctionDef)}
        for node in original_class.body:
            if isinstance(node, ast.FunctionDef) and node.name not in ('__init__', 'on_order_book_change'):
                self.assertEqual(ast.dump(node), ast.dump(methods[node.name]))
            elif isinstance(node, ast.Assign):
                target = ast.dump(node.targets[0])
                actual = next(item for item in changed_class.body if isinstance(item, ast.Assign)
                              and ast.dump(item.targets[0]) == target)
                self.assertEqual(ast.dump(node), ast.dump(actual))

    def test_reject_wrong_baseline_and_invalid_contract(self):
        bad = self.directory / 'bad.py'
        bad.write_text('# not the frozen parent\n')
        with self.assertRaisesRegex(ValueError, 'SHA256'):
            BUILD.build(self.models_path, self.directory / 'bad-output', bad)
        for field, value in [('vars', [[0.] * 6] * 3), ('transition', [[.5] * 3] * 3),
                             ('center', [math.nan] * 6), ('dims', [0]), ('takes', False)]:
            model = copy.deepcopy(self.models['full'])
            model[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                BUILD.validate_model('full', model)

    def test_offline_path_oracle_all_model_dimensions_and_iid(self):
        for name in BUILD.VARIANTS:
            s = self.classes[name]()
            observations = [[.1 * (t + d) for d in range(len(s.HMM_MODEL['dims']))] for t in range(4)]
            for count, observation in enumerate(observations, 1):
                s._hmm_step(observation)
                expected = path_oracle(s.HMM_MODEL, observations[:count])
                for actual, target in zip(s.hmm_posterior, expected):
                    self.assertAlmostEqual(actual, target, places=12)
        iid = self.classes['a02_iid']()
        iid._hmm_step([7.] * 6)
        iid._hmm_step([0.] * 6)
        fresh = self.classes['a02_iid']()
        fresh._hmm_step([0.] * 6)
        self.assertEqual(iid.hmm_posterior, fresh.hmm_posterior)

    def test_normalized_finite_extremes_and_exact_emission_transforms(self):
        s = self.classes['full']()
        x = [0.] * 15
        x[8], x[10], x[11], x[12] = -3., -2., 4., -6.
        expected = [math.log(3), math.log(5), math.log(7), math.log(3), 3., math.log(8)]
        for a, b in zip(s._hmm_observation(x, 2, 3, 4), expected):
            self.assertAlmostEqual(a, b)
        s.HMM_MODEL = copy.deepcopy(s.HMM_MODEL)
        s.HMM_MODEL['scale'] = [0.] * 6
        self.assertEqual(s._hmm_observation(x, 2, 3, 4), [8.] * 6)
        rng = random.Random(611)
        for index in range(150):
            x = [rng.choice([-1, 1]) * 10. ** rng.uniform(-250, 250) for _ in range(15)]
            s._hmm_prediction(index * 50000, x, 1e250, 1e250, 1e250, .5)
            self.assertTrue(all(math.isfinite(p) and 0 <= p <= 1 for p in s.hmm_posterior))
            self.assertAlmostEqual(sum(s.hmm_posterior), 1., places=14)

    def test_cadence_warmup_long_gap_and_current_prediction(self):
        s = observe(self.classes['full']())
        s.on_order_book_change(OrderBookSnapshot(1, [], []), [])
        self.assertIsNone(s.hmm_started)
        s.on_order_book_change(snapshot(100), [])
        self.assertEqual(s.hmm_started, 100)
        posterior = s.hmm_posterior[:]
        s.on_order_book_change(snapshot(50099, bq=100), [])
        self.assertEqual(s.hmm_posterior, posterior)
        self.assertEqual(s.hmm_updated, 100)
        s.on_order_book_change(snapshot(50100, bq=100), [])
        self.assertEqual(s.hmm_updated, 50100)
        self.assertNotEqual(s.hmm_posterior, posterior)
        x = [0.] * 15
        self.assertEqual(s._hmm_prediction(60000099, x, 2, 50, 60, .7), .7)
        first = s._hmm_prediction(60000100, x, 2, 50, 60, .7)
        held = s.hmm_posterior[:]
        second = s._hmm_prediction(60000101, x, 2, 50, 60, -.7)
        self.assertNotEqual(first, second)
        self.assertEqual(s.hmm_posterior, held)
        expected = self.classes['full']()
        expected.hmm_posterior = held
        expected._hmm_step(s._hmm_observation(x, 2, 50, 60))
        s._hmm_prediction(10**12, x, 2, 50, 60, .7)
        self.assertEqual(s.hmm_posterior, expected.hmm_posterior)

    def test_hard_weights_do_not_harden_filter_and_clip(self):
        s = self.classes['a03_hard']()
        s.HMM_MODEL = copy.deepcopy(s.HMM_MODEL)
        s.HMM_MODEL['calibration_a'] = [-.5, 0, .5]
        s.HMM_MODEL['calibration_b'] = [0, 1, 2]
        s._hmm_prediction(0, [0.] * 15, 2, 50, 60, 1.)
        result = s._hmm_prediction(60000000, [0.] * 15, 2, 50, 60, 1.)
        index = max(range(3), key=lambda i: s.hmm_posterior[i])
        self.assertEqual(result, s.HMM_MODEL['calibration_a'][index] + s.HMM_MODEL['calibration_b'][index])
        self.assertTrue(all(0 < p < 1 for p in s.hmm_posterior))
        self.assertLessEqual(abs(s._hmm_prediction(60000001, [0.] * 15, 2, 50, 60, 6.)), 6.)

    def test_prefix_independence_and_identity_affine(self):
        histories = []
        for future in (snapshot(70000000), snapshot(70000000, bid=500, ask=503)):
            base = observe(self.classes['baseline']())
            s = observe(self.classes['full']())
            s.HMM_MODEL = copy.deepcopy(s.HMM_MODEL)
            s.HMM_MODEL['calibration_a'] = [0.] * 3
            s.HMM_MODEL['calibration_b'] = [1.] * 3
            history = []
            for snap in [snapshot(0), snapshot(50000, bq=100), snapshot(60000000), snapshot(60010000, aq=150)]:
                base.on_order_book_change(snap, [])
                s.on_order_book_change(snap, [])
                self.assertEqual(base.pred, s.pred)
                history.append((s.pred, tuple(s.hmm_posterior)))
            s.on_order_book_change(future, [])
            histories.append(history)
        self.assertEqual(histories[0], histories[1])

    def test_actual_callback_passive_take_channels(self):
        results = {}
        for name in ('baseline', 'full', 'a06_passive_only', 'a07_takes_only'):
            s = self.classes[name]()
            s.IMPJ_K = s.SNIPE = s.VG_TH = 0
            s.COEF = (0.,) * 15
            s.INTERCEPT = .8
            s.PULL_TH = .9
            sides, takes = [], []
            s._side = lambda sign, target: sides.append((sign, target))
            s._take = lambda sign, price, now: takes.append((sign, price))
            if name != 'baseline':
                s.HMM_MODEL = copy.deepcopy(s.HMM_MODEL)
                s.HMM_MODEL['calibration_a'] = [.5] * 3
                s.HMM_MODEL['calibration_b'] = [2.] * 3
            s.on_order_book_change(snapshot(0), [])
            sides.clear()
            takes.clear()
            s.on_order_book_change(snapshot(60000000), [])
            results[name] = (s.pred, sides[:], takes[:])
        base, full, passive, take = (results[n] for n in ('baseline', 'full', 'a06_passive_only', 'a07_takes_only'))
        self.assertEqual(passive[:2], full[:2])
        self.assertEqual(passive[2], base[2])
        self.assertEqual(take[:2], base[:2])
        self.assertEqual(take[2], full[2])
        self.assertNotEqual(base[1], full[1])
        self.assertFalse(base[2])
        self.assertTrue(full[2])

    def test_disabled_and_identity_full_order_private_fill_trace(self):
        reference = module(ROOT / 'simulator/simulator.py', 'simulator._hmm_reference')
        reference.ExchangeSimulator = reference.PythonExchangeSimulator
        reference.OrderBook = reference.PythonOrderBook
        tape = self.directory / 'tape.csv'
        tape.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                        '0,Insert,1,B,100,100,G\n.001,Insert,2,A,100,102,G\n'
                        '.02,Insert,3,A,1000,98,F\n.04,Insert,4,B,1000,104,F\n'
                        '60.01,Insert,5,B,100,100,G\n60.03,Insert,6,A,1000,98,F\n'
                        '60.05,Insert,7,A,100,102,G\n60.07,Insert,8,B,1000,104,F\n')
        all_results = []
        for engine in (reference, simulator):
            traces = []
            for name in ('baseline', 'disabled', 'full'):
                parent = self.classes[name]

                class Traced(parent):
                    def __init__(self):
                        super().__init__()
                        self.trace = []
                        if name == 'full':
                            self.HMM_MODEL = copy.deepcopy(self.HMM_MODEL)
                            self.HMM_MODEL['calibration_a'] = [0.] * 3
                            self.HMM_MODEL['calibration_b'] = [1.] * 3

                    def send_order(self, request):
                        self.trace.append(('send', self.now_us(), request.model_dump(mode='json')))
                        return super().send_order(request)

                    def cancel_order(self, oid):
                        self.trace.append(('cancel', self.now_us(), oid))
                        return super().cancel_order(oid)

                    def modify_order(self, oid, quantity):
                        self.trace.append(('modify', self.now_us(), oid, quantity))
                        return super().modify_order(oid, quantity)

                    def on_private_order_update(self, event):
                        self.trace.append(('private', event.model_dump(mode='json')))
                        return super().on_private_order_update(event)

                strategy = Traced()
                result = engine.ExchangeSimulator(strategy, engine.SimulationConfig(
                    public_depth=20, max_position=100, max_potential_position=1000,
                    position_breach_penalty_per_second=10000, order_accept_delay_ms=5)).run(tape)
                traces.append((strategy.trace, result.pnl, result.cash, result.inventory,
                               result.fills, result.traded_volume, result.breach_penalty))
                self.assertGreater(result.fills, 0)
                self.assertTrue(any(event[0] == 'cancel' for event in strategy.trace))
            self.assertEqual(traces[0], traces[1])
            self.assertEqual(traces[0], traces[2])
            all_results.append(traces[0])
        self.assertEqual(all_results[0], all_results[1])


if __name__ == '__main__':
    unittest.main()
