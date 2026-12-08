import wfdb
from scipy.signal import find_peaks

record = wfdb.rdrecord('100', pn_dir='mitdb', sampto=3000)
signal = record.p_signal[:, 0]

peaks, _ = find_peaks(signal, height=0.25, distance=100)
print("Beats found:", len(peaks))

print("Positions:", peaks)