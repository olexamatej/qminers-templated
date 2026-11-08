"""Causal HB8 forecast diagnostics outside the standalone strategy."""
from collections import deque

import numpy as np

FIELDS = ('prediction', 'base', 'u_richer', 'u_blend', 'r_alt', 'base_flow',
          'base_bounded_nonflow', 'base_unbounded_nonflow')
FLOW = (4, 5, 6, 13, 14, 15)
BOUNDED_NONFLOW = (0, 1, 2, 3, 10, 11, 12, 17, 18, 19, 20)
UNBOUNDED_NONFLOW = (7, 8, 9, 16, 21, 22, 23, 24)


class ForecastObserver:
    def __init__(self, strategy, interval):
        if len(strategy.COEF) != 25 or len(strategy.U_ECOEF) != 105:
            raise ValueError('Forecast observer requires the audited HB8 25+105 contract')
        self.strategy, self.interval = strategy, interval
        self.blocks = {}
        self.starts, self.ends = deque(), deque()
        self.previous_mid = self.previous_gate = None
        self.next_sample_us = interval[0]
        features, take = strategy._features, strategy._take

        def on_features(now, b1, a1, *args):
            result = features(now, b1, a1, *args)
            self._mature(now)
            block = self._block(now)
            gate = strategy.expert_weight
            if self.previous_gate is not None and gate != self.previous_gate:
                block['weight_updates'] += 1
                before = 0 if self.previous_gate == 0 else (2 if self.previous_gate == 1 else 1)
                after = 0 if gate == 0 else (2 if gate == 1 else 1)
                block['region_transitions'] += before != after
            self.previous_gate = gate
            if now >= self.next_sample_us:
                x = strategy.feature_x
                ext = strategy.ext + tuple(v for row in strategy.ema_state for v in row) + strategy.robust_values
                if len(ext) != len(strategy.U_ECOEF):
                    raise ValueError('HB8 extra feature length changed')
                contributions = [c * v for c, v in zip(strategy.COEF, x)]
                base = strategy.INTERCEPT + sum(contributions)
                richer = strategy.U_INTERCEPT + sum(c * v for c, v in zip(strategy.U_COEF, x))
                richer += strategy.U_EINTERCEPT + sum(c * v for c, v in zip(strategy.U_ECOEF, ext))
                blend_base = (strategy.U_BASE_INTERCEPT + sum(c * v for c, v in zip(strategy.U_BASE_COEF, x))
                              if strategy.U_PREFIX_BASE else base)
                blend = blend_base + strategy.U_MIX * (richer - blend_base)
                alt_coef = strategy.ALT_COEF if a1 - b1 == 1 else strategy.ALT_COEF_WIDE
                alt = sum(c * v for c, v in zip(alt_coef, x))
                block['values'].append([result[0], base, richer, blend, alt,
                    sum(contributions[i] for i in FLOW), sum(contributions[i] for i in BOUNDED_NONFLOW),
                    sum(contributions[i] for i in UNBOUNDED_NONFLOW)])
                self.starts.append([now + 5000, now + 1005000, now // 300000000, result[0], None,
                                    blend * strategy.skill_gain, alt])
                self.next_sample_us = now + 50000
            self.previous_mid = (b1 + a1) * .5
            return result

        def on_take(sign, price, now):
            before = strategy.n_take
            result = take(sign, price, now)
            self._block(now)['takes'] += strategy.n_take - before
            return result

        strategy._features, strategy._take = on_features, on_take

    def _block(self, now):
        return self.blocks.setdefault(now // 300000000, {'values': [], 'labels': [], 'weight_updates': 0, 'region_transitions': 0, 'takes': 0})

    def _mature(self, now):
        while self.starts and self.starts[0][0] < now:
            row = self.starts.popleft()
            row[4] = self.previous_mid
            self.ends.append(row)
        while self.ends and self.ends[0][1] < now:
            row = self.ends.popleft()
            self.blocks[row[2]]['labels'].append([row[3], self.previous_mid - row[4], row[5], row[6]])

    @staticmethod
    def _losses(rows):
        losses = {}
        for name, column in [('selected', 0), ('u_calibrated', 2), ('r_alt', 3)]:
            error = rows[:, column] - rows[:, 1]
            losses[name] = {'squared': float(np.mean(error ** 2)) if len(rows) else None,
                            'huber2_delta1_5': float(np.mean(np.where(abs(error) <= 1.5,
                                error ** 2, 3 * abs(error) - 2.25))) if len(rows) else None}
        return losses

    @staticmethod
    def _summary(values, labels, weight_updates, region_transitions, takes, seconds):
        x = np.asarray(values, dtype=float).reshape(-1, len(FIELDS))
        metrics = {name: {'mean': float(x[:, i].mean()), 'sd': float(x[:, i].std()),
                          'p95_abs': float(np.quantile(abs(x[:, i]), .95)),
                          'p99_abs': float(np.quantile(abs(x[:, i]), .99))}
                   for i, name in enumerate(FIELDS)} if len(x) else {}
        y = np.asarray(labels, dtype=float).reshape(-1, 4)
        tail = y[abs(y[:, 0]) >= .9]
        tail_metrics = {'count': len(tail), 'mean_abs_prediction': None, 'mean_signed_move': None}
        if len(tail):
            tail_metrics.update(mean_abs_prediction=float(abs(tail[:, 0]).mean()),
                                mean_signed_move=float((np.sign(tail[:, 0]) * tail[:, 1]).mean()))
        matured = {'count': len(y), 'mean_move': None, 'mse': None, 'slope_through_origin': None}
        if len(y):
            denom = float(np.sum(y[:, 0] ** 2))
            matured.update(mean_move=float(y[:, 1].mean()), mse=float(np.mean((y[:, 0] - y[:, 1]) ** 2)),
                           slope_through_origin=float(np.sum(y[:, 0] * y[:, 1]) / denom) if denom else None)
        matured['predictor_losses'] = ForecastObserver._losses(y)
        tail_metrics['predictor_losses'] = ForecastObserver._losses(tail)
        return {'sample_count': len(x), 'score_seconds': seconds, 'moments': metrics, 'labels': matured,
                'tail': tail_metrics, 'gate_weight_updates': weight_updates, 'gate_region_transitions': region_transitions, 'take_requests': takes,
                'takes_per_hour': takes * 3600 / seconds if seconds else None}

    def result(self):
        blocks = {}
        values, labels = [], []
        weight_updates = region_transitions = takes = 0
        for number, block in sorted(self.blocks.items()):
            lo, hi = max(self.interval[0], number * 300000000), min(self.interval[1], (number + 1) * 300000000)
            blocks[str(number)] = {**self._summary(block['values'], block['labels'], block['weight_updates'],
                                                   block['region_transitions'], block['takes'], (hi - lo) / 1000000),
                                   'score_interval_us': [lo, hi]}
            values.extend(block['values']); labels.extend(block['labels'])
            weight_updates += block['weight_updates']
            region_transitions += block['region_transitions']
            takes += block['takes']
        return {'schema_version': 3, 'overall': self._summary(values, labels, weight_updates, region_transitions, takes,
                    (self.interval[1] - self.interval[0]) / 1000000), 'blocks_300s': blocks,
                'unmatured_labels': len(self.starts) + len(self.ends),
                'final_expert_losses': [self.strategy.expert_loss0, self.strategy.expert_loss1],
                'definitions': {
                    'losses': 'Sampled raw-label squared/2xHuber(delta1.5) losses for selected prediction, calibrated U and R; tail selected by abs(final prediction)>=.9. These are not the exact 100ms expert EWMA. Actual final expert losses follow the strategy loss flag.',
                    'gate': 'Weight updates count any change; region transitions count changes among exactly 0 / between 0 and 1 / exactly 1.',
                    'sampling': 'First valid callback at least 50000us after previous sample; no backward filling.',
                    'label': 'Last valid market-only mid at t+1005000 minus at t+5000; mature strictly after endpoint.',
                    'tail': 'abs(final prediction)>=0.9; signed move is sign(prediction)*label, not fill markout.',
                    'contributions': {'flow_indices': FLOW, 'bounded_nonflow_indices': BOUNDED_NONFLOW,
                                      'unbounded_nonflow_indices': UNBOUNDED_NONFLOW,
                                      'intercept': self.strategy.INTERCEPT},
                    'contribution_scope': 'Disjoint HB25 base terms. Flow may already be bounded by tanh; U/R outputs recorded separately.',
                    'takes': 'Successful _take send count, not fills; denominator is score-window duration.',
                    'blocks': 'Absolute 300s tape blocks clipped to the score window; labels grouped by prediction time.',
                    'missing': 'EOF labels are excluded and counted, never carried into another fold.'}}
