#!/bin/bash
##############################################################################
# Week 3 - Complete Training Pipeline
##############################################################################
#
# Runs the complete Week 3 PINN training pipeline:
# 1. Data preparation (if needed)
# 2. Molecular encoding (3K+ molecules)
# 3. PINN training (fu, Vd, CL)
# 4. Baseline comparison
# 5. Decision Gate 1
#
# Estimated time: 4-8 hours (mostly GPU training)
#
##############################################################################

set -e  # Exit on error

echo "╔══════════════════════════════════════════════════════════════════════════════╗"
echo "║                    🚀 WEEK 3 - FULL TRAINING PIPELINE                        ║"
echo "╚══════════════════════════════════════════════════════════════════════════════╝"
echo ""

# Configuration
EPOCHS=${1:-100}
BATCH_SIZE=${2:-32}

echo "Configuration:"
echo "  Epochs: $EPOCHS"
echo "  Batch size: $BATCH_SIZE"
echo ""

# Step 1: Data Preparation (if not already done)
if [ ! -f "data/processed/pk_train.csv" ]; then
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "Step 1: Data Preparation"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    python scripts/prepare_pk_training_data.py
    echo "✅ Data preparation complete"
    echo ""
else
    echo "✅ Data already prepared (skipping Step 1)"
    echo ""
fi

# Step 2: Molecular Encoding
if [ ! -f "data/encoded/pk_train_embeddings.npy" ]; then
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "Step 2: Molecular Encoding (this may take 1-2 hours)"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    python scripts/encode_pk_molecules.py --batch-size $BATCH_SIZE
    echo "✅ Molecular encoding complete"
    echo ""
else
    echo "✅ Molecules already encoded (skipping Step 2)"
    echo ""
fi

# Step 3: PINN Training
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Step 3: PINN Training (this may take 3-6 hours on GPU)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
python scripts/train_pinn_week3.py \
    --epochs $EPOCHS \
    --batch-size $BATCH_SIZE \
    --data-dir data/encoded \
    --output-dir results/week3

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ WEEK 3 COMPLETE!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Results saved to: results/week3/"
echo ""
echo "Next steps:"
echo "  • Review training report: results/week3/week3_training_report.json"
echo "  • Check Decision Gate 1 results"
echo "  • Proceed to Week 4 if gate passed"
echo ""

