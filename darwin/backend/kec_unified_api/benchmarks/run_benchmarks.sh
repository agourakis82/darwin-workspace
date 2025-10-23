#!/bin/bash
#
# DARWIN RAG Benchmark Suite Runner
#
# Runs multiple benchmark configurations and compares results.
# Usage: ./benchmarks/run_benchmarks.sh

set -e

echo "╔═══════════════════════════════════════════════════════════════════════════╗"
echo "║                                                                           ║"
echo "║  🚀 DARWIN RAG BENCHMARK SUITE 🚀                                        ║"
echo "║                                                                           ║"
echo "╚═══════════════════════════════════════════════════════════════════════════╝"
echo ""

# Create results directory
mkdir -p benchmarks/results

# Configuration: baseline (no reranker, no vLLM, no semantic cache)
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📊 Running BASELINE benchmark (no upgrades)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
python benchmarks/benchmark_rag.py \
    --config baseline \
    --output benchmarks/results/baseline.json

# Configuration: with reranker
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📊 Running RERANKER benchmark (BGE Reranker v2)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
python benchmarks/benchmark_rag.py \
    --config reranker \
    --output benchmarks/results/reranker.json

# Configuration: all upgrades (reranker + vLLM + caches)
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📊 Running FULL STACK benchmark (all upgrades)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
python benchmarks/benchmark_rag.py \
    --config full_stack \
    --output benchmarks/results/full_stack.json

# Compare results
echo ""
echo "╔═══════════════════════════════════════════════════════════════════════════╗"
echo "║  📊 COMPARING RESULTS 📊                                                 ║"
echo "╚═══════════════════════════════════════════════════════════════════════════╝"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🔍 Baseline vs Reranker"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
python benchmarks/compare_benchmarks.py \
    benchmarks/results/baseline.json \
    benchmarks/results/reranker.json

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🔍 Baseline vs Full Stack"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
python benchmarks/compare_benchmarks.py \
    benchmarks/results/baseline.json \
    benchmarks/results/full_stack.json

echo ""
echo "╔═══════════════════════════════════════════════════════════════════════════╗"
echo "║                                                                           ║"
echo "║  ✅ BENCHMARK SUITE COMPLETE! ✅                                         ║"
echo "║                                                                           ║"
echo "║  Results saved to:                                                       ║"
echo "║    • benchmarks/results/baseline.json                                    ║"
echo "║    • benchmarks/results/reranker.json                                    ║"
echo "║    • benchmarks/results/full_stack.json                                  ║"
echo "║                                                                           ║"
echo "╚═══════════════════════════════════════════════════════════════════════════╝"



