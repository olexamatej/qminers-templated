import importlib.util
from pathlib import Path
import tempfile
import unittest

from simulator.models import OrderRequest, OrderType, Side
from simulator.simulator import ExchangeSimulator
from simulator.strategy import BaseStrategy

SPEC = importlib.util.spec_from_file_location('alignment_risk_checks', Path(__file__).with_name('risk_checks.py'))
risk_checks = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(risk_checks)


class BuyOnce(BaseStrategy):
    def __init__(self):
        super().__init__()
        self.sent = False

    def on_order_book_change(self, snapshot, trades):
        if snapshot.asks and not self.sent:
            self.sent = True
            self.send_order(OrderRequest(side=Side.BUY, price=100, quantity=1, order_type=OrderType.IOC))


class LatencyStress(unittest.TestCase):
    def test_only_delay_changes_config_and_real_matching_respects_delay(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            tape = root / 'tape.csv'
            tape.write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
                            '0,Insert,a,A,1,100,G\n'
                            '0.020,Cancel,a,,,,\n'
                            '0.100,Insert,b,B,1,99,G\n')
            volumes = []
            configs = []
            for delay in (10, 50):
                logs = root / str(delay)
                logs.mkdir()
                config = risk_checks.config_for(delay, logs)
                configs.append({k: v for k, v in config.model_dump().items() if not k.endswith('_log_path')})
                result = ExchangeSimulator(BuyOnce(), config).run(tape)
                volumes.append(result.traded_volume)
            self.assertEqual(volumes, [1, 0])
            configs[0].pop('order_accept_delay_ms')
            configs[1].pop('order_accept_delay_ms')
            self.assertEqual(configs[0], configs[1])

    def test_unregistered_delay_is_rejected(self):
        with self.assertRaises(ValueError):
            risk_checks.config_for(17, Path('/tmp'))


if __name__ == '__main__':
    unittest.main()
