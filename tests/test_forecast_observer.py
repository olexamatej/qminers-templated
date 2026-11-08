from pathlib import Path
import unittest

from experiment_tools.forecast_observer import ForecastObserver
from simulator.main import load_strategy_from_file
from simulator.models import BookOrderView, OrderBookSnapshot, Side

PATH = Path(__file__).resolve().parents[1] / 'strategies/hybrid_mm_hb8.py'


def features(s, now, bid):
    book = OrderBookSnapshot(now, [BookOrderView('b', Side.BUY, bid, 200, 'market')],
                             [BookOrderView('a', Side.SELL, bid + 1, 150, 'market')])
    s.robust_values = s._robust(now, [])
    s.ext = s._extra(book, [], bid, bid + 1, 200, 150, 1, 1)
    return s._features(now, bid, bid + 1, 200, 150, 0, 0, 1, 1, [])


class ForecastTests(unittest.TestCase):
    def test_same_timestamp_endpoint_is_finalized_only_after_all_updates(self):
        s = load_strategy_from_file(PATH)
        observer = ForecastObserver(s, (0, 2000000))
        for now, bid in [(0, 100), (5000, 110), (1005000, 120), (1005000, 121)]:
            features(s, now, bid)
        self.assertEqual(observer.result()['overall']['labels']['count'], 0)
        features(s, 1006000, 130)
        result = observer.result()
        self.assertEqual(result['overall']['labels']['count'], 1)
        self.assertEqual(result['overall']['labels']['mean_move'], 11)
        self.assertEqual(result['unmatured_labels'], 1)
        self.assertEqual(result['overall']['sample_count'], 2)

    def test_instrumentation_and_future_perturbation_preserve_prior_predictions(self):
        plain, observed, perturbed = (load_strategy_from_file(PATH) for _ in range(3))
        observer = ForecastObserver(observed, (0, 2000000))
        other = ForecastObserver(perturbed, (0, 2000000))
        prefix = [(0, 100), (100000, 101), (200000, 99), (300000, 102)]
        for now, bid in prefix:
            expected = features(plain, now, bid)
            self.assertEqual(features(observed, now, bid), expected)
            self.assertEqual(features(perturbed, now, bid), expected)
        before = observer.result()['overall']['moments']
        self.assertEqual(before, other.result()['overall']['moments'])
        features(perturbed, 400000, 200)
        self.assertEqual(observer.result()['overall']['moments'], before)
        self.assertEqual(observed.feature_x, plain.feature_x)
        self.assertEqual(observed.transfer_pending, plain.transfer_pending)

    def test_empty_and_unmatured_windows_have_no_fabricated_label_metrics(self):
        s = load_strategy_from_file(PATH)
        observer = ForecastObserver(s, (1350000041, 1800000032))
        result = observer.result()
        self.assertEqual(result['overall']['sample_count'], 0)
        self.assertIsNone(result['overall']['labels']['mse'])
        features(s, 1350000041, 100)
        result = observer.result()
        self.assertEqual(result['unmatured_labels'], 1)
        self.assertEqual(result['overall']['tail']['count'], 0)
        self.assertIsNone(result['overall']['tail']['mean_signed_move'])
        self.assertEqual(result['blocks_300s']['4']['score_interval_us'], [1350000041, 1500000000])

    def test_tail_losses_preserve_raw_errors_and_do_not_confuse_experts(self):
        result = ForecastObserver._summary([], [[4,0,2,-2],[.1,10,1,2]],0,0,0,1)
        self.assertEqual(result['labels']['count'],2)
        self.assertEqual(result['tail']['count'],1)
        losses=result['tail']['predictor_losses']
        self.assertEqual(losses['selected']['squared'],16)
        self.assertEqual(losses['selected']['huber2_delta1_5'],9.75)
        self.assertEqual(losses['u_calibrated']['squared'],4)
        self.assertEqual(losses['r_alt']['squared'],4)
        self.assertEqual(result['labels']['predictor_losses']['selected']['squared'],(16+9.9**2)/2)

    def test_continuous_weight_changes_are_not_all_region_transitions(self):
        s = load_strategy_from_file(PATH)
        original = s._features
        weights = iter([0, .2, .4, 1, .8, 0])
        def controlled(*args):
            value = original(*args)
            s.expert_weight = next(weights)
            return value
        s._features = controlled
        observer = ForecastObserver(s, (0, 2000000))
        for i in range(6):
            features(s, i * 100000, 100)
        result = observer.result()['overall']
        self.assertEqual(result['gate_weight_updates'], 5)
        self.assertEqual(result['gate_region_transitions'], 4)
