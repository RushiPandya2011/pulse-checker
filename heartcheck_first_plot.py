import wfdb

record = wfdb.rdrecord('100', pn_dir='mitdb', sampto=3000)
wfdb.plot_wfdb(record=record, title='Record 100 - first heartbeats')