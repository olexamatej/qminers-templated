During premeasurement source provenance verification, a textual assertion comparing
`baseline03-frozen.py` with only the soft-cap literal replaced to the selected raw
plan03 source failed. A diff established the sole additional difference was the
comment: original `# zero disables participation skew` versus selected
`# preregistered participation gate`. Selected raw source SHA-256
b61ef37ac768bb4a4e4cd2c51446f488b6faa7782c64a927ce891ecb8faec7 was verified and
preserved separately in `baseline03-selected-raw.py`; upstream commit0d6eac6.
This was a preparation assertion, with no failed economic run and no parameter
change. Exact comparator/own-off replay result equality is checked separately.
