#!/bin/bash
# Monitor both fu variance test and CL robust training

echo "================================================="
echo "🔍 MONITORING WEEK 3 DIAGNOSTIC PHASE"
echo "================================================="
echo ""

# Check if processes are running
echo "📊 Process Status:"
FU_PROC=$(pgrep -f "diagnose_fu_variance.py" | wc -l)
CL_PROC=$(pgrep -f "train_cl_robust.py" | wc -l)

if [ $FU_PROC -gt 0 ]; then
    echo "  ✅ fu variance test: RUNNING"
else
    echo "  ⏹️  fu variance test: STOPPED"
fi

if [ $CL_PROC -gt 0 ]; then
    echo "  ✅ CL robust training: RUNNING"
else
    echo "  ⏹️  CL robust training: STOPPED"
fi

echo ""
echo "================================================="
echo "📈 fu Variance Test Progress"
echo "================================================="

if [ -f "results/fu_variance.log" ]; then
    echo "Last 15 lines:"
    echo ""
    tail -n 15 results/fu_variance.log
else
    echo "⚠️  Log file not found yet"
fi

echo ""
echo "================================================="
echo "📈 CL Robust Training Progress"
echo "================================================="

if [ -f "results/cl_robust_training.log" ]; then
    echo "Last 15 lines:"
    echo ""
    tail -n 15 results/cl_robust_training.log
else
    echo "⚠️  Log file not found yet"
fi

echo ""
echo "================================================="
echo "📊 Diagnostic Results Available"
echo "================================================="

if [ -f "results/cl_diagnostic_report.json" ]; then
    echo "  ✅ CL diagnostic report"
fi

if [ -f "results/cl_distribution_diagnosis.png" ]; then
    echo "  ✅ CL distribution visualization"
fi

if [ -f "results/fu_variance_report.json" ]; then
    echo "  ✅ fu variance report"
fi

if [ -f "results/fu_variance_analysis.png" ]; then
    echo "  ✅ fu variance visualization"
fi

echo ""
echo "================================================="
echo "⏱️  Run 'watch -n 10 ./scripts/monitor_diagnostics.sh' for live updates"
echo "================================================="


