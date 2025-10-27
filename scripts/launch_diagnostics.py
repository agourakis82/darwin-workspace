#!/usr/bin/env python3
"""
Launcher script to start both diagnostic processes
"""
import subprocess
import time
import os
import signal

# Kill old processes
print("🧹 Limpando processos antigos...")
try:
    subprocess.run(["pkill", "-f", "diagnose_fu_variance.py"], check=False)
    subprocess.run(["pkill", "-f", "train_cl_robust.py"], check=False)
    time.sleep(2)
    print("✅ Processos antigos limpos")
except Exception as e:
    print(f"⚠️  Erro ao limpar: {e}")

# Start fu variance test
print("\n🚀 Iniciando fu variance test...")
fu_log = open("results/fu_variance.log", "w")
fu_proc = subprocess.Popen(
    ["python", "scripts/diagnose_fu_variance.py"],
    stdout=fu_log,
    stderr=subprocess.STDOUT,
    cwd="/home/agourakis82/workspace/kec-biomaterials-scaffolds"
)
print(f"   PID: {fu_proc.pid}")

# Start CL robust training
print("\n🚀 Iniciando CL robust training...")
cl_log = open("results/cl_robust_training.log", "w")
cl_proc = subprocess.Popen(
    ["python", "scripts/train_cl_robust.py"],
    stdout=cl_log,
    stderr=subprocess.STDOUT,
    cwd="/home/agourakis82/workspace/kec-biomaterials-scaffolds"
)
print(f"   PID: {cl_proc.pid}")

print("\n✅ Ambos os processos iniciados!")
print("\nMonitorar com:")
print("  tail -f results/fu_variance.log")
print("  tail -f results/cl_robust_training.log")
print(f"\nPIDs: fu={fu_proc.pid}, cl={cl_proc.pid}")


