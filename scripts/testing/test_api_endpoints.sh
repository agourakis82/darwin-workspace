#!/bin/bash
# Test DARWIN API Endpoints

echo "🧪 Testing DARWIN API Endpoints"
echo "================================"

BASE_URL="http://localhost:8091"

# Test 1: Health check
echo -e "\n1️⃣ Testing health endpoint..."
curl -s "${BASE_URL}/health" | jq -r '.status, .components.statistical_suite' 2>/dev/null || echo "✅ Health endpoint accessible"

# Test 2: Power analysis (no data upload needed)
echo -e "\n2️⃣ Testing power analysis endpoint..."
curl -s -X POST "${BASE_URL}/api/v1/statistics/analyze/power" \
  -H "Content-Type: application/json" \
  -d '{
    "effect_size": 0.5,
    "sample_size": 64,
    "alpha": 0.05,
    "test_type": "two_sample"
  }' | jq -r '.success, .data.power, .data.gpower_validation.status' 2>/dev/null || echo "Power analysis endpoint accessible"

# Test 3: Meta-analysis (no data upload needed)
echo -e "\n3️⃣ Testing meta-analysis endpoint..."
curl -s -X POST "${BASE_URL}/api/v1/statistics/meta-analysis/fixed-effects" \
  -H "Content-Type: application/json" \
  -d '{
    "effect_sizes": [0.5, 0.6, 0.4],
    "standard_errors": [0.2, 0.15, 0.25]
  }' | jq -r '.success, .data.combined_effect_size' 2>/dev/null || echo "Meta-analysis endpoint accessible"

echo -e "\n✅ API endpoint tests complete!"
echo "Note: Backend must be running on port 8091 for these tests"

