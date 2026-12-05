import wfdb

ann = wfdb.rdann('100', 'atr', pn_dir='mitdb', sampto=3000)

print("Cardiologist marks:", len(ann.sample))
print("Positions:", ann.sample)
print("Symbols:", ann.symbol)