#!/bin/bash
# Darwin 2025 - Automated Test Suite
# Tests all implemented modules

set -e  # Exit on error

echo "========================================================================"
echo "         DARWIN 2025 - AUTOMATED TEST SUITE"
echo "========================================================================"
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test counter
TESTS_PASSED=0
TESTS_FAILED=0

# Function to run test
run_test() {
    local name=$1
    local command=$2
    local timeout_sec=${3:-60}
    
    echo -e "${YELLOW}Testing: $name${NC}"
    
    if timeout $timeout_sec bash -c "$command" > /dev/null 2>&1; then
        echo -e "${GREEN}✅ PASS${NC}: $name"
        ((TESTS_PASSED++))
        return 0
    else
        echo -e "${RED}❌ FAIL${NC}: $name"
        ((TESTS_FAILED++))
        return 1
    fi
}

cd /home/agourakis82/workspace/kec-biomaterials-scaffolds

echo "1. Testing GraphRAG with Hugging Face..."
run_test "GraphRAG" "python3 darwin-core/app/services/graphrag_hf.py" 180

echo ""
echo "2. Testing Self-RAG..."
run_test "Self-RAG" "python3 darwin-core/app/services/selfrag_hf.py" 240

echo ""
echo "3. Testing vLLM Server..."
run_test "vLLM Server" "python3 darwin-core/app/services/vllm_server_hf.py" 300

echo ""
echo "4. Testing Semantic Cache..."
run_test "Semantic Cache" "python3 darwin-core/app/services/semantic_cache.py" 60

echo ""
echo "5. Testing EEG Processor..."
run_test "EEG Processor" "python3 darwin-core/app/services/neuro/eeg_processor_real.py" 60

echo ""
echo "6. Testing Model Router..."
run_test "Model Router" "python3 darwin-core/app/services/model_router.py" 60 || true  # Allow failure

echo ""
echo "7. Testing Cost Tracker..."
run_test "Cost Tracker" "python3 darwin-core/app/services/cost_tracker.py" 30

echo ""
echo "========================================================================"
echo "         TEST RESULTS"
echo "========================================================================"
echo -e "${GREEN}Passed: $TESTS_PASSED${NC}"
echo -e "${RED}Failed: $TESTS_FAILED${NC}"
echo "Total: $((TESTS_PASSED + TESTS_FAILED))"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}🎉 ALL TESTS PASSED!${NC}"
    exit 0
else
    echo -e "${RED}⚠️  Some tests failed${NC}"
    exit 1
fi

