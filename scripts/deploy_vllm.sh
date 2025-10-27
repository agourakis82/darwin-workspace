#!/bin/bash
# Deploy vLLM Server for Darwin
# Supports multiple GPU configurations

set -e

echo "=== Darwin vLLM Deployment Script ==="
echo ""

# Configuration
MODEL=${MODEL:-"meta-llama/Llama-3.1-8B-Instruct"}
QUANTIZATION=${QUANTIZATION:-"none"}
TENSOR_PARALLEL=${TENSOR_PARALLEL:-1}
PORT=${PORT:-8000}
GPU_MEMORY=${GPU_MEMORY:-0.90}
MAX_MODEL_LEN=${MAX_MODEL_LEN:-32768}

echo "Configuration:"
echo "  Model: $MODEL"
echo "  Quantization: $QUANTIZATION"
echo "  Tensor Parallel: $TENSOR_PARALLEL"
echo "  Port: $PORT"
echo "  GPU Memory: $GPU_MEMORY"
echo "  Max Context: $MAX_MODEL_LEN"
echo ""

# Check GPU availability
if ! command -v nvidia-smi &> /dev/null; then
    echo "ERROR: nvidia-smi not found. GPU required for vLLM."
    exit 1
fi

echo "GPU Information:"
nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv,noheader
echo ""

# Check if vLLM is installed
if ! python -c "import vllm" 2>/dev/null; then
    echo "ERROR: vLLM not installed. Install with:"
    echo "  pip install vllm"
    exit 1
fi

# Build command
CMD="python -m vllm.entrypoints.openai.api_server"
CMD="$CMD --model $MODEL"
CMD="$CMD --port $PORT"
CMD="$CMD --tensor-parallel-size $TENSOR_PARALLEL"
CMD="$CMD --gpu-memory-utilization $GPU_MEMORY"
CMD="$CMD --max-model-len $MAX_MODEL_LEN"

# Add quantization if specified
if [ "$QUANTIZATION" != "none" ]; then
    CMD="$CMD --quantization $QUANTIZATION"
fi

# Advanced optimizations
CMD="$CMD --enable-chunked-prefill"
CMD="$CMD --disable-log-requests"  # For production
CMD="$CMD --max-num-seqs 256"  # High throughput

echo "Starting vLLM server..."
echo "Command: $CMD"
echo ""

# Run in background or foreground based on DAEMON env var
if [ "$DAEMON" = "true" ]; then
    echo "Running as daemon..."
    nohup $CMD > vllm_server.log 2>&1 &
    echo $! > vllm_server.pid
    echo "Server started with PID: $(cat vllm_server.pid)"
    echo "Logs: vllm_server.log"
    
    # Wait for server to be ready
    echo "Waiting for server to be ready..."
    for i in {1..30}; do
        if curl -s http://localhost:$PORT/health > /dev/null 2>&1; then
            echo "✅ Server is ready!"
            break
        fi
        if [ $i -eq 30 ]; then
            echo "❌ Server failed to start. Check logs."
            exit 1
        fi
        sleep 2
    done
else
    echo "Running in foreground..."
    exec $CMD
fi

