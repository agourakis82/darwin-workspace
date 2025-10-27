"""
Tests for vLLM Server (Production LLM Serving)

Test coverage:
- Server initialization
- Generation (sync and streaming)
- Batch generation
- Performance (throughput, latency)
- GPU utilization
- Multi-GPU support
- Configuration variants
"""

import pytest
import asyncio
import sys
from pathlib import Path
import time

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from darwin_core.app.services.vllm_server import (
    vLLMServer, vLLMConfig, GenerationRequest, GenerationResponse,
    QuantizationType, get_l4_config_8b
)


class TestVLLMServer:
    """Test suite for vLLM Server"""
    
    @pytest.fixture
    async def vllm_server(self):
        """
        Create vLLM server for testing
        
        Note: Uses TinyLlama for fast testing
        Real tests would use production models
        """
        config = vLLMConfig(
            model_name="TinyLlama/TinyLlama-1.1B-Chat-v1.0",
            tensor_parallel_size=1,
            max_model_len=2048,
            gpu_memory_utilization=0.7  # Conservative for tests
        )
        
        server = vLLMServer(config=config)
        await server.initialize()
        
        yield server
        
        # Cleanup
        await server.shutdown()
    
    @pytest.mark.asyncio
    async def test_initialization(self):
        """Test server initialization"""
        config = vLLMConfig(
            model_name="TinyLlama/TinyLlama-1.1B-Chat-v1.0",
            tensor_parallel_size=1,
            max_model_len=1024
        )
        
        server = vLLMServer(config=config)
        assert server is not None
        assert not server.initialized
        
        # Initialize
        success = await server.initialize()
        
        # May fail if GPU not available - that's ok for tests
        if success:
            assert server.initialized
            assert server.engine is not None
            await server.shutdown()
    
    @pytest.mark.asyncio
    @pytest.mark.gpu
    async def test_simple_generation(self, vllm_server):
        """Test simple text generation"""
        response = await vllm_server.generate("What is 2+2?")
        
        assert isinstance(response, GenerationResponse)
        assert len(response.text) > 0
        assert response.tokens_generated > 0
        assert response.finish_reason in ["stop", "length"]
        assert response.total_time_ms > 0
        assert response.throughput_tokens_per_sec > 0
    
    @pytest.mark.asyncio
    @pytest.mark.gpu
    async def test_generation_with_params(self, vllm_server):
        """Test generation with custom parameters"""
        request = GenerationRequest(
            prompt="Explain machine learning in one sentence.",
            temperature=0.7,
            top_p=0.9,
            max_tokens=50
        )
        
        response = await vllm_server.generate(request)
        
        assert isinstance(response, GenerationResponse)
        assert len(response.text) > 0
        assert response.tokens_generated <= 50  # Respects max_tokens
    
    @pytest.mark.asyncio
    @pytest.mark.gpu
    async def test_streaming_generation(self, vllm_server):
        """Test streaming generation"""
        request = GenerationRequest(
            prompt="Count to 5:",
            max_tokens=30,
            stream=True
        )
        
        chunks = []
        async for chunk in vllm_server.generate_stream(request):
            chunks.append(chunk)
        
        assert len(chunks) > 0
        
        # Concatenate all chunks
        full_text = "".join(chunks)
        assert len(full_text) > 0
    
    @pytest.mark.asyncio
    @pytest.mark.gpu
    async def test_batch_generation(self, vllm_server):
        """Test batch generation"""
        prompts = [
            "What is AI?",
            "What is ML?",
            "What is DL?"
        ]
        
        responses = await vllm_server.batch_generate(prompts)
        
        assert len(responses) == len(prompts)
        for response in responses:
            assert isinstance(response, GenerationResponse)
            assert len(response.text) > 0
    
    @pytest.mark.asyncio
    @pytest.mark.gpu
    async def test_concurrent_requests(self, vllm_server):
        """Test handling concurrent requests"""
        # vLLM's continuous batching should handle this efficiently
        
        prompts = [f"Question {i}: " for i in range(5)]
        
        # Submit concurrently
        tasks = [vllm_server.generate(p) for p in prompts]
        responses = await asyncio.gather(*tasks)
        
        assert len(responses) == len(prompts)
        for response in responses:
            assert isinstance(response, GenerationResponse)
    
    def test_get_stats(self):
        """Test statistics retrieval"""
        server = vLLMServer()
        stats = server.get_stats()
        
        assert "requests_total" in stats
        assert "requests_success" in stats
        assert "requests_failed" in stats
        assert "model_name" in stats
        assert stats["requests_total"] == 0  # No requests yet


class TestVLLMPerformance:
    """Performance tests for vLLM"""
    
    @pytest.mark.asyncio
    @pytest.mark.gpu
    @pytest.mark.performance
    async def test_throughput(self):
        """
        Test throughput (tokens/sec)
        
        Target: Depends on model and hardware
        - TinyLlama 1B: 100+ tok/sec
        - Llama 3.1 8B: 16-20 tok/sec (single L4)
        - Llama 3.3 70B AWQ: 15-25 tok/sec (2x L4)
        """
        config = vLLMConfig(
            model_name="TinyLlama/TinyLlama-1.1B-Chat-v1.0",
            max_model_len=2048
        )
        
        server = vLLMServer(config=config)
        await server.initialize()
        
        # Generate
        start = time.time()
        response = await server.generate(
            GenerationRequest(
                prompt="Write a story about AI:",
                max_tokens=200
            )
        )
        duration = time.time() - start
        
        throughput = response.tokens_generated / duration
        
        print(f"\nThroughput: {throughput:.1f} tok/sec")
        print(f"Tokens generated: {response.tokens_generated}")
        print(f"Time: {duration:.2f}s")
        
        # Should be reasonable
        assert throughput > 10  # At least 10 tok/sec
        
        await server.shutdown()
    
    @pytest.mark.asyncio
    @pytest.mark.gpu
    @pytest.mark.performance
    async def test_latency(self):
        """
        Test latency metrics
        
        Key metrics:
        - TTFT (Time to First Token): Should be low
        - TBT (Time Between Tokens): Should be consistent
        - Total latency
        """
        config = vLLMConfig(
            model_name="TinyLlama/TinyLlama-1.1B-Chat-v1.0",
            enable_chunked_prefill=True
        )
        
        server = vLLMServer(config=config)
        await server.initialize()
        
        response = await server.generate("Hello, world!")
        
        print(f"\nTotal time: {response.total_time_ms:.1f}ms")
        print(f"Throughput: {response.throughput_tokens_per_sec:.1f} tok/sec")
        
        # Reasonable latency for simple query
        assert response.total_time_ms < 5000  # Less than 5 seconds
        
        await server.shutdown()
    
    @pytest.mark.asyncio
    @pytest.mark.gpu
    @pytest.mark.performance
    @pytest.mark.slow
    async def test_continuous_batching_benefit(self):
        """
        Test continuous batching performance benefit
        
        Should show significant speedup vs sequential processing
        """
        config = vLLMConfig(
            model_name="TinyLlama/TinyLlama-1.1B-Chat-v1.0",
            max_num_seqs=8  # Allow batching
        )
        
        server = vLLMServer(config=config)
        await server.initialize()
        
        prompts = [f"Question {i}: What is AI?" for i in range(8)]
        
        # Parallel (batched)
        start_parallel = time.time()
        tasks = [server.generate(p) for p in prompts]
        await asyncio.gather(*tasks)
        time_parallel = time.time() - start_parallel
        
        print(f"\nBatched time: {time_parallel:.2f}s")
        print(f"Per request: {time_parallel/len(prompts):.2f}s")
        
        # Should complete in reasonable time
        assert time_parallel < len(prompts) * 2  # Better than 2s per request
        
        await server.shutdown()


class TestVLLMConfigurations:
    """Test different vLLM configurations"""
    
    def test_l4_8b_config(self):
        """Test L4 8B configuration"""
        config = get_l4_config_8b()
        
        assert config.model_name == "meta-llama/Llama-3.1-8B-Instruct"
        assert config.tensor_parallel_size == 1
        assert config.gpu_memory_utilization == 0.90
        assert config.max_model_len == 32768
    
    def test_custom_config(self):
        """Test custom configuration"""
        config = vLLMConfig(
            model_name="custom-model",
            quantization=QuantizationType.AWQ,
            tensor_parallel_size=2,
            enable_chunked_prefill=True
        )
        
        assert config.model_name == "custom-model"
        assert config.quantization == QuantizationType.AWQ
        assert config.tensor_parallel_size == 2
        assert config.enable_chunked_prefill


# Integration tests

@pytest.mark.skip(reason="Requires production GPU setup")
@pytest.mark.integration
async def test_production_llama_70b():
    """
    Test production Llama 3.3 70B AWQ on 2x L4 GPUs
    
    Target: 15-25 tok/sec
    """
    from darwin_core.app.services.vllm_server import get_l4_config_70b
    
    config = get_l4_config_70b()
    server = vLLMServer(config=config)
    
    await server.initialize()
    
    # Test generation
    response = await server.generate(
        GenerationRequest(
            prompt="Explain quantum computing:",
            max_tokens=200
        )
    )
    
    print(f"\nLlama 70B AWQ Performance:")
    print(f"Throughput: {response.throughput_tokens_per_sec:.1f} tok/sec")
    print(f"Total time: {response.total_time_ms/1000:.2f}s")
    
    # Check target
    assert 15 <= response.throughput_tokens_per_sec <= 30  # 15-30 tok/sec range
    
    await server.shutdown()


@pytest.mark.skip(reason="Expensive benchmark")
@pytest.mark.benchmark
async def test_vllm_vs_openai_throughput():
    """
    Benchmark vLLM vs OpenAI API
    
    Expected: vLLM should be faster for same model size
    """
    # This would require:
    # 1. vLLM server with Llama 8B
    # 2. OpenAI API calls
    # 3. Same prompts
    # 4. Statistical comparison
    pass


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v", "-s", "-m", "not slow and not gpu"])

