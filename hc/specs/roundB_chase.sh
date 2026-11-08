#!/bin/sh
# Round B addendum (manager 07:40 UTC): CHASE ported onto base B as a flag; parity + CHASE + all-in. R4 + R3 vs B_off.
cd /tmp/qminers-clean-round4
P=/home/dev/projects/personal/qminers-templated/.venv/bin/python
$P hc/hc.py run B_chase_off B_chase B_all --tape r4 &
$P hc/hc.py run B_chase B_all --tape r3 &
wait
while ! grep -q ROUNDB_DONE hc/logs/roundB.log; do sleep 10; done
$P hc/hc.py measure B_chase_off B_chase B_all --tape r4 --ref B_off
$P hc/hc.py measure B_chase B_all --tape r3 --ref B_off
echo CHASE_DONE
