#!/usr/bin/env python3
"""
Test Runner for PBPK System
Comprehensive test runner for unit, integration, and E2E tests

Usage:
    python run_tests.py [options]

Options:
    --unit: Run unit tests only
    --integration: Run integration tests only
    --e2e: Run E2E tests only
    --all: Run all tests (default)
    --coverage: Generate coverage report
    --parallel: Run tests in parallel
    --verbose: Verbose output
"""

import sys
import os
import subprocess
import argparse
from pathlib import Path


def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"Command: {' '.join(command)}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(command, check=True, capture_output=False)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed with exit code {e.returncode}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Run PBPK system tests")
    parser.add_argument("--unit", action="store_true", help="Run unit tests only")
    parser.add_argument("--integration", action="store_true", help="Run integration tests only")
    parser.add_argument("--e2e", action="store_true", help="Run E2E tests only")
    parser.add_argument("--all", action="store_true", help="Run all tests (default)")
    parser.add_argument("--coverage", action="store_true", help="Generate coverage report")
    parser.add_argument("--parallel", action="store_true", help="Run tests in parallel")
    parser.add_argument("--verbose", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    # Default to all tests if no specific test type is specified
    if not any([args.unit, args.integration, args.e2e]):
        args.all = True
    
    # Base pytest command
    base_cmd = ["python", "-m", "pytest"]
    
    if args.verbose:
        base_cmd.append("-v")
    
    if args.coverage:
        base_cmd.extend(["--cov=darwin/backend/kec_unified_api", "--cov-report=html"])
    
    if args.parallel:
        base_cmd.extend(["-n", "auto"])
    
    success = True
    
    # Run unit tests
    if args.unit or args.all:
        unit_cmd = base_cmd + ["tests/unit/", "-m", "unit"]
        success &= run_command(unit_cmd, "Unit Tests")
    
    # Run integration tests
    if args.integration or args.all:
        integration_cmd = base_cmd + ["tests/integration/", "-m", "integration"]
        success &= run_command(integration_cmd, "Integration Tests")
    
    # Run E2E tests
    if args.e2e or args.all:
        e2e_cmd = base_cmd + ["tests/e2e/", "-m", "e2e"]
        success &= run_command(e2e_cmd, "End-to-End Tests")
    
    # Summary
    print(f"\n{'='*60}")
    if success:
        print("🎉 All tests completed successfully!")
    else:
        print("❌ Some tests failed!")
        sys.exit(1)
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
