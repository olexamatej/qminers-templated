"""Create tiny public tapes and pre-run expectations; never reads round data."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent
CASES = {
 'latency': [(0,'Insert','ask','A',10,110,'G'),(.004999,'Cancel','x','', '', '', ''),(.005,'Cancel','x','','','',''),(.006,'Cancel','x','','','',''),(.010999,'Cancel','x','','','',''),(.011,'Insert','sell','A',1,99,'F')],
 'pending_cancel': [(0,'Insert','ask','A',10,110,'G'),(.005,'Cancel','x','','','',''),(.006,'Cancel','x','','','',''),(.008,'Insert','sell','A',2,100,'F'),(.011,'Cancel','x','','','','')],
 'fifo': [(0,'Insert','ahead','B',1,100,'G'),(.005,'Cancel','x','','','',''),(.006,'Insert','behind','B',5,100,'G'),(.007,'Cancel','x','','','',''),(.011999,'Cancel','x','','','',''),(.012,'Insert','sell','A',3,100,'F')],
 'ioc_take_first': [(0,'Insert','ask','A',10,102,'G'),(.005,'Cancel','x','','','',''),(.006,'Cancel','x','','','',''),(.010999,'Cancel','x','','','',''),(.011,'Cancel','x','','','','')],
 'ioc_cancel_first': [(0,'Insert','ask','A',10,102,'G'),(.005,'Cancel','x','','','',''),(.006,'Cancel','x','','','',''),(.010999,'Cancel','x','','','',''),(.011,'Cancel','x','','','','')],
 'callback_order': [(0,'Insert','bid','B',1,99,'G'),(.001,'Insert','ask','A',10,101,'G'),(.002,'Insert','backup','B',10,98,'G'),(.006,'Cancel','x','','','',''),(.008,'Insert','sell','A',2,99,'F')],
}
for name, rows in CASES.items():
 (ROOT/'fixtures'/f'{name}.csv').write_text('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'+'\n'.join(','.join(map(str,r)) for r in rows)+'\n')
expectations = {
 'latency': 'Send at 0 accepted at 5000, absent at 4999. At 6000 send cancel(u1), modify(u2,2); unchanged at 10999; canceled/modified at 11000 before market sell, which fills u2 once for 1.',
 'pending_cancel': 'Send buy2 at 0; cancel at 6000 due11000; market sell2 at8000 fills once before cancel; cancel rejected11000; inventory2 volume2.',
 'fifo': 'Market ahead1 at0, user4 sent0 due5000, market behind5 at6000. Modify user to2 sent7000 due12000; still4 at11999. Sell3 at12000 fills ahead1 then user2; behind5 untouched.',
 'ioc_take_first': 'Send own bid99/ask101 at0 due5000. At6000 IOC buy102 qty3 then cancel both quotes; due11000 IOC skips own ask and fills market ask102 exactly3; both quotes canceled; inventory3 volume3 no self-match.',
 'ioc_cancel_first': 'Same fixture, cancel both quotes then IOC in callback6000; same final inventory3 volume3 no self-match.',
 'callback_order': 'Send buy100 qty1 at1000 due6000. Sell2 at8000 fills user100 then market99. Private fill arrives before public8000; last public6000 mid100.5; first public8000 mid99.5. Fill callback retains mid_pre100.5.',
}
(ROOT/'expectations.json').write_text(json.dumps(expectations,indent=2)+'\n')
