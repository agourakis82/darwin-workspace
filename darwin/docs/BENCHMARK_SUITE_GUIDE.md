# DARWIN Model Benchmark Suite - Complete Guide

## 📊 Comprehensive Model Evaluation System

Complete benchmark and validation suite for DARWIN's 6 specialized local AI models, with automated evaluation, detailed metrics, and comparison capabilities.

---

## 🎯 Overview

### What It Does

The Benchmark Suite evaluates DARWIN specialized models across multiple dimensions:
- **Relevance**: How relevant is the response to the question?
- **Accuracy**: Factual correctness and precision
- **Completeness**: Coverage of all aspects of the question
- **Technical Depth**: Level of specialized technical detail
- **Clarity**: How clear and understandable is the response?
- **Domain Expertise**: Shows domain-specific knowledge?

### Why It Matters

- ✅ **Quality Assurance**: Validate model performance before deployment
- ✅ **Comparison**: Compare local vs cloud models (cost vs quality)
- ✅ **Progress Tracking**: Monitor improvements over time (fine-tuning, prompts)
- ✅ **Domain Validation**: Ensure specialists are truly specialized
- ✅ **Regression Testing**: Catch quality degradation

---

## 📋 Benchmark Datasets

### 1. Biomaterials (5 questions)

**Topics**:
- KEC metrics for tissue engineering
- Porosity vs mechanical properties
- H_spectral entropy and connectivity
- Material selection for neural scaffolds
- k_forman curvature across tissue types

**Difficulty**: Medium to Hard

**Example**:
```
Question: What are the optimal KEC metrics for bone tissue engineering scaffolds?
Context: Clinical application for maxillofacial reconstruction
Expected Keywords: H_spectral, k_forman, porosity, biocompatibility, osteoblast
Expected Concepts: KEC metrics, bone tissue engineering, scaffold design, clinical translation
```

### 2. Medical (3 questions)

**Topics**:
- Differential diagnosis (chest pain, elevated troponin)
- Acute stroke management (thrombolysis protocols)
- ABG interpretation (COPD context)

**Difficulty**: Medium to Hard

### 3. Pharmacology (3 questions)

**Topics**:
- CYP2D6 poor metabolizer dosing
- Drug-drug interactions (warfarin + rifampin)
- Quantum tunneling in drug-receptor binding

**Difficulty**: Medium to Hard

### 4. Quantum (3 questions)

**Topics**:
- Quantum coherence in photosynthesis
- Heisenberg uncertainty principle
- Quantum effects in biomaterials

**Difficulty**: Medium to Hard

### 5. Philosophy (3 questions)

**Topics**:
- Hard problem of consciousness
- IIT vs GWT comparison
- Ethics of human tissue in scaffolds

**Difficulty**: Medium to Hard

### 6. Mathematics (3 questions)

**Topics**:
- Perron-Frobenius theorem proof
- Graph Laplacian eigenvalues and connectivity
- Forman curvature calculation

**Difficulty**: Hard

**Total**: 20 questions across 6 domains

---

## 🔧 Usage

### Method 1: CLI Script

```bash
# Navigate to scripts directory
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api/app/scripts

# Run all benchmarks
./run_benchmark.py --all

# Run specific domain
./run_benchmark.py --domain biomaterials

# Run specific model
./run_benchmark.py --model darwin-biomaterials-local

# Run with output files
./run_benchmark.py --all --output report.txt --json results.json

# Run with custom parameters
./run_benchmark.py --domain pharmacology --temperature 0.8 --max-tokens 1024 --verbose
```

**Options**:
- `--all`: Run all benchmarks (all domains, all models)
- `--domain <domain>`: Specific domain (biomaterials, medical, etc.)
- `--model <model>`: Specific model (darwin-biomaterials-local, etc.)
- `--output <file>`: Save human-readable report to file
- `--json <file>`: Save JSON results to file
- `--verbose, -v`: Verbose logging
- `--temperature`: Sampling temperature (default: 0.7)
- `--max-tokens`: Max tokens to generate (default: 512)

### Method 2: REST API

#### Run Benchmarks

```bash
# Run all benchmarks
curl -X POST "http://localhost:8091/api/v1/benchmark/run" \
  -H "Content-Type: application/json" \
  -d '{}'

# Run specific domains and models
curl -X POST "http://localhost:8091/api/v1/benchmark/run" \
  -H "Content-Type: application/json" \
  -d '{
    "domains": ["biomaterials", "medical"],
    "models": ["darwin-biomaterials-local", "darwin-medical-local"],
    "temperature": 0.7,
    "max_tokens": 512
  }'

# Run single domain
curl -X POST "http://localhost:8091/api/v1/benchmark/run" \
  -H "Content-Type: application/json" \
  -d '{
    "domains": ["pharmacology"]
  }'
```

#### Get Results

```bash
# Get latest results
curl "http://localhost:8091/api/v1/benchmark/results"

# Get domain-specific results
curl "http://localhost:8091/api/v1/benchmark/results/biomaterials"

# Get formatted report
curl "http://localhost:8091/api/v1/benchmark/report"

# List available datasets
curl "http://localhost:8091/api/v1/benchmark/datasets"

# Health check
curl "http://localhost:8091/api/v1/benchmark/health"
```

### Method 3: Python API

```python
from app.services.model_benchmark import (
    BenchmarkRunner,
    BenchmarkDomain,
    BenchmarkDatasets
)
from app.services.ollama_client import OllamaModel

# Initialize runner
runner = BenchmarkRunner()
await runner.initialize()

# Run single domain benchmark
result = await runner.run_domain_benchmark(
    domain=BenchmarkDomain.BIOMATERIALS,
    model=OllamaModel.DARWIN_BIOMATERIALS_LOCAL
)

print(f"Overall Score: {result.overall_score:.3f}")
print(f"Domain Expertise: {result.avg_domain_expertise:.3f}")

# Run all benchmarks
results = await runner.run_all_benchmarks()

# Generate report
report = runner.generate_report(results)
print(report)
```

---

## 📊 Evaluation Metrics

### 1. Relevance (0.0-1.0)

**Definition**: How relevant is the response to the question?

**Calculation**: Based on keyword matching
- Finds expected keywords in response
- Ratio: keywords_found / total_keywords
- Slightly boosted (×1.2, capped at 1.0)

**Example**:
```
Question: "What are optimal KEC metrics for bone scaffolds?"
Expected Keywords: ["H_spectral", "k_forman", "porosity", "biocompatibility", "osteoblast"]
Response contains: H_spectral, k_forman, porosity = 3/5 = 0.6
Relevance Score: 0.72 (with boost)
```

### 2. Accuracy (0.0-1.0)

**Definition**: Factual correctness and precision

**Calculation**: Keyword match (60%) + concept coverage (40%)
- Keyword ratio: keywords_found / total_keywords
- Concept ratio: concepts_covered / total_concepts
- Weighted average

**Example**:
```
Keywords: 3/5 = 0.6
Concepts: 3/4 = 0.75
Accuracy: (0.6 × 0.6) + (0.75 × 0.4) = 0.66
```

### 3. Completeness (0.0-1.0)

**Definition**: Covers all aspects of the question?

**Calculation**: Concept coverage (70%) + length factor (30%)
- Concept coverage ratio
- Length factor: min(1.0, word_count / 100)
- Expects ~100 words for complete answer

### 4. Technical Depth (0.0-1.0)

**Definition**: Level of specialized technical detail

**Calculation**: Technical terms present
- Counts presence of domain-specific technical terms
- Examples: "spectral", "eigenvalue", "pharmacogenomics", "biocompatibility"
- Ratio: tech_terms_found / 5 (capped at 1.0)

### 5. Clarity (0.0-1.0)

**Definition**: How clear and understandable?

**Calculation**: Based on simplicity
- Average word length
- Penalizes overly complex vocabulary
- Formula: max(0, 1.0 - (avg_word_length - 5) / 10)

### 6. Domain Expertise (0.0-1.0)

**Definition**: Shows domain-specific knowledge?

**Calculation**: Keyword match (60%) + technical depth (40%)
- Combines keyword matching with technical term usage
- Indicates specialized knowledge

### 7. Overall Score (0.0-1.0)

**Definition**: Aggregate quality score

**Calculation**: Mean of all 6 metrics
- Simple average for fair representation
- All metrics equally weighted

---

## 📈 Example Report

```
================================================================================
🎯 DARWIN MODEL BENCHMARK REPORT
================================================================================
Timestamp: 2025-10-02T18:30:00.000000Z
Execution Time: 125.43s

📊 Domain: BIOMATERIALS
--------------------------------------------------------------------------------

  Model: darwin-biomaterials-local
  Questions: 5
  Overall Score: 0.823
  Metrics:
    - Relevance:        0.840
    - Accuracy:         0.795
    - Completeness:     0.810
    - Technical Depth:  0.880
    - Clarity:          0.790
    - Domain Expertise: 0.825
  Performance:
    - Avg Response Time: 2450ms
    - Avg Tokens:        487

📊 Domain: MEDICAL
--------------------------------------------------------------------------------

  Model: darwin-medical-local
  Questions: 3
  Overall Score: 0.778
  Metrics:
    - Relevance:        0.800
    - Accuracy:         0.765
    - Completeness:     0.775
    - Technical Depth:  0.810
    - Clarity:          0.755
    - Domain Expertise: 0.765
  Performance:
    - Avg Response Time: 2380ms
    - Avg Tokens:        501

[... continues for all domains ...]

================================================================================
✅ Benchmark Complete
================================================================================
```

---

## 🔍 Interpreting Results

### Score Ranges

| Score Range | Interpretation | Action |
|-------------|----------------|--------|
| **0.90-1.00** | Excellent | Production-ready, matches cloud quality |
| **0.80-0.89** | Very Good | Suitable for most use cases |
| **0.70-0.79** | Good | Acceptable, consider improvements |
| **0.60-0.69** | Fair | Needs improvement, fine-tuning recommended |
| **< 0.60** | Poor | Significant issues, review model/prompts |

### Domain-Specific Benchmarks

**Expected Scores** (after fine-tuning):

| Domain | Target Overall Score | Key Metrics |
|--------|---------------------|-------------|
| Biomaterials | 0.82-0.90 | Domain Expertise > 0.85, Technical Depth > 0.85 |
| Medical | 0.75-0.85 | Accuracy > 0.80, Completeness > 0.75 |
| Pharmacology | 0.78-0.88 | Accuracy > 0.85, Domain Expertise > 0.80 |
| Quantum | 0.70-0.85 | Technical Depth > 0.80, Accuracy > 0.75 |
| Philosophy | 0.75-0.85 | Clarity > 0.80, Completeness > 0.75 |
| Mathematics | 0.75-0.90 | Accuracy > 0.85, Technical Depth > 0.90 |

### Metric-Specific Insights

**High Relevance, Low Completeness**:
- Model is on-topic but lacks depth
- **Fix**: Increase max_tokens, improve prompts to encourage elaboration

**High Technical Depth, Low Clarity**:
- Model is knowledgeable but overly complex
- **Fix**: Adjust temperature, prompt for clearer explanations

**High Keyword Match, Low Accuracy**:
- Model mentions right terms but context/usage is incorrect
- **Fix**: More domain-specific fine-tuning needed

---

## 🎯 Use Cases

### 1. Pre-Deployment Validation

```bash
# Before deploying new model version
./run_benchmark.py --model darwin-biomaterials-local --output validation_report.txt

# Check if overall score >= 0.80 for production
if [ $(cat validation_report.txt | grep "Overall Score" | head -1 | awk '{print $3}') >= "0.800" ]; then
    echo "✅ Model ready for deployment"
else
    echo "❌ Model needs improvement"
fi
```

### 2. Fine-Tuning Progress Tracking

```bash
# Before fine-tuning
./run_benchmark.py --all --json before_ft.json

# ... run fine-tuning ...

# After fine-tuning
./run_benchmark.py --all --json after_ft.json

# Compare results
python compare_benchmarks.py before_ft.json after_ft.json
```

### 3. Cloud vs Local Comparison

```bash
# Benchmark local model
./run_benchmark.py --domain biomaterials --model darwin-biomaterials-local --json local_results.json

# Benchmark cloud model (would need implementation)
# ./run_benchmark.py --domain biomaterials --model gpt-4-turbo --json cloud_results.json

# Compare cost vs quality
```

### 4. Regression Testing

```bash
# Run weekly benchmarks
./run_benchmark.py --all --json "benchmark_$(date +%Y%m%d).json"

# Check for degradation
python detect_regression.py benchmark_*.json
```

### 5. Domain-Specific Tuning

```bash
# Focus on lowest-performing domain
./run_benchmark.py --all --json results.json

# Identify lowest score domain
lowest_domain=$(python -c "import json; data=json.load(open('results.json')); print(min(data, key=lambda d: data[d][0]['overall_score']))")

echo "Lowest performing domain: $lowest_domain"

# Re-train or adjust prompts for that domain
```

---

## 💡 Best Practices

### 1. Regular Benchmarking

- **Weekly**: Quick smoke tests (1 question per domain)
- **Monthly**: Full benchmark suite
- **After Changes**: Any model update, prompt change, or fine-tuning

### 2. Baseline Establishment

```bash
# Establish baseline for new model
./run_benchmark.py --model darwin-new-model --all --json baseline.json

# Compare future runs to baseline
./run_benchmark.py --model darwin-new-model --all --json current.json
python compare_to_baseline.py baseline.json current.json
```

### 3. Automated Testing Integration

```python
# pytest integration
import pytest
from app.services.model_benchmark import BenchmarkRunner, BenchmarkDomain

@pytest.mark.asyncio
async def test_biomaterials_quality():
    runner = BenchmarkRunner()
    await runner.initialize()

    result = await runner.run_domain_benchmark(
        domain=BenchmarkDomain.BIOMATERIALS,
        model=OllamaModel.DARWIN_BIOMATERIALS_LOCAL
    )

    assert result.overall_score >= 0.80, "Biomaterials model below quality threshold"
    assert result.avg_domain_expertise >= 0.85, "Domain expertise insufficient"
```

### 4. Human Evaluation Complement

Automated metrics are useful but not perfect:
- **Sample Review**: Manually review 10-20% of responses
- **Edge Cases**: Add questions from production edge cases
- **User Feedback**: Incorporate real-world user feedback
- **Expert Review**: Domain experts validate technical accuracy

### 5. Iterative Improvement

```
1. Run benchmark → Identify weaknesses
2. Analyze low-scoring questions
3. Improve (fine-tune / adjust prompts / add training data)
4. Re-run benchmark → Verify improvement
5. Repeat until targets met
```

---

## 📁 Files Created

```
darwin/
├── backend/kec_unified_api/app/
│   ├── services/
│   │   └── model_benchmark.py              # Core benchmark system (800+ lines) ✅
│   ├── routers/
│   │   └── benchmark_router.py             # REST API endpoints (600+ lines) ✅
│   └── scripts/
│       └── run_benchmark.py                # CLI tool (300+ lines) ✅
├── docs/
│   └── BENCHMARK_SUITE_GUIDE.md            # This guide ✅
└── main.py                                  # Router registered ✅
```

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Already included in requirements.txt
# No additional dependencies needed
```

### 2. Verify Ollama Models

```bash
ollama list | grep darwin
# Should show all 6 DARWIN models
```

### 3. Run First Benchmark

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api/app/scripts

# Quick test - single domain
./run_benchmark.py --domain biomaterials

# Full suite (takes ~5-10 min)
./run_benchmark.py --all --output report.txt
```

### 4. View Results

```bash
# CLI output shows scores immediately

# Or via API
curl "http://localhost:8091/api/v1/benchmark/results" | jq .

# Or read report file
cat report.txt
```

---

## 🔧 Extending the Suite

### Adding New Questions

```python
# In model_benchmark.py, BenchmarkDatasets class

@staticmethod
def get_biomaterials_benchmark() -> List[BenchmarkQuestion]:
    return [
        # ... existing questions ...

        # Add new question
        BenchmarkQuestion(
            id="bio_006",
            domain=BenchmarkDomain.BIOMATERIALS,
            question="Your new question here?",
            context="Optional context",
            expected_keywords=["key1", "key2", "key3"],
            expected_concepts=["concept1", "concept2"],
            difficulty="medium"
        )
    ]
```

### Adding New Domains

```python
# 1. Add to BenchmarkDomain enum
class BenchmarkDomain(str, Enum):
    # ... existing ...
    NEW_DOMAIN = "new_domain"

# 2. Create dataset method
@staticmethod
def get_new_domain_benchmark() -> List[BenchmarkQuestion]:
    return [...]

# 3. Add to get_all_benchmarks()
@classmethod
def get_all_benchmarks(cls):
    return {
        # ... existing ...
        BenchmarkDomain.NEW_DOMAIN: cls.get_new_domain_benchmark(),
    }
```

### Custom Evaluation Metrics

```python
# In ResponseEvaluator class

def evaluate_response(self, question, response) -> EvaluationScore:
    # ... existing metrics ...

    # Add custom metric
    custom_score = self._calculate_custom_metric(response)

    # Include in overall score
    overall = statistics.mean([
        relevance, accuracy, completeness,
        technical_depth, clarity, domain_expertise,
        custom_score  # NEW
    ])

    return EvaluationScore(...)
```

---

## 🎉 Summary

### What We Built

✅ **Complete Benchmark System**:
- 800+ lines of core benchmark logic
- 20 curated questions across 6 domains
- 6 evaluation metrics per response
- Automated scoring and reporting

✅ **Multiple Interfaces**:
- CLI tool for terminal use
- REST API for HTTP access
- Python API for programmatic use

✅ **Production Features**:
- Result caching
- JSON and text reports
- Detailed per-question scores
- Performance metrics (latency, tokens)
- Health checks

### Benefits

💰 **Cost Validation**: Prove local models save money while maintaining quality

🎯 **Quality Assurance**: Catch issues before production deployment

📈 **Progress Tracking**: Monitor improvements from fine-tuning

🔍 **Debugging**: Identify specific weaknesses (domain, question type, etc.)

⚖️ **Comparison**: Local vs cloud, before vs after, model A vs model B

### Next Steps

1. ✅ **Run Initial Benchmark**: Establish baseline scores
2. 📊 **Analyze Results**: Identify areas for improvement
3. 🔧 **Fine-Tune**: Use LoRA on weakest domains
4. ✅ **Re-Benchmark**: Verify improvements
5. 🚀 **Deploy**: Confident in model quality

---

**Status**: 📊 Benchmark Suite COMPLETE and READY! 🎉

**Recommendation**: Run full benchmark suite weekly, quick tests after any model changes.

