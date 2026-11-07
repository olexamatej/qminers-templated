"""Sample audited take-model outputs and matured market-only labels without actions."""
from collections import deque
import numpy as np


class SignalObserver:
    def __init__(self, strategy, interval):
        self.strategy, self.interval = strategy, interval
        self.starts, self.ends = deque(), deque()
        self.rows = []
        self.last_mid = None
        self.next_us = interval[0]
        signal = strategy._take_signal

        def capture(now, historical):
            value = signal(now, historical)
            self.mature(now)
            if now >= self.next_us:
                outputs = strategy.model_output
                row = [now, value, *outputs, historical, None, None]
                self.starts.append([now+5000, now+1005000, row])
                self.next_us = now+50000
            self.last_mid = strategy.last_mid
            return value
        strategy._take_signal = capture

    def mature(self, now):
        while self.starts and self.starts[0][0] < now:
            row = self.starts.popleft()
            row[2][-2] = self.last_mid
            self.ends.append(row)
        while self.ends and self.ends[0][1] < now:
            row = self.ends.popleft()[2]
            row[-1] = self.last_mid-row[-2]
            self.rows.append(row)

    def result(self):
        data = np.asarray(self.rows, dtype=float).reshape(-1, 9)
        p, y = data[:,1], data[:,-1]
        result = dict(count=len(y), corr=None, mse=None, direction_accuracy=None,
                      calibration_slope=None, mean_prediction=None, tail_count=0, calibration=[])
        if len(y):
            nonzero = (p!=0)&(y!=0)
            den = float(p@p)
            result.update(corr=float(np.corrcoef(p,y)[0,1]) if np.std(p)>0 and np.std(y)>0 else None,
                          mse=float(np.mean((p-y)**2)),
                          direction_accuracy=float(np.mean(np.sign(p[nonzero])==np.sign(y[nonzero]))) if nonzero.any() else None,
                          directional_count=int(nonzero.sum()), calibration_slope=float(p@y/den) if den else None,
                          mean_prediction=float(p.mean()), tail_count=int((abs(p)>=.85).sum()),
                          prediction_p05_p50_p95=np.quantile(p,[.05,.5,.95]).tolist())
            for subset in np.array_split(np.argsort(p,kind='stable'),10):
                if len(subset): result['calibration'].append(dict(n=len(subset),prediction=float(p[subset].mean()),move=float(y[subset].mean())))
            if self.strategy.MODEL in ('logistic','table','signmag'):
                hurdle = 0. if self.strategy.MODEL=='signmag' else self.strategy.LABEL_H
                metrics=[]
                for column,sign in ((4,1),(5,-1)):
                    prob = np.clip(data[:,column],1e-12,1-1e-12)
                    truth = (y<=0) if self.strategy.MODEL=='signmag' and sign==-1 else sign*y>hurdle
                    metrics.append(dict(label=('positive/nonpositive sign head' if self.strategy.MODEL=='signmag' else f'signed move>{hurdle}'),count=len(y),positive=int(truth.sum()),brier=float(np.mean((prob-truth)**2)),
                        log_loss=float(-np.mean(truth*np.log(prob)+(1-truth)*np.log(1-prob)))))
                result['probability_buy_sell']=metrics
            if self.strategy.MODEL=='quantile':
                metrics=[]
                for column,q in ((2,self.strategy.QUANTILE),(3,1-self.strategy.QUANTILE)):
                    error=y-data[:,column]
                    metrics.append(dict(q=q,pinball=float(np.mean(np.maximum(q*error,(q-1)*error))),
                                        coverage=float(np.mean(y<=data[:,column]))))
                result['quantile_upper_lower']=metrics
                result['interval_width_mean']=float(np.mean(data[:,2]-data[:,3]))
        return dict(schema_version=1,overall=result,unmatured_labels=len(self.starts)+len(self.ends),
                    definitions=dict(sampling='First callback at least50ms after previous sample; no backward fill.',
                     label='market-only mid(t+1005000us)-mid(t+5000us); all same-timestamp events before maturation.',
                     prediction='Chosen take-policy signal in ticks; gated-out predictions are zero. Quantiles are not expected PnL.',
                     probabilities='Separate directional event probabilities; not counterfactual fill rewards.',
                     missing='Final immature labels excluded and counted; no validation/test data.'))
