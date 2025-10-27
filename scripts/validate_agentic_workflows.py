#!/usr/bin/env python3
"""
Validação de Agentic Workflows com Casos Científicos

Testa os workflows LangGraph com casos de uso reais do Darwin.

Usage:
    python scripts/validate_agentic_workflows.py
"""

import sys
import os
import asyncio
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from darwin_core.app.agents.agentic_workflow import (
    create_research_workflow,
    create_fast_workflow,
    DarwinAgenticWorkflow,
    WorkflowConfig
)


# Scientific test cases
SCIENTIFIC_TEST_CASES = [
    {
        "id": "biomaterials_porosity",
        "domain": "biomaterials",
        "task": (
            "What is the optimal porosity range for bone scaffolds "
            "that balances mechanical strength and vascularization? "
            "Consider both cortical and trabecular bone requirements."
        ),
        "expected_topics": [
            "porosity",
            "mechanical strength",
            "vascularization",
            "pore size",
            "interconnectivity"
        ],
        "min_iterations": 2,
        "difficulty": "medium"
    },
    {
        "id": "kec_analysis",
        "domain": "biomaterials",
        "task": (
            "Explain the significance of spectral entropy (H_spectral) "
            "in characterizing scaffold architecture. How does it relate "
            "to biological performance?"
        ),
        "expected_topics": [
            "spectral entropy",
            "graph theory",
            "scaffold",
            "topology",
            "complexity"
        ],
        "min_iterations": 1,
        "difficulty": "hard"
    },
    {
        "id": "pbpk_modeling",
        "domain": "pbpk",
        "task": (
            "How do we model drug distribution in a multi-compartment "
            "PBPK model? What are the key parameters?"
        ),
        "expected_topics": [
            "pharmacokinetics",
            "compartment",
            "distribution",
            "clearance",
            "volume"
        ],
        "min_iterations": 2,
        "difficulty": "medium"
    },
    {
        "id": "heliobiology",
        "domain": "heliobiology",
        "task": (
            "What are the potential mechanisms linking solar activity "
            "to biological rhythms in humans?"
        ),
        "expected_topics": [
            "solar",
            "circadian",
            "biological",
            "rhythm",
            "mechanism"
        ],
        "min_iterations": 2,
        "difficulty": "hard"
    },
    {
        "id": "quantum_metrics",
        "domain": "quantum",
        "task": (
            "Can quantum coherence metrics (σ_Q) be measured experimentally "
            "in biological scaffolds? What equipment would be needed?"
        ),
        "expected_topics": [
            "quantum",
            "coherence",
            "experimental",
            "measurement",
            "equipment"
        ],
        "min_iterations": 3,
        "difficulty": "very_hard"
    },
    {
        "id": "simple_definition",
        "domain": "general",
        "task": "What is a biomaterial?",
        "expected_topics": [
            "biomaterial",
            "material",
            "biological",
            "medical"
        ],
        "min_iterations": 1,
        "difficulty": "easy"
    }
]


def validate_result(result: dict, test_case: dict) -> dict:
    """
    Validate workflow result against test case
    
    Returns dict with validation metrics
    """
    validation = {
        "test_id": test_case["id"],
        "passed": True,
        "issues": [],
        "metrics": {}
    }
    
    # Check if workflow succeeded
    if not result.get("success"):
        validation["passed"] = False
        validation["issues"].append(f"Workflow failed: {result.get('error')}")
        return validation
    
    # Check synthesis exists
    synthesis = result.get("synthesis")
    if not synthesis:
        validation["passed"] = False
        validation["issues"].append("No synthesis produced")
        return validation
    
    # Check minimum length
    if len(synthesis) < 50:
        validation["passed"] = False
        validation["issues"].append(f"Synthesis too short ({len(synthesis)} chars)")
    
    validation["metrics"]["synthesis_length"] = len(synthesis)
    
    # Check expected topics
    synthesis_lower = synthesis.lower()
    topics_found = []
    topics_missing = []
    
    for topic in test_case["expected_topics"]:
        if topic.lower() in synthesis_lower:
            topics_found.append(topic)
        else:
            topics_missing.append(topic)
    
    validation["metrics"]["topics_found"] = len(topics_found)
    validation["metrics"]["topics_total"] = len(test_case["expected_topics"])
    validation["metrics"]["topic_coverage"] = len(topics_found) / len(test_case["expected_topics"])
    
    if topics_missing:
        validation["issues"].append(f"Missing topics: {', '.join(topics_missing)}")
    
    # Check iterations
    iterations = result.get("iterations", 0)
    validation["metrics"]["iterations"] = iterations
    
    if iterations < test_case.get("min_iterations", 1):
        validation["passed"] = False
        validation["issues"].append(
            f"Too few iterations ({iterations} < {test_case['min_iterations']})"
        )
    
    # Check validations
    validations = result.get("validations", [])
    validation["metrics"]["validation_checks"] = len(validations)
    
    if validations:
        # Check if any validation failed
        for val in validations:
            if not val.get("validated", True):
                validation["issues"].append("Validation check failed")
                break
    
    # Overall pass/fail
    if len(validation["issues"]) > 0:
        validation["passed"] = False
    
    return validation


async def run_validation():
    """Run validation suite"""
    print("=" * 70)
    print("Darwin Agentic Workflows - Validation Suite")
    print("=" * 70)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Test cases: {len(SCIENTIFIC_TEST_CASES)}")
    print()
    
    # Check if API keys are set
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  WARNING: OPENAI_API_KEY not set - workflows will fail")
        print("   Set with: export OPENAI_API_KEY='sk-...'")
        print()
    
    # Create workflow (fast mode for testing)
    print("Creating workflow...")
    try:
        workflow = create_research_workflow(
            model="gpt-3.5-turbo",  # Faster/cheaper for testing
            max_iterations=3
        )
        print("✅ Workflow created\n")
    except Exception as e:
        print(f"❌ Failed to create workflow: {e}")
        return
    
    # Run test cases
    results = []
    passed = 0
    failed = 0
    
    for i, test_case in enumerate(SCIENTIFIC_TEST_CASES, 1):
        print(f"\n{'='*70}")
        print(f"Test Case {i}/{len(SCIENTIFIC_TEST_CASES)}: {test_case['id']}")
        print(f"Domain: {test_case['domain']} | Difficulty: {test_case['difficulty']}")
        print(f"{'='*70}")
        print(f"Task: {test_case['task'][:100]}...")
        print()
        
        try:
            # Run workflow
            print("Running workflow...")
            result = workflow.run(test_case["task"])
            
            # Validate result
            validation = validate_result(result, test_case)
            
            # Print results
            if validation["passed"]:
                print("✅ PASSED")
                passed += 1
            else:
                print("❌ FAILED")
                failed += 1
            
            print(f"\nMetrics:")
            for key, value in validation["metrics"].items():
                print(f"  - {key}: {value}")
            
            if validation["issues"]:
                print(f"\nIssues:")
                for issue in validation["issues"]:
                    print(f"  - {issue}")
            
            print(f"\nSynthesis preview:")
            synthesis = result.get("synthesis", "")
            print(f"  {synthesis[:200]}...")
            
            # Store result
            results.append({
                "test_case": test_case,
                "result": result,
                "validation": validation
            })
            
        except Exception as e:
            print(f"❌ EXCEPTION: {e}")
            failed += 1
            results.append({
                "test_case": test_case,
                "result": {"success": False, "error": str(e)},
                "validation": {"passed": False, "issues": [str(e)]}
            })
    
    # Summary
    print("\n" + "=" * 70)
    print("VALIDATION SUMMARY")
    print("=" * 70)
    print(f"Total tests: {len(SCIENTIFIC_TEST_CASES)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Success rate: {(passed/len(SCIENTIFIC_TEST_CASES)*100):.1f}%")
    print()
    
    # Breakdown by difficulty
    print("Breakdown by difficulty:")
    difficulties = {}
    for result_data in results:
        difficulty = result_data["test_case"]["difficulty"]
        if difficulty not in difficulties:
            difficulties[difficulty] = {"passed": 0, "total": 0}
        
        difficulties[difficulty]["total"] += 1
        if result_data["validation"]["passed"]:
            difficulties[difficulty]["passed"] += 1
    
    for difficulty, stats in difficulties.items():
        rate = (stats["passed"] / stats["total"] * 100) if stats["total"] > 0 else 0
        print(f"  {difficulty}: {stats['passed']}/{stats['total']} ({rate:.1f}%)")
    
    # Average metrics
    print("\nAverage metrics:")
    all_metrics = [r["validation"]["metrics"] for r in results if r["validation"].get("metrics")]
    
    if all_metrics:
        avg_iterations = sum(m.get("iterations", 0) for m in all_metrics) / len(all_metrics)
        avg_synthesis_len = sum(m.get("synthesis_length", 0) for m in all_metrics) / len(all_metrics)
        avg_topic_coverage = sum(m.get("topic_coverage", 0) for m in all_metrics) / len(all_metrics)
        
        print(f"  Average iterations: {avg_iterations:.1f}")
        print(f"  Average synthesis length: {avg_synthesis_len:.0f} chars")
        print(f"  Average topic coverage: {avg_topic_coverage:.1%}")
    
    print("\n" + "=" * 70)
    print(f"Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    # Save results
    import json
    output_file = "agentic_validation_results.json"
    with open(output_file, "w") as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n✅ Detailed results saved to {output_file}")
    
    return results


if __name__ == "__main__":
    # Run async validation
    asyncio.run(run_validation())

