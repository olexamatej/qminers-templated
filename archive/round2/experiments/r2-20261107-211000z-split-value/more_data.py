"""Supplementary prefix-length ablation registered before reading outer results."""
import importlib.util
from pathlib import Path

spec=importlib.util.spec_from_file_location('split_measure',Path(__file__).with_name('measure.py'))
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
rows=[]
for short,long,end in ((1350000041,3600000000,4800000000),(3600000000,4800000000,m.END)):
    fit=m.fitted(short)
    less=m.replay('more-data/fit'+str(short),.75,long,end,fit,'outer')
    more=m.replay('prefix'+str(long//60000000)+'/outer',.75,long,end,m.fitted(long),'outer')
    rows.append({'short_fit_end_us':short,'long_fit_end_us':long,'score_us':[long,end],
                 'short':less,'long':more,'more_minus_less_pnl':more['pnl']-less['pnl']})
m.write(m.OUT/'more-data.json',{'rows':rows,'primary_selection_unchanged':True})
print(rows)
