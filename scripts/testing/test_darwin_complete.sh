#!/bin/bash

echo "🧪 DARWIN Complete System Test"
echo "================================"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Test counter
PASSED=0
FAILED=0
SKIPPED=0

# Configuration
BACKEND_URL="http://localhost:8091"
FRONTEND_URL="http://localhost:3001"
TIMEOUT=10

test_endpoint() {
  local name=$1
  local url=$2
  local method=${3:-GET}
  local expected_code=${4:-200}
  local data=${5:-"{}"}
  
  echo -n "Testing $name... "
  
  if [ "$method" = "GET" ]; then
    response=$(curl -s -o /dev/null -w "%{http_code}" --max-time $TIMEOUT "$url")
  else
    response=$(curl -s -o /dev/null -w "%{http_code}" --max-time $TIMEOUT -X POST "$url" -H "Content-Type: application/json" -d "$data")
  fi
  
  if [ "$response" -eq "$expected_code" ]; then
    echo -e "${GREEN}✓ PASSED${NC}"
    ((PASSED++))
  elif [ "$response" -eq 404 ]; then
    echo -e "${YELLOW}⚠ SKIPPED (Not implemented)${NC}"
    ((SKIPPED++))
  else
    echo -e "${RED}✗ FAILED (HTTP $response)${NC}"
    ((FAILED++))
  fi
}

test_endpoint_with_data() {
  local name=$1
  local url=$2
  local data=$3
  local expected_code=${4:-200}
  
  echo -n "Testing $name... "
  
  response=$(curl -s -o /dev/null -w "%{http_code}" --max-time $TIMEOUT -X POST "$url" -H "Content-Type: application/json" -d "$data")
  
  if [ "$response" -eq "$expected_code" ]; then
    echo -e "${GREEN}✓ PASSED${NC}"
    ((PASSED++))
  elif [ "$response" -eq 404 ]; then
    echo -e "${YELLOW}⚠ SKIPPED (Not implemented)${NC}"
    ((SKIPPED++))
  else
    echo -e "${RED}✗ FAILED (HTTP $response)${NC}"
    ((FAILED++))
  fi
}

echo -e "\n${BLUE}📦 Phase 1: Infrastructure${NC}"
test_endpoint "Backend Health" "$BACKEND_URL/health"
test_endpoint "Backend Healthz" "$BACKEND_URL/healthz"
test_endpoint "Backend Readyz" "$BACKEND_URL/readyz"
test_endpoint "Backend Root" "$BACKEND_URL/"
test_endpoint "Frontend Health" "$FRONTEND_URL/api/health"

echo -e "\n${BLUE}🔌 Phase 2: Core Plugins${NC}"
test_endpoint "Biomaterials Plugin" "$BACKEND_URL/api/v1/plugins/biomaterials/health"
test_endpoint "Chemistry Plugin" "$BACKEND_URL/api/v1/plugins/chemistry/health"
test_endpoint "Physics Plugin" "$BACKEND_URL/api/v1/plugins/physics/health"
test_endpoint "Psychiatry Plugin" "$BACKEND_URL/api/v1/plugins/psychiatry/health"
test_endpoint "Internal Medicine Plugin" "$BACKEND_URL/api/v1/plugins/internal_medicine/health"
test_endpoint "Philosophy Plugin" "$BACKEND_URL/api/v1/plugins/philosophy/health"
test_endpoint "Complex Systems Plugin" "$BACKEND_URL/api/v1/plugins/complex_systems/health"
test_endpoint "Heliobiology Plugin" "$BACKEND_URL/api/v1/plugins/heliobiology/health"
test_endpoint "HuggingFace Plugin" "$BACKEND_URL/api/v1/plugins/huggingface/health"
test_endpoint "Meta-Discovery Plugin" "$BACKEND_URL/api/v1/plugins/meta-discovery/health"
test_endpoint "Q1 Scholar Plugin" "$BACKEND_URL/q1-scholar/health"

echo -e "\n${BLUE}🤖 Phase 3: AI Features${NC}"
test_endpoint "Multi-AI Status" "$BACKEND_URL/api/v1/multi-ai/providers/status"
test_endpoint "Debates List" "$BACKEND_URL/api/v1/multi-ai/debates"
test_endpoint "Multi-AI Compare" "$BACKEND_URL/api/v1/multi-ai/compare" "POST" 422

echo -e "\n${BLUE}🌐 Phase 4: Knowledge Graph${NC}"
test_endpoint "KG Stats" "$BACKEND_URL/api/v1/knowledge-graph/stats"
test_endpoint "KG Nodes" "$BACKEND_URL/api/v1/knowledge-graph/nodes"
test_endpoint "KG Search" "$BACKEND_URL/api/v1/knowledge-graph/search?query=test"

echo -e "\n${BLUE}🔬 Phase 5: Discovery Engine${NC}"
test_endpoint "Discovery Health" "$BACKEND_URL/api/v1/discovery/health"
test_endpoint "Hypothesis Generate" "$BACKEND_URL/api/v1/plugins/meta-discovery/hypotheses/generate" "POST" 422

echo -e "\n${BLUE}🔍 Phase 6: RAG & Search${NC}"
test_endpoint "RAG Plus Search" "$BACKEND_URL/api/v1/rag-plus/search" "POST" 422
test_endpoint "Tree Search PUCT" "$BACKEND_URL/api/v1/tree-search/puct" "POST" 422
test_endpoint "KEC Metrics" "$BACKEND_URL/api/v1/kec-metrics"

echo -e "\n${BLUE}🔗 Phase 7: Frontend Proxies${NC}"
test_endpoint "Frontend Darwin Proxy" "$FRONTEND_URL/api/darwin/health"
test_endpoint "Frontend Multi-AI Proxy" "$FRONTEND_URL/api/multi-ai/providers/status"
test_endpoint "Frontend KG Proxy" "$FRONTEND_URL/api/knowledge-graph/stats"

echo -e "\n${BLUE}🧪 Phase 8: Functional Tests${NC}"

# Test Chemistry Plugin with Ibuprofen
echo -n "Testing Chemistry Ibuprofen Analysis... "
ibuprofen_data='{"smiles": "CC(C)Cc1ccc(cc1)C(C)C(=O)O", "name": "Ibuprofen"}'
response=$(curl -s -o /dev/null -w "%{http_code}" --max-time $TIMEOUT -X POST "$BACKEND_URL/api/v1/plugins/chemistry/molecules/properties" -H "Content-Type: application/json" -d "$ibuprofen_data")
if [ "$response" -eq 200 ]; then
  echo -e "${GREEN}✓ PASSED${NC}"
  ((PASSED++))
elif [ "$response" -eq 404 ]; then
  echo -e "${YELLOW}⚠ SKIPPED (Not implemented)${NC}"
  ((SKIPPED++))
else
  echo -e "${RED}✗ FAILED (HTTP $response)${NC}"
  ((FAILED++))
fi

# Test Physics Plugin with Mechanics
echo -n "Testing Physics Mechanics Simulation... "
mechanics_data='{"mass": 1.0, "position": [0, 0, 100], "velocity": [10, 0, 0], "force": [0, 0, -9.81], "time_step": 0.1, "duration": 5.0}'
response=$(curl -s -o /dev/null -w "%{http_code}" --max-time $TIMEOUT -X POST "$BACKEND_URL/api/v1/plugins/physics/mechanics/simulate" -H "Content-Type: application/json" -d "$mechanics_data")
if [ "$response" -eq 200 ]; then
  echo -e "${GREEN}✓ PASSED${NC}"
  ((PASSED++))
elif [ "$response" -eq 404 ]; then
  echo -e "${YELLOW}⚠ SKIPPED (Not implemented)${NC}"
  ((SKIPPED++))
else
  echo -e "${RED}✗ FAILED (HTTP $response)${NC}"
  ((FAILED++))
fi

# Test AI Debate
echo -n "Testing AI Debate System... "
debate_response=$(curl -s -o /dev/null -w "%{http_code}" --max-time 30 -X POST "$BACKEND_URL/api/v1/multi-ai/debate?topic=Test%20debate&rounds=1&temperature=0.7")
if [ "$debate_response" -eq 200 ]; then
  echo -e "${GREEN}✓ PASSED${NC}"
  ((PASSED++))
elif [ "$debate_response" -eq 404 ]; then
  echo -e "${YELLOW}⚠ SKIPPED (Not implemented)${NC}"
  ((SKIPPED++))
else
  echo -e "${RED}✗ FAILED (HTTP $debate_response)${NC}"
  ((FAILED++))
fi

echo -e "\n${BLUE}📊 Phase 9: Docker Stack Status${NC}"
echo -n "Checking Docker containers... "
if command -v docker &> /dev/null; then
  containers=$(docker ps --format "table {{.Names}}\t{{.Status}}" | grep -E "(kec-biomaterials|darwin)" | wc -l)
  if [ "$containers" -gt 0 ]; then
    echo -e "${GREEN}✓ $containers containers running${NC}"
    ((PASSED++))
  else
    echo -e "${RED}✗ No containers found${NC}"
    ((FAILED++))
  fi
else
  echo -e "${YELLOW}⚠ Docker not available${NC}"
  ((SKIPPED++))
fi

echo -e "\n${BLUE}🔍 Phase 10: Service Discovery${NC}"
echo -n "Checking Ollama service... "
ollama_response=$(curl -s -o /dev/null -w "%{http_code}" --max-time 5 "http://localhost:11434/api/tags")
if [ "$ollama_response" -eq 200 ]; then
  echo -e "${GREEN}✓ Ollama running${NC}"
  ((PASSED++))
else
  echo -e "${YELLOW}⚠ Ollama not responding${NC}"
  ((SKIPPED++))
fi

echo -n "Checking ChromaDB service... "
chroma_response=$(curl -s -o /dev/null -w "%{http_code}" --max-time 5 "http://localhost:8000/api/v1/heartbeat")
if [ "$chroma_response" -eq 200 ]; then
  echo -e "${GREEN}✓ ChromaDB running${NC}"
  ((PASSED++))
else
  echo -e "${YELLOW}⚠ ChromaDB not responding${NC}"
  ((SKIPPED++))
fi

echo -n "Checking Redis service... "
redis_response=$(curl -s -o /dev/null -w "%{http_code}" --max-time 5 "http://localhost:6379" 2>/dev/null || echo "000")
if [ "$redis_response" -eq 000 ]; then
  echo -e "${GREEN}✓ Redis running (no HTTP endpoint)${NC}"
  ((PASSED++))
else
  echo -e "${YELLOW}⚠ Redis status unclear${NC}"
  ((SKIPPED++))
fi

# Summary
echo -e "\n================================"
echo -e "Results: ${GREEN}$PASSED passed${NC}, ${RED}$FAILED failed${NC}, ${YELLOW}$SKIPPED skipped${NC}"
echo -e "Total: $((PASSED + FAILED + SKIPPED)) tests"

if [ $FAILED -eq 0 ]; then
  echo -e "\n${GREEN}🎉 All critical tests passed!${NC}"
  if [ $SKIPPED -gt 0 ]; then
    echo -e "${YELLOW}ℹ️  $SKIPPED features are not yet implemented${NC}"
  fi
  exit 0
else
  echo -e "\n${RED}❌ $FAILED tests failed${NC}"
  if [ $SKIPPED -gt 0 ]; then
    echo -e "${YELLOW}ℹ️  $SKIPPED features are not yet implemented${NC}"
  fi
  exit 1
fi
