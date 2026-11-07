"""Independently verify an upper certificate with Fractions and range scans.

Usage: python verify_certificate.py INPUT.csv[.gz] result.json
This verifies the upper end; it does not rerun the feasible incumbent.
"""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from maximum_pnl import opportunities


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('result', type=Path)
    args = parser.parse_args()
    record = json.loads(args.result.read_text())
    tape = opportunities(args.data, record['bucket_seconds'])
    certificate = record['certificate']
    curve = [Fraction(value, 1000) for value in certificate['reference_milliticks']]
    assert tape['csv_sha256'] == record['csv_sha256'], 'Wrong input tape'
    assert tape['knots'] == certificate['knots_us'], 'Wrong time grid'
    assert len(curve) == len(tape['knots']), 'Wrong curve length'
    assert tape['roundoff_allowance'] == certificate['components']['roundoff_allowance'], 'Wrong numerical allowance'
    execution = sum(qty * max(0, (max(curve[start:end + 1]) - price) if side == 'A'
                             else (price - min(curve[start:end + 1])))
                    for (side, price, start, end), qty in tape['groups'].items())
    carry = sum(max(100 * abs(curve[i + 1] - curve[i]),
                    1000 * abs(curve[i + 1] - curve[i]) - Fraction(10000 * (end - start), 1000000))
                for i, (start, end) in enumerate(zip(tape['knots'], tape['knots'][1:])))
    terminal = 1000 * max(0, tape['max_price'] - curve[-1], curve[-1] - 1)
    value = execution + carry + terminal + tape['roundoff_allowance']
    assert value == Fraction(int(certificate['exact_numerator']), certificate['denominator']), 'Wrong numerator'
    assert -(-value.numerator // value.denominator) == record['upper_bound'], 'Wrong upper bound'
    assert record['lower_bound'] <= value, 'Inconsistent interval'
    print(f'Upper certificate verified exactly: {value}')


if __name__ == '__main__':
    main()
