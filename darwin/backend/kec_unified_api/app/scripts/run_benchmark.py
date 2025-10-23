#!/usr/bin/env python3
"""Run Model Benchmark - CLI Script

🏃 DARWIN MODEL BENCHMARK CLI
Command-line tool to run benchmarks on DARWIN specialized models.

Usage:
    # Run all benchmarks
    python run_benchmark.py --all

    # Run specific domain
    python run_benchmark.py --domain biomaterials

    # Run specific model
    python run_benchmark.py --model darwin-biomaterials-local

    # Run full suite and save report
    python run_benchmark.py --all --output ./benchmark_report.txt

    # Benchmark with custom parameters
    python run_benchmark.py --domain pharmacology --temperature 0.8 --max-tokens 1024
"""

import asyncio
import argparse
import sys
import json
from pathlib import Path
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.services.model_benchmark import (
    BenchmarkRunner,
    BenchmarkDatasets,
    BenchmarkDomain
)
from app.services.ollama_client import OllamaModel, get_ollama_client
from app.core.logging import get_logger

logger = get_logger("darwin.benchmark_cli")


def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="🏃 DARWIN Model Benchmark CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run all benchmarks
  python run_benchmark.py --all

  # Run specific domain
  python run_benchmark.py --domain biomaterials

  # Run specific model on specific domain
  python run_benchmark.py --domain medical --model darwin-medical-local

  # Run and save report
  python run_benchmark.py --all --output benchmark_results.txt --json results.json
        """
    )

    # Benchmark selection
    parser.add_argument("--all", action="store_true",
                       help="Run all benchmarks (all domains, all models)")
    parser.add_argument("--domain", type=str, choices=[d.value for d in BenchmarkDomain],
                       help="Specific domain to benchmark")
    parser.add_argument("--model", type=str,
                       help="Specific model to benchmark (e.g., darwin-biomaterials-local)")

    # Output options
    parser.add_argument("--output", "-o", type=str,
                       help="Output file for human-readable report")
    parser.add_argument("--json", type=str,
                       help="Output file for JSON results")
    parser.add_argument("--verbose", "-v", action="store_true",
                       help="Verbose logging")

    # Model parameters
    parser.add_argument("--temperature", type=float, default=0.7,
                       help="Sampling temperature (default: 0.7)")
    parser.add_argument("--max-tokens", type=int, default=512,
                       help="Maximum tokens to generate (default: 512)")

    return parser.parse_args()


async def run_benchmarks(args):
    """Main benchmark execution."""
    try:
        logger.info("🚀 Starting DARWIN Model Benchmarks...")
        logger.info(f"Timestamp: {datetime.utcnow().isoformat()}")

        # Initialize benchmark runner
        runner = BenchmarkRunner()
        await runner.initialize()

        # Determine what to benchmark
        if args.all:
            logger.info("📊 Running ALL benchmarks (all domains, all models)")
            results = await runner.run_all_benchmarks()

        elif args.domain and args.model:
            # Specific domain and model
            domain = BenchmarkDomain(args.domain)
            try:
                model = OllamaModel(args.model)
            except ValueError:
                logger.error(f"Invalid model: {args.model}")
                logger.info(f"Available models: {[m.value for m in OllamaModel]}")
                return 1

            logger.info(f"📊 Benchmarking {model.value} on {domain.value}")
            result = await runner.run_domain_benchmark(domain, model)
            results = {domain: [result]}

        elif args.domain:
            # All models for specific domain
            domain = BenchmarkDomain(args.domain)
            logger.info(f"📊 Benchmarking all models on {domain.value}")

            models = [
                OllamaModel.DARWIN_BIOMATERIALS_LOCAL,
                OllamaModel.DARWIN_MEDICAL_LOCAL,
                OllamaModel.DARWIN_PHARMACOLOGY_LOCAL,
                OllamaModel.DARWIN_QUANTUM_LOCAL,
                OllamaModel.DARWIN_PHILOSOPHY_LOCAL,
                OllamaModel.DARWIN_MATHEMATICS_LOCAL,
            ]

            domain_results = []
            all_benchmarks = BenchmarkDatasets.get_all_benchmarks()
            questions = all_benchmarks.get(domain, [])

            for model in models:
                try:
                    result = await runner.run_domain_benchmark(domain, model, questions)
                    domain_results.append(result)
                except Exception as e:
                    logger.error(f"Failed to benchmark {model.value}: {e}")
                    continue

            results = {domain: domain_results}

        elif args.model:
            # Specific model on all domains
            try:
                model = OllamaModel(args.model)
            except ValueError:
                logger.error(f"Invalid model: {args.model}")
                return 1

            logger.info(f"📊 Benchmarking {model.value} on all domains")

            results = {}
            all_benchmarks = BenchmarkDatasets.get_all_benchmarks()

            for domain, questions in all_benchmarks.items():
                try:
                    result = await runner.run_domain_benchmark(domain, model, questions)
                    results[domain] = [result]
                except Exception as e:
                    logger.error(f"Failed on domain {domain.value}: {e}")
                    continue

        else:
            logger.error("Must specify --all, --domain, or --model")
            return 1

        # Generate report
        report = runner.generate_report(results)
        print(report)

        # Save outputs if requested
        if args.output:
            with open(args.output, 'w') as f:
                f.write(report)
            logger.info(f"✅ Report saved to: {args.output}")

        if args.json:
            json_data = {}
            for domain, domain_results in results.items():
                json_data[domain.value] = [
                    {
                        "model_name": r.model_name,
                        "total_questions": r.total_questions,
                        "overall_score": r.overall_score,
                        "avg_relevance": r.avg_relevance,
                        "avg_accuracy": r.avg_accuracy,
                        "avg_completeness": r.avg_completeness,
                        "avg_technical_depth": r.avg_technical_depth,
                        "avg_clarity": r.avg_clarity,
                        "avg_domain_expertise": r.avg_domain_expertise,
                        "avg_response_time_ms": r.avg_response_time_ms,
                        "avg_tokens_generated": r.avg_tokens_generated,
                        "timestamp": r.timestamp.isoformat()
                    }
                    for r in domain_results
                ]

            with open(args.json, 'w') as f:
                json.dump(json_data, f, indent=2)
            logger.info(f"✅ JSON results saved to: {args.json}")

        logger.info("🎉 Benchmark completed successfully!")
        return 0

    except Exception as e:
        logger.error(f"Benchmark failed: {e}", exc_info=True)
        return 1


def main():
    """Main entry point."""
    args = parse_args()

    # Configure logging
    if args.verbose:
        import logging
        logging.getLogger("darwin").setLevel(logging.DEBUG)

    # Run benchmarks
    exit_code = asyncio.run(run_benchmarks(args))
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
