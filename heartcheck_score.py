import wfdb
from scipy.signal import find_peaks

END = None    # first test: short piece. Change to None for the full recording
WINDOW = 54   # 150 ms at 360 samples per second

# 1. Load the signal and the cardiologist marks
record = wfdb.rdrecord('100', pn_dir='mitdb', sampto=END)
ann = wfdb.rdann('100', 'atr', pn_dir='mitdb', sampto=END)

# 2. Find your beats
peaks, _ = find_peaks(record.p_signal[:, 0], height=0.25, distance=100)

# 3. Keep only the marks that are heartbeats (drops things like '+')
beat_symbols = ['N', 'L', 'R', 'B', 'A', 'a', 'J', 'S', 'V', 'r',
                'F', 'e', 'j', 'n', 'E', '/', 'f', 'Q', '?']
doctor = [pos for pos, sym in zip(ann.sample, ann.symbol) if sym in beat_symbols]

# 4. For each doctor beat, look for a close beat of yours that isn't used yet
used = set()
matches = 0
for d in doctor:
    close = [p for p in peaks if abs(p - d) <= WINDOW and p not in used]
    if close:
        best = min(close, key=lambda p: abs(p - d))  # the nearest one
        used.add(best)
        matches += 1

# 5. Count what's left over
misses = len(doctor) - matches
false_alarms = len(peaks) - matches

print("Matches:", matches)
print("Misses:", misses)
print("False alarms:", false_alarms)

print("Missed at:", [int(d) for d in doctor if min(abs(peaks - d)) > WINDOW])
print("False alarm at:", [int(p) for p in peaks if p not in used])

import matplotlib.pyplot as plt

sig = record.p_signal[:, 0]
miss = [d for d in doctor if min(abs(peaks - d)) > WINDOW][0]
start, stop = max(miss - 720, 0), min(miss + 720, len(sig))

plt.plot(range(start, stop), sig[start:stop])
for p in peaks:
    if start <= p < stop:
        plt.plot(p, sig[p], 'ro')          # red dot = yours
for d in doctor:
    if start <= d < stop:
        plt.axvline(d, color='green', linestyle='--')  # green line = doctors
plt.axhline(0.25, color='gray')            # your height line
plt.show()