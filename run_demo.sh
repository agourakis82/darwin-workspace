#!/bin/bash
# DARWIN Production-Ready - Quick Demo Launcher

echo "🎉 DARWIN Production-Ready - Quick Demo"
echo "========================================"
echo ""

# Check Python
if ! command -v python &> /dev/null; then
    echo "❌ Python not found. Please install Python 3.8+"
    exit 1
fi

# Check dependencies
echo "📦 Checking dependencies..."
python -c "import scipy, statsmodels, pandas, numpy" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  Missing dependencies. Installing..."
    pip install scipy statsmodels pandas numpy
fi

echo "✅ Dependencies OK"
echo ""

# Menu
echo "Choose a demo:"
echo "1) Full demonstration (4 analyses)"
echo "2) Core validation tests"
echo "3) Quick example (t-test only)"
echo ""
read -p "Enter choice (1-3): " choice

case $choice in
    1)
        echo ""
        echo "🚀 Running full demonstration..."
        python demo_production_ready.py
        ;;
    2)
        echo ""
        echo "🧪 Running validation tests..."
        python test_core_stats.py
        ;;
    3)
        echo ""
        echo "⚡ Running quick example..."
        python -c "
import sys
sys.path.insert(0, 'darwin/backend/kec_unified_api')
from app.statistics import ComprehensiveStatistics
import numpy as np

print('📊 T-Test Example')
print('=================')

# Generate sample data
np.random.seed(42)
control = np.random.normal(10, 2, 50)
treatment = np.random.normal(12, 2, 50)

# Run t-test
stats = ComprehensiveStatistics()
result = stats.t_test(control, treatment)

print(f'\\nControl group: mean = {np.mean(control):.2f}, std = {np.std(control, ddof=1):.2f}')
print(f'Treatment group: mean = {np.mean(treatment):.2f}, std = {np.std(treatment, ddof=1):.2f}')
print(f'\\nResults:')
print(f'  P-value: {result[\"p_value\"]:.6f}')
print(f'  Cohen\\'s d: {result[\"cohens_d\"]:.4f}')
print(f'  Statistical power: {result[\"power\"]:.4f}')
print(f'  Mean difference: {result[\"mean_diff\"]:.2f}')
print(f'  95% CI: [{result[\"ci_95_lower\"]:.2f}, {result[\"ci_95_upper\"]:.2f}]')
print(f'  Significant: {'✅ YES' if result[\"significant\"] else '❌ NO'}')

print(f'\\n✅ Analysis complete!')
"
        ;;
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac

echo ""
echo "📚 For more information, see:"
echo "  - QUICK_START_GUIDE.md (usage guide)"
echo "  - PRODUCTION_READY_SUMMARY.md (technical details)"
echo "  - FINAL_REPORT.md (complete report)"
echo ""
echo "🎉 DARWIN is production-ready!"

