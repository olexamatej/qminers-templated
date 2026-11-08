# M03 economic continuation, requested despite the failed M01 predictive gate

Attribution: olexamatej / gpt-6.1-sol / high (detected).
User now explicitly authorizes the full economic experiment. Earlier M01 negative
predictive evidence is preserved; no grid/threshold/model expansion.

Exactly four native train-only evaluations: parent, M00 OFF, M01 selector,
M02 reverse Improve/Touch (same Wait rule). Five expanding folds, fraction .375,
locked train [1095,3600000000)us; cold accounts, prefix market reconstruction.
Use original corrected C003 literal base/FV coefficients available at 1350s,
fixed identically in all four policies. This differs from the prior refitted
195388.53 baseline: fresh parent run is the only economic comparator here.
No validation/test or organizer submission.

`maker-value-v1` fits the frozen M01 dataset only on complete labels inside each
past training prefix, exporting per-fold means/scales and ridge coefficients.
Six declared inputs, ridge lambda32, target Touch and Improve-Touch, Wait=0,
no clipping or tuning. Explicit source/artifact hashes; no future-fold weights
embedded in a strategy schedule. Base coefficients remain fixed; maker model
is fitted before each fold and frozen during it. The M01 flat/no-own-order
approximate FIFO dataset remains a distribution/label limitation.

Only newly submitted maker quantities are changed, at parent target >= same-side
touch and spread>=2. Existing IOC and reducing-only quantities keep parent logic.
Parent inventory limits and order-count slots stay unchanged. Closing qty is
min(new qty, max(0,-side*inventory - all same-side outstanding residuals)),
including pending cancels and IOC. Closing sends first at parent price; opening
remainder independently chooses touch+side tick, touch, or Wait. Same-side
orders consume closing capacity even when a pending cancel was excluded by
parent OVERSUB from total quote sizing. Future fills can change actual economic
opening/closing roles; a submission label is no permanent fill classification.

Parent cancellations/keep rules otherwise persist. A selector-created Touch
quote is retained when the parent still wants Improve, so new price selection
alone does not repeatedly discard its queue. Wait does not cancel existing
quotes. Opening quotes follow parent lifetime/guards, not a new 250ms expiry;
250ms is the training probe exposure assumption, an explicit policy-label mismatch.
No new blanket inventory cap or forecast threshold. Spread1 and deeper parent
quotes are out of training domain and keep parent behavior.

Economic pass: >=2% whole-policy PnL, paired block t>=2 (30/60/150s max SE),
>=3/5 positive folds, total penalties and max sampled fold DD <=parent; inspect
concentration and reversal. OFF must match all fold metrics and PnL curves exactly.
No automatic promotion or further sweep. Compare per-fold fits and record all failures.

## Engineering correction before interpreting selector results

The initial M01/M02 implementations duplicated market touch volume into queue-ahead. Before interpreting those outcomes, the code review identified missing own FIFO residuals. Final M01-v2/M02-v2 add same-side own quantity at touch or better, including pending/closing orders, to the queue input only. Touch volume remains market-only. This is the originally requested input, not a new feature or tuning grid. The flat training data still has collinear queue/touch features, so extrapolation to live own queues is a limitation. Initial two attempts and their records remain retained as superseded technical attempts. Four final policy types, six physical jobs total (two corrected repeats); no additional economic variants. Parent/OFF behavior is unaffected by this enabled-branch correction.
