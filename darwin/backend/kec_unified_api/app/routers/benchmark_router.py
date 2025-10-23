"""Benchmark Router - REST API for Model Benchmarking

📊 BENCHMARK REST API
FastAPI endpoints for running and viewing DARWIN model benchmarks.

Endpoints:
- POST /api/v1/benchmark/run - Run benchmarks
- GET /api/v1/benchmark/results - Get latest results
- GET /api/v1/benchmark/results/{domain} - Get domain-specific results
- GET /api/v1/benchmark/datasets - List benchmark datasets
- GET /api/v1/benchmark/report - Generate formatted report
"""

from fastapi import APIRouter, HTTPException, Query, Response
from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional
from datetime import datetime
from enum import Enum

from ..core.logging import get_logger
from ..services.model_benchmark import (
    BenchmarkRunner,
    BenchmarkDatasets,
    BenchmarkDomain,
    BenchmarkQuestion,
    BenchmarkResult,
    EvaluationScore
)
from ..services.ollama_client import OllamaModel

logger = get_logger("darwin.benchmark_router")

router = APIRouter(prefix="/api/v1/benchmark", tags=["Benchmarks"])


# ==================== REQUEST/RESPONSE MODELS ====================

class BenchmarkRunRequest(BaseModel):
    """Request to run benchmarks."""
    domains: Optional[List[str]] = Field(None, description="Specific domains to benchmark (null = all)")
    models: Optional[List[str]] = Field(None, description="Specific models to benchmark (null = all)")
    temperature: float = Field(0.7, ge=0.0, le=2.0, description="Sampling temperature")
    max_tokens: int = Field(512, ge=10, le=4096, description="Max tokens to generate")


class BenchmarkQuestionResponse(BaseModel):
    """Benchmark question info."""
    id: str
    domain: str
    question: str
    context: Optional[str]
    expected_keywords: List[str]
    expected_concepts: List[str]
    difficulty: str


class EvaluationScoreResponse(BaseModel):
    """Evaluation score response."""
    question_id: str
    model_name: str
    relevance: float
    accuracy: float
    completeness: float
    technical_depth: float
    clarity: float
    domain_expertise: float
    overall_score: float
    keyword_match_ratio: float
    concept_coverage_ratio: float


class BenchmarkResultResponse(BaseModel):
    """Benchmark result response."""
    domain: str
    model_name: str
    model_type: str
    total_questions: int
    avg_relevance: float
    avg_accuracy: float
    avg_completeness: float
    avg_technical_depth: float
    avg_clarity: float
    avg_domain_expertise: float
    overall_score: float
    avg_response_time_ms: float
    avg_tokens_generated: float
    timestamp: datetime
    question_scores: Optional[List[EvaluationScoreResponse]] = None


class BenchmarkRunResponse(BaseModel):
    """Response from benchmark run."""
    success: bool
    message: str
    domains_tested: int
    models_tested: int
    total_questions: int
    results: Dict[str, List[BenchmarkResultResponse]]
    execution_time_seconds: float
    timestamp: datetime


class BenchmarkDatasetsResponse(BaseModel):
    """Response listing available benchmark datasets."""
    total_domains: int
    domains: Dict[str, Any]
    total_questions: int


# ==================== GLOBAL STATE ====================

# Cache for latest benchmark results
_latest_results: Dict[str, Dict] = {}
_benchmark_runner: Optional[BenchmarkRunner] = None


async def get_benchmark_runner() -> BenchmarkRunner:
    """Get or create benchmark runner singleton."""
    global _benchmark_runner

    if _benchmark_runner is None:
        _benchmark_runner = BenchmarkRunner()
        await _benchmark_runner.initialize()
        logger.info("✅ BenchmarkRunner initialized")

    return _benchmark_runner


# ==================== ENDPOINTS ====================

@router.post("/run", response_model=BenchmarkRunResponse)
async def run_benchmarks(
    request: BenchmarkRunRequest,
    response: Response
):
    """
    🏃 RUN MODEL BENCHMARKS

    Execute benchmarks on specified domains and models.
    Results are cached and can be retrieved via /results endpoint.

    **Example**:
    ```json
    {
      "domains": ["biomaterials", "medical"],
      "models": ["darwin-biomaterials-local", "darwin-medical-local"],
      "temperature": 0.7,
      "max_tokens": 512
    }
    ```
    """
    import time
    start_time = time.time()

    try:
        logger.info(f"📊 Starting benchmark run: domains={request.domains}, models={request.models}")

        # Get runner
        runner = await get_benchmark_runner()

        # Determine domains to test
        if request.domains:
            try:
                domains = [BenchmarkDomain(d) for d in request.domains]
            except ValueError as e:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid domain: {e}"
                )
        else:
            domains = list(BenchmarkDomain)

        # Determine models to test
        if request.models:
            try:
                models = [OllamaModel(m) for m in request.models]
            except ValueError as e:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid model: {e}"
                )
        else:
            models = [
                OllamaModel.DARWIN_BIOMATERIALS_LOCAL,
                OllamaModel.DARWIN_MEDICAL_LOCAL,
                OllamaModel.DARWIN_PHARMACOLOGY_LOCAL,
                OllamaModel.DARWIN_QUANTUM_LOCAL,
                OllamaModel.DARWIN_PHILOSOPHY_LOCAL,
                OllamaModel.DARWIN_MATHEMATICS_LOCAL,
            ]

        # Get benchmark datasets
        all_benchmarks = BenchmarkDatasets.get_all_benchmarks()

        # Run benchmarks
        results_dict = {}
        total_questions = 0

        for domain in domains:
            questions = all_benchmarks.get(domain, [])
            if not questions:
                logger.warning(f"No questions for domain: {domain.value}")
                continue

            total_questions += len(questions)
            domain_results = []

            for model in models:
                try:
                    result = await runner.run_domain_benchmark(domain, model, questions)

                    # Convert to response model
                    result_response = BenchmarkResultResponse(
                        domain=result.domain.value,
                        model_name=result.model_name,
                        model_type=result.model_type,
                        total_questions=result.total_questions,
                        avg_relevance=result.avg_relevance,
                        avg_accuracy=result.avg_accuracy,
                        avg_completeness=result.avg_completeness,
                        avg_technical_depth=result.avg_technical_depth,
                        avg_clarity=result.avg_clarity,
                        avg_domain_expertise=result.avg_domain_expertise,
                        overall_score=result.overall_score,
                        avg_response_time_ms=result.avg_response_time_ms,
                        avg_tokens_generated=result.avg_tokens_generated,
                        timestamp=result.timestamp,
                        question_scores=None  # Don't include in summary response
                    )

                    domain_results.append(result_response)

                except Exception as e:
                    logger.error(f"Failed to benchmark {model.value} on {domain.value}: {e}")
                    continue

            if domain_results:
                results_dict[domain.value] = domain_results

        # Cache results
        global _latest_results
        _latest_results = {
            "results": results_dict,
            "timestamp": datetime.utcnow(),
            "execution_time": time.time() - start_time
        }

        # Build response
        execution_time = time.time() - start_time

        benchmark_response = BenchmarkRunResponse(
            success=True,
            message=f"Benchmark completed: {len(results_dict)} domains, {len(models)} models",
            domains_tested=len(results_dict),
            models_tested=len(models),
            total_questions=total_questions,
            results=results_dict,
            execution_time_seconds=execution_time,
            timestamp=datetime.utcnow()
        )

        # Set response headers
        response.headers["X-Benchmark-Domains"] = str(len(results_dict))
        response.headers["X-Benchmark-Models"] = str(len(models))
        response.headers["X-Benchmark-Questions"] = str(total_questions)
        response.headers["X-Execution-Time"] = f"{execution_time:.2f}s"

        logger.info(f"✅ Benchmark completed in {execution_time:.2f}s")
        return benchmark_response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Benchmark run failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Benchmark execution failed: {str(e)}"
        )


@router.get("/results", response_model=Dict[str, Any])
async def get_latest_results():
    """
    📊 GET LATEST BENCHMARK RESULTS

    Retrieve cached results from most recent benchmark run.
    """
    try:
        global _latest_results

        if not _latest_results:
            raise HTTPException(
                status_code=404,
                detail="No benchmark results available. Run benchmarks first via POST /benchmark/run"
            )

        return _latest_results

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get results: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/results/{domain}", response_model=List[BenchmarkResultResponse])
async def get_domain_results(domain: str):
    """
    📊 GET DOMAIN-SPECIFIC RESULTS

    Retrieve benchmark results for a specific domain.
    """
    try:
        global _latest_results

        if not _latest_results:
            raise HTTPException(
                status_code=404,
                detail="No benchmark results available"
            )

        results_dict = _latest_results.get("results", {})
        domain_results = results_dict.get(domain)

        if not domain_results:
            raise HTTPException(
                status_code=404,
                detail=f"No results for domain: {domain}"
            )

        return domain_results

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get domain results: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/datasets", response_model=BenchmarkDatasetsResponse)
async def get_benchmark_datasets():
    """
    📋 LIST BENCHMARK DATASETS

    Get information about available benchmark datasets.
    """
    try:
        all_benchmarks = BenchmarkDatasets.get_all_benchmarks()

        domains_info = {}
        total_questions = 0

        for domain, questions in all_benchmarks.items():
            total_questions += len(questions)
            domains_info[domain.value] = {
                "total_questions": len(questions),
                "difficulties": {
                    "easy": sum(1 for q in questions if q.difficulty == "easy"),
                    "medium": sum(1 for q in questions if q.difficulty == "medium"),
                    "hard": sum(1 for q in questions if q.difficulty == "hard")
                },
                "sample_question": questions[0].question if questions else None
            }

        return BenchmarkDatasetsResponse(
            total_domains=len(all_benchmarks),
            domains=domains_info,
            total_questions=total_questions
        )

    except Exception as e:
        logger.error(f"Failed to get datasets: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/report")
async def get_benchmark_report():
    """
    📄 GENERATE BENCHMARK REPORT

    Generate human-readable text report of latest benchmarks.
    """
    try:
        global _latest_results

        if not _latest_results:
            raise HTTPException(
                status_code=404,
                detail="No benchmark results available"
            )

        results_dict = _latest_results.get("results", {})

        # Convert to format expected by generate_report
        runner = await get_benchmark_runner()

        # Reconstruct results from cached data
        reconstructed_results = {}
        for domain_name, domain_results in results_dict.items():
            domain = BenchmarkDomain(domain_name)
            # Note: We don't have full BenchmarkResult objects in cache
            # This is simplified - in production would cache full objects
            reconstructed_results[domain] = []

        # Generate simplified report
        report_lines = []
        report_lines.append("\n" + "="*80)
        report_lines.append("🎯 DARWIN MODEL BENCHMARK REPORT")
        report_lines.append("="*80)
        report_lines.append(f"Timestamp: {_latest_results.get('timestamp', datetime.utcnow()).isoformat()}")
        report_lines.append(f"Execution Time: {_latest_results.get('execution_time', 0):.2f}s")
        report_lines.append("")

        for domain_name, domain_results in results_dict.items():
            report_lines.append(f"\n📊 Domain: {domain_name.upper()}")
            report_lines.append("-" * 80)

            for result in domain_results:
                report_lines.append(f"\n  Model: {result.model_name}")
                report_lines.append(f"  Questions: {result.total_questions}")
                report_lines.append(f"  Overall Score: {result.overall_score:.3f}")
                report_lines.append(f"  Metrics:")
                report_lines.append(f"    - Relevance:        {result.avg_relevance:.3f}")
                report_lines.append(f"    - Accuracy:         {result.avg_accuracy:.3f}")
                report_lines.append(f"    - Completeness:     {result.avg_completeness:.3f}")
                report_lines.append(f"    - Technical Depth:  {result.avg_technical_depth:.3f}")
                report_lines.append(f"    - Clarity:          {result.avg_clarity:.3f}")
                report_lines.append(f"    - Domain Expertise: {result.avg_domain_expertise:.3f}")
                report_lines.append(f"  Performance:")
                report_lines.append(f"    - Avg Response Time: {result.avg_response_time_ms:.0f}ms")
                report_lines.append(f"    - Avg Tokens:        {result.avg_tokens_generated:.0f}")

        report_lines.append("\n" + "="*80)
        report_lines.append("✅ Benchmark Complete")
        report_lines.append("="*80)

        report = "\n".join(report_lines)

        return Response(content=report, media_type="text/plain")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to generate report: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def benchmark_health():
    """Health check for benchmark system."""
    try:
        global _benchmark_runner, _latest_results

        return {
            "status": "healthy",
            "runner_initialized": _benchmark_runner is not None,
            "has_cached_results": bool(_latest_results),
            "total_domains_available": len(list(BenchmarkDomain)),
            "timestamp": datetime.utcnow()
        }

    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.utcnow()
        }


# ==================== EXPORTS ====================

__all__ = ["router"]
