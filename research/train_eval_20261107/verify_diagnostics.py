"""Reconcile completed split receipts against immutable replay outcomes."""
import json
from pathlib import Path
import subprocess
import sys
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(Path(__file__).parent))
from run_diagnostics import digest, resolve, bounds


def main():
    checks = []
    for split in ['train','eval']:
        index_path = ROOT/'research/train_eval_20261107'/f'existing-cohort-{split}-diagnostics/index.json'
        index = json.loads(index_path.read_text())
        assert index['all_completed'] and len(index['results']) == 25
        for row in index['results']:
            path = ROOT/row['path']
            assert digest(path) == row['sha256']
            receipt = json.loads(path.read_text())
            request, outcome, logs = resolve(row['run'],split)
            metrics = outcome['metrics']
            assert receipt['interval_us'] == list(bounds(split)[:2])
            assert receipt['r29']['total_filled_lots'] == metrics['traded_volume']
            assert Decimal(receipt['r29']['scenarios'][0]['stressed_pnl']) == Decimal(str(metrics['pnl']))
            assert abs(sum(b['contribution_pnl'] for b in receipt['r30']['blocks'])-metrics['pnl']) < 1e-9
            ledger, account = receipt['r30m']['fill_ledger'],receipt['r30m']['terminal_account']
            assert ledger['cash'] == metrics['cash'] and ledger['inventory'] == metrics['inventory']
            assert ledger['quantity'] == metrics['traded_volume']
            assert sum(ledger['block_quantity']) == ledger['quantity']
            assert account['pnl'] == metrics['pnl']
            assert abs(account['cash']+account['terminal_sweep_markout']-account['breach_penalty']-account['pnl']) < 1e-9
            checks.append({'split':split,'run':row['run'],'receipt_sha256':row['sha256'],'status':'passed'})
    tests=[]
    for directory in ['research/train_eval_20261107','research/experiment_alignment_20261107']:
        command=[sys.executable,'-m','unittest','discover','-s',directory,'-p','test_diagnostics.py','-v']
        result=subprocess.run(command,cwd=ROOT,capture_output=True,text=True)
        tests.append({'command':command,'exit_code':result.returncode,'stdout':result.stdout,'stderr':result.stderr})
        assert result.returncode == 0
    output={'status':'passed','accounting_reconciliations':checks,'tests':tests,
        'scope':'50 TRAIN/EVAL trading receipts reconciled to runner outcomes;82 initial receipt hashes and frozen TRAIN-model identity checked by6 new tests;4 existing adapter tests'}
    print(json.dumps(output,indent=2))


if __name__=='__main__':
    main()
