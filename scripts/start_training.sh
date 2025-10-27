#!/bin/bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds
python scripts/diagnose_fu_variance.py > results/fu_variance.log 2>&1 &
echo $! > /tmp/fu_variance_pid.txt
python scripts/train_cl_robust.py > results/cl_robust_training.log 2>&1 &
echo $! > /tmp/cl_robust_pid.txt
echo "Processos iniciados"
cat /tmp/fu_variance_pid.txt /tmp/cl_robust_pid.txt


