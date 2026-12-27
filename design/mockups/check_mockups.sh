#!/bin/bash
# All checks of the four mock-up styles: fit, slide, hooks, strength, and the real cable check. Two styles at a time. Results: /tmp/lk
cd "$(dirname "$0")/../.."; mkdir -p /tmp/lk; P=.venv/bin/python
for pair in "soft aqueduct" "bridge brutalist"; do
 for s in $pair; do
  (STYLE=$s $P design/mockups/corner_lock.py > /tmp/lk/r_$s.txt 2>&1; echo "$s model exit $?") &
  for g in all server; do (STYLE=$s $P design/mockups/cables_mockup.py $g > /tmp/lk/k_$s$g.txt 2>&1; echo "$s cables $g exit $?"; grep 'FAIL\|Error' /tmp/lk/k_$s$g.txt | sort -u | head -4) & done
 done; wait
done
for s in soft aqueduct bridge brutalist; do echo "=== $s"; grep 'FAIL\|Error\|problems\|^lift\|hole\|missing\|ties:\|solid edge\|MPa' /tmp/lk/r_$s.txt; done
