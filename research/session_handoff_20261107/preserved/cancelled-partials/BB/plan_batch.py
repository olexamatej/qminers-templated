from pathlib import Path
import json,sys
O=Path('/tmp/push1m/BB')
old='/home/dev/projects/personal/qminers-templated/data/snapshots/dd4e00e281abe50c9a19e16c147ccbc0b5b69835fee567f00136402ef1e01d08.csv'
configs={
 'off':{'BB_MODE':0},
 'tail1':{'BB_MODE':1,'BB_GATE_LO':.75,'BB_GATE_HI':.9,'BB_TAU_US':60000000},
 'tailfast':{'BB_MODE':1,'BB_GATE_LO':.8,'BB_GATE_HI':.9,'BB_TAU_US':30000000},
 'tailhard':{'BB_MODE':1,'BB_GATE_LO':.9,'BB_GATE_HI':.9,'BB_TAU_US':60000000},
 'tailslow':{'BB_MODE':1,'BB_GATE_LO':.8,'BB_GATE_HI':.9,'BB_TAU_US':180000000},
 'value1':{'BB_MODE':2,'BB_VALUE_LO':.06,'BB_VALUE_HI':.12,'BB_TAU_US':120000000},
 'value2':{'BB_MODE':2,'BB_VALUE_LO':.10,'BB_VALUE_HI':.15,'BB_TAU_US':180000000},
 'value3':{'BB_MODE':2,'BB_VALUE_LO':.10,'BB_VALUE_HI':.20,'BB_TAU_US':300000000},
}
jobs=[]
for name,params in configs.items():
 cases=[('r1a',None,'a'),('ind6101','/tmp/push1m/AC/tapes/grid_impact_independent_s6101.csv','all')]
 if name=='off':cases=[('r1a',None,'a')]
 for tag,data,w in cases:
  jobs.append(dict(tag=name+'_'+tag,strategy=str(O/'bb01.py'),params=params,window=w,data=data,record=False))
(O/'jobs_screen.json').write_text(json.dumps(jobs,indent=2))
