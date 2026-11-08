"""Streaming short-history trade predictor. No orders are submitted.

Call update(timestamp_us, public_trades); after two seconds it returns probabilities
for aggressive activity in (now+5ms, now+105ms]. All market takers are an anonymous
bot proxy. Unfilled IOC requests are invisible and are not prediction targets.
"""
from array import array
from collections import deque
from math import exp, log1p

from simulator.strategy import BaseStrategy


class TradeHistoryPredictor(BaseStrategy):
    MODEL_KIND = 'logistic'
    MODEL_ARTIFACT = {'kind': 'logistic', 'coef': [[0.007886710722162585, -0.011126779397811428, 0.0, 0.006635427452610552, -0.03158961587059922, -0.001796946091898523, 0.004910974979220936, -0.020553110144541857, 0.00748492800653552, -0.0011615994115937776, -0.0038570523278849025, -0.029001431473555033, -0.01778763165302123, -0.0024038351820383276, -0.011016034342236414, -0.02421066119529644, -0.01827300583340179, 0.0058934170144256, -0.0031314399422546326, 0.007886710722162585, 0.016516941939569124, -0.021278023945953604, -0.013096189025506756, 0.00015978203628668684, 0.025807564670598086, -0.012197652300696941, 0.004023282378920827, -0.004500033186553786, 0.015362805542962696, -0.010427301786948574, 0.014486821801971337, 0.003628534479669335, 0.00943586833414747, -0.011075738054026016, -0.009688191536305906, -0.00057577011742596, -0.009404007354952832, -0.0060121325382755265, 0.00807930624744349, 0.008981096021192065, -0.0009446646236434258, -0.00743423774593642, -0.012229615614945446, -0.007618821193970884, 0.005984060536276796, -0.0007115655155153882, 0.005506847051185421, 0.012826162701773124, 0.008438878760729596, 0.0078637287879227, -0.0044004939902139864], [-0.009973840421344374, -0.016890076705816593, 0.0, -0.06465805563156278, -0.041526793765926835, 0.016676747253291522, 0.01055293527780445, -0.024041928154344788, -0.08992082630822987, 0.01656588549788479, 0.011317194588643718, -0.01280215179201834, -0.03386098320487425, 0.016478878988829476, 0.002430897048954629, 0.002729547928862468, 0.0005129717864760146, 0.036224902774590194, -0.021897700888443613, -0.009973840421344374, -0.012726074377273635, -0.022482376136150464, 0.04061693487085226, 0.023587324925845008, -0.0035095269109747737, -0.01408623669381026, 0.007022517309379987, 0.0021522906090927856, 0.005375109077185442, -0.013791093632614437, 0.016123888207443954, 0.0049754917979913495, -0.007737335903875396, 0.006118973058502025, -0.0022864760542337893, -0.005928014125956524, -0.0019813214563702526, -0.011739847091721831, 0.014291260599718837, -0.011187051136213341, -0.012403779668596968, -0.0029116020438282545, 0.004338638519540826, 0.01291474549264888, 0.010693235014033048, -0.010073518590060435, -0.00795840528709904, -0.019841814083156658, -0.005088793785993198, -0.006495251812064833, 0.021481538046092888], [0.014198020588788664, -0.02207909418869082, 0.0, -0.06028018694335539, -0.08065934490352844, -0.00029546502537391387, 0.01718181166541804, -0.027170088164376743, 0.024999594924707137, -0.003885248321232984, -0.0007362433475102917, -0.02169535056957376, -0.003909451867370339, -0.016924633801280196, 0.010315788974302874, -0.002881954741526355, 0.005527982950578584, 0.004544748838367706, 0.016845611270428412, 0.014198020588788664, -0.00209758486758876, -0.011318004114086897, -0.031441518056681585, -0.023791283031292704, -0.005437036693852737, 0.0006555557968780185, -0.02186926835552413, -0.0028727974512274108, -0.0016098498350026642, 0.002052084573029525, -0.014141814038597674, -0.006986006479204285, -0.00579429003566527, 0.0018753020338946737, 0.020584746243534582, 0.015231246773432867, 0.007718099862518796, -0.0026098575794331917, -0.014158848163519283, -0.0037096704145073087, 0.0018567936414475483, -0.0003396403925885258, -0.003052094666449912, 0.01063718231533063, -0.010893749185253819, 0.01702443020243952, -0.02314272925804977, 0.012758037948809364, 0.0016153371054822329, 0.007906128997228873, -0.02114600903212503], [-0.012110890889602328, 0.050095950292318614, 0.0, 0.11830281512231323, 0.1537757545400574, -0.014584336136019201, -0.032645721922443555, 0.07176512646326595, 0.05743630337698688, -0.011519037765057801, -0.006723898913247472, 0.06349893383514632, 0.055558066725265545, 0.002849589994488464, -0.0017306516810213352, 0.02436306800796029, 0.0122320510963473, -0.04666306862738356, 0.008183529560270061, -0.012110890889602328, -0.0016932826947063226, 0.05507840419619083, 0.0039207722113376135, 4.4176069158388006e-05, -0.016861001065770664, 0.025628333197629433, 0.010823468667223111, 0.005220540028687266, -0.01912806478514546, 0.022166310846533418, -0.016468895970816404, -0.0016180197984555053, 0.004095757605393692, 0.0030814629616298054, -0.008610078652994511, -0.008727462530054058, 0.0036672289488042247, 0.0203618372094306, -0.00821171868364308, 0.005915625529528021, 0.011491650650792998, 0.010685480182353789, 0.010943071761854993, -0.015933106614011518, -0.005783546365055918, -0.00623934609686339, 0.025594287493963426, -0.005742386567424958, -0.004965422080219042, -0.009274605973087012, 0.004064964976247241]], 'intercept': [1.1887523443725319, 0.4075123188820912, 0.03735324606234473, -1.6336179093177914]}
    COLLECT = False
    RECORD_PREDICTIONS = False
    SAMPLE_US = 10000
    LOOKBACK_US = 2000000
    DELAY_US = 5000
    HORIZON_US = 100000
    FEATURE_NAMES = (
        'last_sign', 'log_age_ms', 'recent_count',
        *tuple(name + '_' + str(width) for width in (20000, 100000, 500000, 2000000)
               for name in ('buy_count', 'sell_count', 'log_buy_volume', 'log_sell_volume')),
        *tuple(name + '_' + str(lag) for lag in range(8)
               for name in ('sign', 'log_size', 'log_gap_ms', 'price_change')),
    )

    def __init__(self, MODEL_KIND='logistic'):
        super().__init__()
        if MODEL_KIND not in ('constant', 'markov', 'logistic', 'tree'):
            raise ValueError('Unknown model kind')
        self.MODEL_KIND = MODEL_KIND
        self.window = deque()
        self.recent = deque(maxlen=9)
        self.started_us = None
        self.last_us = None
        self.bucket = None
        self.latest = None
        self.sample_times = array('q')
        self.information_starts = array('q')
        self.feature_rows = array('d')
        self.probability_rows = array('d')
        self.trade_events = array('d')

    def update(self, now, trades):
        if self.last_us is not None and now < self.last_us:
            raise ValueError('Trade callbacks must be chronological')
        self.last_us = now
        if self.started_us is None:
            self.started_us = now
        grouped = {}
        for trade in trades:
            if trade.taker_owner != 'market':
                continue
            if trade.timestamp_us > now or trade.timestamp_us < self.started_us:
                raise ValueError('Trade timestamp outside observed callback history')
            sign = 1 if trade.book_side == 'ask' else -1
            key = trade.taker_order_id
            if key not in grouped:
                grouped[key] = [trade.timestamp_us, sign, 0, 0.]
            row = grouped[key]
            if row[0] != trade.timestamp_us or row[1] != sign:
                raise ValueError('One taker has inconsistent time or side')
            row[2] += trade.quantity
            row[3] += trade.price * trade.quantity
        for timestamp, sign, quantity, value in grouped.values():
            event = (timestamp, sign, quantity, value / quantity)
            self.window.append(event)
            self.recent.append(event)
            if self.COLLECT or self.RECORD_PREDICTIONS:
                self.trade_events.extend(event)
        while self.window and self.window[0][0] <= now - self.LOOKBACK_US:
            self.window.popleft()
        if now - self.started_us < self.LOOKBACK_US or now // self.SAMPLE_US == self.bucket:
            return self.latest
        self.bucket = now // self.SAMPLE_US
        x = self.features(now)
        information_start = max(self.started_us, now - self.LOOKBACK_US)
        if self.recent:
            information_start = min(information_start, self.recent[0][0])
        if self.COLLECT:
            self.sample_times.append(now)
            self.information_starts.append(information_start)
            self.feature_rows.extend(x)
        if self.MODEL_ARTIFACT is not None:
            p = self.predict_proba(x)
            self.latest = {'timestamp_us': now, 'p_buy': p[1] + p[3],
                           'p_sell': p[2] + p[3], 'p_any': 1. - p[0], 'classes': p}
            if self.RECORD_PREDICTIONS and not self.COLLECT:
                self.sample_times.append(now)
                self.information_starts.append(information_start)
                self.probability_rows.extend(p)
        return self.latest

    def features(self, now):
        recent = list(self.recent)
        last = recent[-1] if recent else None
        x = [last[1] if last else 0,
             log1p((now - last[0]) / 1000.) if last else log1p((now - self.started_us) / 1000.),
             min(8, len(recent))]
        for width in (20000, 100000, 500000, 2000000):
            bc = sc = bv = sv = 0
            for timestamp, sign, quantity, _ in self.window:
                if timestamp > now - width:
                    if sign > 0:
                        bc += 1
                        bv += quantity
                    else:
                        sc += 1
                        sv += quantity
            x.extend((bc, sc, log1p(bv), log1p(sv)))
        for lag in range(8):
            index = len(recent) - 1 - lag
            if index < 0:
                x.extend((0, 0., 0., 0.))
            else:
                timestamp, sign, quantity, price = recent[index]
                previous = recent[index - 1] if index > 0 else None
                x.extend((sign, log1p(quantity),
                          log1p((timestamp - previous[0]) / 1000.) if previous else 0.,
                          price - previous[3] if previous else 0.))
        return x

    def predict_proba(self, x):
        model = self.MODEL_ARTIFACT
        if model['kind'] == 'constant':
            return list(model['probabilities'])
        if model['kind'] == 'markov':
            return list(model['probabilities'][int(x[0]) + 1])
        if model['kind'] == 'logistic':
            scores = [intercept + sum(c * value for c, value in zip(coef, x))
                      for intercept, coef in zip(model['intercept'], model['coef'])]
            peak = max(scores)
            weights = [exp(score - peak) for score in scores]
            total = sum(weights)
            return [value / total for value in weights]
        node = 0
        while model['left'][node] != -1:
            node = (model['left'][node] if x[model['feature'][node]] <= model['threshold'][node]
                    else model['right'][node])
        return list(model['probabilities'][node])

    def on_order_book_change(self, snapshot, trades):
        self.update(self.now_us(), trades)

    def on_private_order_update(self, event):
        pass
