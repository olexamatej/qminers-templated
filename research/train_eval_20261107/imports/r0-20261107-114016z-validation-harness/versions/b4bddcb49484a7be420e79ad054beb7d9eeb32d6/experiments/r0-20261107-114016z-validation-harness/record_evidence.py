"""Reproduce fixed controls, without accessing reserved final."""
from pathlib import Path
import json
import unittest
import harness as h
from test_harness import HEADER, ROWS, BUY

D = Path(__file__).resolve().parent


def main():
    fixture = D/"synthetic.csv"
    fixture.write_text(HEADER+ROWS)
    plan=h.make_plan(h.manifest(fixture, "deterministic hand-accounting fixture", "playground"))
    plan["windows"]["validation1"]=dict(start_us=10000,end_us=10000,reserved=False)
    planpath=D/"synthetic-plan.json"
    h.dump(planpath,plan)
    buy=D/"synthetic-buy.py";buy.write_text(BUY)
    bad=D/"synthetic-failure.py"
    bad.write_text(BUY.replace("self.sent = False","raise RuntimeError('intentional failure')"))
    runs=D/"runs"
    baseline=h.run(planpath,"validation1",D/"strategy.py",runs,diagnostic=True)
    candidate=h.run(planpath,"validation1",buy,runs,diagnostic=True,baseline=str(baseline))
    failure=h.run(planpath,"validation1",bad,runs)
    devbase=h.run(D/"development-plan.json","validation1",D/"strategy.py",runs)
    devcandidate=h.run(D/"development-plan.json","validation1",D/"strategy.py",runs,baseline=str(devbase))
    devlater=h.run(D/"development-plan.json","validation2",D/"strategy.py",runs)
    h.dump(D/"evidence.json",dict(synthetic=h.compare(baseline,candidate),
                                development=h.compare(devbase,devcandidate),
                                later=h.summarize(devlater),
                                runs={k:str(v.relative_to(D)) for k,v in dict(
                                    synthetic_baseline=baseline,synthetic_candidate=candidate,
                                    intentional_failure=failure,development_baseline=devbase,
                                    development_candidate=devcandidate,development_later=devlater).items()}))
    suite=unittest.defaultTestLoader.discover(str(D),pattern="test_*.py")
    with (D/"test-results.txt").open("w") as f:
        outcome=unittest.TextTestRunner(stream=f,verbosity=2).run(suite)
    if not outcome.wasSuccessful():
        raise RuntimeError("Contract tests failed")


if __name__=="__main__":
    main()
