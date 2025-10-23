#!/bin/bash
# Helper script to run Complex Systems examples with correct PYTHONPATH

# Get the script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
WORKSPACE_ROOT="$( cd "$SCRIPT_DIR/../.." && pwd )"

# Set PYTHONPATH to include darwin backend
export PYTHONPATH="$WORKSPACE_ROOT/darwin/backend:$PYTHONPATH"

# Run the example
if [ -z "$1" ]; then
    echo "Usage: ./run_example.sh <example_number>"
    echo ""
    echo "Available examples:"
    echo "  1 - Social Network Analysis"
    echo "  2 - Chaos Theory (Lorenz Attractor)"
    echo "  3 - Epidemic Modeling (SIR)"
    echo "  4 - Swarm Intelligence (Boids)"
    echo ""
    echo "Example: ./run_example.sh 1"
    exit 1
fi

EXAMPLE_FILE="$SCRIPT_DIR/0${1}_*.py"
EXAMPLE=$(ls $EXAMPLE_FILE 2>/dev/null | head -n1)

if [ -z "$EXAMPLE" ]; then
    echo "Error: Example $1 not found"
    exit 1
fi

echo "Running: $(basename $EXAMPLE)"
echo "=========================================="
echo ""

python "$EXAMPLE"




