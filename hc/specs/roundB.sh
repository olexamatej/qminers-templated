#!/bin/sh
# Round B on base ctfv_jump_rider_t1000 (Dominik's decision 07:45 UTC). R4 + R3, measured against B_off.
cd /tmp/qminers-clean-round4
P=/home/dev/projects/personal/qminers-templated/.venv/bin/python
$P hc/hc.py run B_off B_vtc20 B_fk03 B_both --tape r4 &
$P hc/hc.py run B_off B_vtc20 B_fk03 B_both --tape r3 &
wait
$P hc/hc.py measure B_off --tape r4 --ref ctfv_jump_rider_t1000
$P hc/hc.py measure B_vtc20 B_fk03 B_both --tape r4 --ref B_off
$P hc/hc.py measure B_vtc20 B_fk03 B_both --tape r3 --ref B_off
echo ROUNDB_DONE
