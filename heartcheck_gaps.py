import wfdb
import numpy as np

ann = wfdb.rdann('100', 'atr', pn_dir='mitdb', sampto=3000)

beat_symbols = ['N', 'A']
positions = [pos for pos, sym in zip(ann.sample, ann.symbol) if sym in beat_symbols]

gaps = np.diff(positions)
print("Gaps:", gaps)

median_gap = np.median(gaps)
percent_off = (gaps - median_gap) / median_gap * 100

print("Median gap:", median_gap)
print("Percent off:", np.round(percent_off))

cutoff =  5  # change this to your pick (in percent)

flagged = np.where(np.abs(percent_off) > cutoff)[0]
print("Flagged gap numbers:", flagged + 1)