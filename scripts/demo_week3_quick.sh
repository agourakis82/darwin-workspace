#!/bin/bash
##############################################################################
# Week 3 - Quick Demo (100 molecules only)
##############################################################################
#
# Fast demo to validate the pipeline before full training
# Uses only 100 molecules for quick testing
#
# Estimated time: ~30 minutes
#
##############################################################################

set -e

echo "╔══════════════════════════════════════════════════════════════════════════════╗"
echo "║                    🧪 WEEK 3 - QUICK DEMO (100 molecules)                    ║"
echo "╚══════════════════════════════════════════════════════════════════════════════╝"
echo ""
echo "This is a quick demo to validate the pipeline."
echo "For full training, use: ./scripts/run_week3_full.sh"
echo ""

# Create demo subset
echo "Creating demo subset (100 molecules)..."
mkdir -p data/demo
head -101 data/processed/pk_train.csv > data/demo/pk_train.csv  # +1 for header
head -21 data/processed/pk_val.csv > data/demo/pk_val.csv
head -21 data/processed/pk_test.csv > data/demo/pk_test.csv

echo "✅ Demo data created"
echo ""

# Encode demo
echo "Encoding demo molecules..."
python scripts/encode_pk_molecules.py \
    --batch-size 16 \
    --data-dir data/demo \
    --output-dir data/demo_encoded

echo "✅ Demo encoding complete"
echo ""

# Train demo
echo "Training demo PINN (10 epochs)..."
python scripts/train_pinn_week3.py \
    --epochs 10 \
    --batch-size 16 \
    --data-dir data/demo_encoded \
    --output-dir results/week3_demo

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ DEMO COMPLETE!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Demo results: results/week3_demo/"
echo ""
echo "If demo looks good, run full training:"
echo "  ./scripts/run_week3_full.sh"
echo ""

