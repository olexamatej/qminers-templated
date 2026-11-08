from pathlib import Path
import hashlib, json, ast
root=Path('sprint/laneE')
parent=Path('sprint/lane2/both-w0.5-f1.py').read_text()
(root/'parent.py').write_text(parent)
base=parent.replace('    FV_MODE = 3', '    HB_WALL = 0\n    HB_LADDER = False\n    HB_NOFLOW = False\n    HB_STATE = -1  # -1 all, 0 last regular, 1 last volatile\n    FV_MODE = 3',1)
base=base.replace('        self.fv_maxid = -1','        self.hb_maxid = -1\n        self.hb_b = self.hb_a = 0\n        self.hb_recent = {}\n        self.hb_pending = []\n        self.hb_ptr = 0\n        self.hb_blocked = set()\n        self.fv_maxid = -1',1)
helper='''    def _hb_book(self, snapshot, b1, a1):
        now = snapshot.timestamp_us
        if self.HB_LADDER:
            live = set()
            new = []
            mx = self.hb_maxid
            for sign, book in ((1, snapshot.bids), (-1, snapshot.asks)):
                for o in book:
                    if o.owner == 'market':
                        k = int(o.order_id)
                        live.add(k)
                        if k > mx:
                            new.append((k, sign, o.price))
            self.hb_blocked.intersection_update(live)
            new.sort()
            for k, sign, price in new:
                self.hb_maxid = k
                dist = (self.hb_b or b1) - price if sign > 0 else price - (self.hb_a or a1)
                if 2 <= dist <= 7:
                    prior = self.hb_recent.get((sign, now - 2000))
                    if prior is not None:
                        self.hb_blocked.add(prior)
                        self.hb_blocked.add(k)
                    self.hb_recent[(sign, now)] = k
                    self.hb_pending.append((sign, now))
            i = self.hb_ptr
            while i < len(self.hb_pending) and self.hb_pending[i][1] < now - 2000:
                self.hb_recent.pop(self.hb_pending[i], None)
                i += 1
            self.hb_ptr = i
            if i > 1000:
                del self.hb_pending[:i]
                self.hb_ptr = 0
            self.hb_b, self.hb_a = b1, a1
        if self.HB_STATE >= 0 and self.regime != self.HB_STATE:
            return None
        q = []
        counts = []
        for sign, touch, book in ((1, b1, snapshot.bids), (-1, a1, snapshot.asks)):
            q1 = q2 = n1 = 0
            for o in book:
                if o.owner != 'market':
                    continue
                dist = sign * (touch - o.price)
                if dist > 1:
                    break
                if self.HB_WALL and o.quantity >= self.HB_WALL:
                    continue
                if self.HB_LADDER and int(o.order_id) in self.hb_blocked:
                    continue
                if dist == 0:
                    q1 += o.quantity
                    n1 += 1
                elif dist == 1:
                    q2 += o.quantity
            q.extend((q1, q2))
            counts.append(n1)
        return q[0], q[2], q[1], q[3], counts[0], counts[1]

'''
base=base.replace('    # ----------------------------------------------------------------- features\n',helper+'    # ----------------------------------------------------------------- features\n',1)
base=base.replace('def _features(self, now, b1, a1, bq, aq, bq2, aq2, nb, na, trades):\n','def _features(self, now, b1, a1, bq, aq, bq2, aq2, nb, na, trades, clean=None):\n        raw_qi = (bq - aq) / (bq + aq)\n        if clean is not None:\n            bq, aq, bq2, aq2, nb, na = clean\n',1)
base=base.replace('        spread = a1 - b1\n        qi = (bq - aq) / (bq + aq)','        if self.HB_NOFLOW:\n            fsum = [0, 0, 0, 0, 0]\n        spread = a1 - b1\n        qi = (bq - aq) / max(1, bq + aq)',1)
base=base.replace('qid = (bq + bq2 - aq - aq2) / (bq + bq2 + aq + aq2)','qid = (bq + bq2 - aq - aq2) / max(1, bq + bq2 + aq + aq2)',1)
base=base.replace('ni = (nb - na) / (nb + na)','ni = (nb - na) / max(1, nb + na)',1)
base=base.replace('        return p, qi\n','        return p, raw_qi\n',1)
base=base.replace('        pred, qi = self._features(now, b1, a1, bq, aq, bq2, aq2, nb, na, trades)','        clean = self._hb_book(snapshot, b1, a1) if self.HB_WALL or self.HB_LADDER else None\n        pred, qi = self._features(now, b1, a1, bq, aq, bq2, aq2, nb, na, trades, clean)',1)
grid=[('off',0,False,False,-1),('w1000',1000,False,False,-1),('w500',500,False,False,-1),('wl1000',1000,True,False,-1),('wl500',500,True,False,-1),('wl1000-noflow',1000,True,True,-1),('wl1000-reg',1000,True,False,0),('wl1000-vol',1000,True,False,1)]
manifest=[]
for name,wall,ladder,noflow,state in grid:
    src=base.replace('    HB_WALL = 0',f'    HB_WALL = {wall}',1).replace('    HB_LADDER = False',f'    HB_LADDER = {ladder}',1).replace('    HB_NOFLOW = False',f'    HB_NOFLOW = {noflow}',1).replace('    HB_STATE = -1',f'    HB_STATE = {state}',1)
    ast.parse(src)
    path=root/f'{name}.py'
    path.write_text(src)
    manifest.append(dict(cfg=name,wall=wall,ladder=ladder,noflow=noflow,state=state,sha256=hashlib.sha256(src.encode()).hexdigest()))
(root/'manifest.json').write_text(json.dumps(dict(attribution='Dominik Huml · gpt-6.1-sol · high',parent_sha256=hashlib.sha256(parent.encode()).hexdigest(),variants=manifest),indent=2))
print('Generated', len(manifest),'frozen variants')
