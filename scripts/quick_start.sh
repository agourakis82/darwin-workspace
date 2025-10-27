#!/bin/bash
# Darwin 2025 - Quick Start Script
# Executa demonstrações rápidas de cada módulo

set -e

echo "========================================================================"
echo "         DARWIN 2025 - QUICK START DEMONSTRATIONS"
echo "========================================================================"
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

cd /home/agourakis82/workspace/kec-biomaterials-scaffolds

# Function to run demo
run_demo() {
    local name=$1
    local description=$2
    local command=$3
    
    echo ""
    echo -e "${BLUE}========================================================================"
    echo -e "  DEMO: $name"
    echo -e "  $description"
    echo -e "========================================================================${NC}"
    echo ""
    
    read -p "Press ENTER to run (or Ctrl+C to skip)..."
    
    eval "$command"
    
    echo ""
    echo -e "${GREEN}✅ Demo complete!${NC}"
    echo ""
    read -p "Press ENTER to continue to next demo..."
}

echo -e "${YELLOW}This script will run demonstrations of each Darwin 2025 module.${NC}"
echo -e "${YELLOW}You can skip any demo by pressing Ctrl+C.${NC}"
echo ""
read -p "Press ENTER to start..."

# Demo 1: Semantic Cache
run_demo "Semantic Cache" \
         "Fast LLM response caching with vector similarity" \
         "python3 darwin-core/app/services/semantic_cache.py"

# Demo 2: Cost Tracker
run_demo "Cost Tracker" \
         "Track and optimize LLM API costs" \
         "python3 darwin-core/app/services/cost_tracker.py"

# Demo 3: EEG Processor
run_demo "EEG Processor" \
         "Real-time EEG signal processing with clinical biomarkers" \
         "python3 darwin-core/app/services/neuro/eeg_processor_real.py"

# Demo 4: GraphRAG
run_demo "GraphRAG with Hugging Face" \
         "Knowledge graph construction from documents (takes ~2 min)" \
         "timeout 180 python3 darwin-core/app/services/graphrag_hf.py"

# Demo 5: Self-RAG
run_demo "Self-RAG with Adaptive Retrieval" \
         "Intelligent retrieval with self-correction (takes ~3 min)" \
         "timeout 240 python3 darwin-core/app/services/selfrag_hf.py"

# Demo 6: vLLM Server
run_demo "vLLM Server - GPU Accelerated" \
         "High-performance LLM serving with PagedAttention (takes ~3 min)" \
         "timeout 300 python3 darwin-core/app/services/vllm_server_hf.py"

echo ""
echo "========================================================================"
echo -e "${GREEN}         ALL DEMOS COMPLETE!${NC}"
echo "========================================================================"
echo ""
echo "Want to see everything integrated?"
echo "Run: python3 examples/darwin_2025_full_pipeline.py"
echo ""

