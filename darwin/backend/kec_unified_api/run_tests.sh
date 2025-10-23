#!/bin/bash

# DARWIN Local Models Suite - Test Runner
# Comprehensive test execution script with multiple options

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default values
TEST_TYPE="all"
COVERAGE=false
PARALLEL=false
VERBOSE=false
MARKERS=""
OLLAMA_CHECK=true

# Help message
show_help() {
    cat << EOF
DARWIN Test Runner

Usage: ./run_tests.sh [OPTIONS]

Options:
    -t, --type TYPE       Test type to run (default: all)
                         Options: all, unit, integration, e2e, performance
    -c, --coverage       Enable coverage reporting
    -p, --parallel       Run tests in parallel (faster)
    -v, --verbose        Verbose output
    -m, --markers MARKERS Specific pytest markers to run
    --no-ollama-check    Skip Ollama availability check
    -h, --help           Show this help message

Examples:
    ./run_tests.sh                          # Run all tests
    ./run_tests.sh -t unit                  # Run only unit tests
    ./run_tests.sh -t e2e -v                # Run E2E tests with verbose output
    ./run_tests.sh --coverage               # Run all tests with coverage
    ./run_tests.sh -t performance --parallel # Run performance tests in parallel
    ./run_tests.sh -m "not slow"            # Run all except slow tests

Test Types:
    all          - All tests (unit + integration + e2e + performance)
    unit         - Unit tests only (fast, no external dependencies)
    integration  - Integration tests (require API)
    e2e          - End-to-end tests (require full system + Ollama)
    performance  - Performance and load tests (require Ollama + GPU)
EOF
}

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -t|--type)
            TEST_TYPE="$2"
            shift 2
            ;;
        -c|--coverage)
            COVERAGE=true
            shift
            ;;
        -p|--parallel)
            PARALLEL=true
            shift
            ;;
        -v|--verbose)
            VERBOSE=true
            shift
            ;;
        -m|--markers)
            MARKERS="$2"
            shift 2
            ;;
        --no-ollama-check)
            OLLAMA_CHECK=false
            shift
            ;;
        -h|--help)
            show_help
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            show_help
            exit 1
            ;;
    esac
done

# Banner
echo -e "${BLUE}"
echo "╔═══════════════════════════════════════════════════════╗"
echo "║   DARWIN Local Models Suite - Test Runner           ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Check if venv is activated
if [[ -z "$VIRTUAL_ENV" ]]; then
    echo -e "${YELLOW}⚠️  Virtual environment not activated${NC}"
    echo "Activating venv..."
    source venv/bin/activate
fi

# Check Python version
PYTHON_VERSION=$(python --version | cut -d' ' -f2)
echo -e "${BLUE}🐍 Python version: ${PYTHON_VERSION}${NC}"

# Install test dependencies if needed
if ! python -c "import pytest" &> /dev/null; then
    echo -e "${YELLOW}📦 Installing test dependencies...${NC}"
    pip install -q -r requirements-test.txt
fi

# Check Ollama if needed
if [ "$OLLAMA_CHECK" = true ] && [[ "$TEST_TYPE" != "unit" ]]; then
    echo -e "${BLUE}🔍 Checking Ollama availability...${NC}"
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Ollama is running${NC}"
    else
        echo -e "${RED}❌ Ollama is not running${NC}"
        echo "Start Ollama with: ollama serve"
        echo "Or skip check with: --no-ollama-check"
        exit 1
    fi
fi

# Check GPU (for performance tests)
if [[ "$TEST_TYPE" == "performance" ]] || [[ "$TEST_TYPE" == "all" ]]; then
    if command -v nvidia-smi &> /dev/null; then
        echo -e "${BLUE}🎮 GPU detected:${NC}"
        nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | head -1
    else
        echo -e "${YELLOW}⚠️  No GPU detected - some performance tests may be skipped${NC}"
    fi
fi

# Build pytest command
PYTEST_CMD="pytest"

# Add test type markers
case $TEST_TYPE in
    unit)
        PYTEST_CMD="$PYTEST_CMD -m unit"
        echo -e "${BLUE}📝 Running: Unit Tests${NC}"
        ;;
    integration)
        PYTEST_CMD="$PYTEST_CMD -m integration"
        echo -e "${BLUE}🔗 Running: Integration Tests${NC}"
        ;;
    e2e)
        PYTEST_CMD="$PYTEST_CMD -m e2e"
        echo -e "${BLUE}🌐 Running: End-to-End Tests${NC}"
        ;;
    performance)
        PYTEST_CMD="$PYTEST_CMD -m performance"
        echo -e "${BLUE}⚡ Running: Performance Tests${NC}"
        ;;
    all)
        echo -e "${BLUE}🎯 Running: All Tests${NC}"
        ;;
    *)
        echo -e "${RED}Invalid test type: $TEST_TYPE${NC}"
        exit 1
        ;;
esac

# Add custom markers if specified
if [[ -n "$MARKERS" ]]; then
    PYTEST_CMD="$PYTEST_CMD -m \"$MARKERS\""
    echo -e "${BLUE}🏷️  Custom markers: $MARKERS${NC}"
fi

# Add coverage
if [ "$COVERAGE" = true ]; then
    PYTEST_CMD="$PYTEST_CMD --cov --cov-config=.coveragerc --cov-report=html --cov-report=term-missing"
    echo -e "${BLUE}📊 Coverage: Enabled${NC}"
fi

# Add parallel execution
if [ "$PARALLEL" = true ]; then
    PYTEST_CMD="$PYTEST_CMD -n auto"
    echo -e "${BLUE}⚙️  Parallel: Enabled${NC}"
fi

# Add verbosity
if [ "$VERBOSE" = true ]; then
    PYTEST_CMD="$PYTEST_CMD -vv"
    echo -e "${BLUE}📢 Verbose: Enabled${NC}"
fi

# Add test path
PYTEST_CMD="$PYTEST_CMD tests/"

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}🚀 Command: ${PYTEST_CMD}${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"

# Run tests
START_TIME=$(date +%s)

if eval $PYTEST_CMD; then
    END_TIME=$(date +%s)
    DURATION=$((END_TIME - START_TIME))

    echo -e "\n${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${GREEN}✅ Tests completed successfully!${NC}"
    echo -e "${BLUE}⏱️  Duration: ${DURATION}s${NC}"

    if [ "$COVERAGE" = true ]; then
        echo -e "${BLUE}📊 Coverage report: htmlcov/index.html${NC}"
    fi

    exit 0
else
    END_TIME=$(date +%s)
    DURATION=$((END_TIME - START_TIME))

    echo -e "\n${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${RED}❌ Tests failed!${NC}"
    echo -e "${BLUE}⏱️  Duration: ${DURATION}s${NC}"

    exit 1
fi
