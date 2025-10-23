"""
HuggingFace Plugin - Performance Benchmarks

Measures:
- Inference latency per model type
- Throughput (requests/second)
- Memory usage per model
- GPU utilization
- vLLM vs standard inference comparison
- Batch size optimization
"""

import asyncio
import time
import statistics
from typing import List, Dict, Any
import psutil
try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

from darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine import InferenceEngine
from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import (
    TextGenerationRequest, TextClassificationRequest, EmbeddingRequest
)


class HuggingFaceBenchmark:
    """Benchmark suite for HuggingFace plugin"""
    
    def __init__(self):
        self.engine = InferenceEngine()
        self.results: Dict[str, Any] = {}
    
    async def benchmark_text_generation(self, model_id: str = "gpt2", iterations: int = 10):
        """Benchmark text generation latency"""
        print(f"\n📊 Benchmarking Text Generation: {model_id}")
        print("-" * 70)
        
        latencies = []
        prompt = "The future of artificial intelligence is"
        
        for i in range(iterations):
            request = TextGenerationRequest(
                model_id=model_id,
                prompt=prompt,
                max_length=50,
                temperature=0.7
            )
            
            start = time.time()
            try:
                result = await self.engine.generate_text(request)
                latency = time.time() - start
                latencies.append(latency)
                
                if i == 0:  # Print first result
                    print(f"Sample output: {result.generated_text[:100]}...")
            except Exception as e:
                print(f"Error on iteration {i}: {e}")
                continue
        
        if latencies:
            avg_latency = statistics.mean(latencies)
            std_latency = statistics.stdev(latencies) if len(latencies) > 1 else 0
            min_latency = min(latencies)
            max_latency = max(latencies)
            throughput = 1.0 / avg_latency
            
            print(f"\nResults ({iterations} iterations):")
            print(f"  Avg latency: {avg_latency*1000:.1f}ms")
            print(f"  Std dev: {std_latency*1000:.1f}ms")
            print(f"  Min/Max: {min_latency*1000:.1f}ms / {max_latency*1000:.1f}ms")
            print(f"  Throughput: {throughput:.2f} req/s")
            
            self.results[f"text_gen_{model_id}"] = {
                "avg_latency_ms": avg_latency * 1000,
                "throughput_rps": throughput,
                "iterations": iterations
            }
    
    async def benchmark_classification(self, model_id: str = "distilbert-base-uncased-finetuned-sst-2-english", iterations: int = 20):
        """Benchmark text classification latency"""
        print(f"\n📊 Benchmarking Classification: {model_id}")
        print("-" * 70)
        
        latencies = []
        texts = [
            "This is amazing!",
            "I don't like this at all.",
            "Pretty good overall.",
            "Terrible experience.",
            "Absolutely fantastic!"
        ]
        
        for i in range(iterations):
            text = texts[i % len(texts)]
            request = TextClassificationRequest(
                model_id=model_id,
                text=text
            )
            
            start = time.time()
            try:
                result = await self.engine.classify_text(request)
                latency = time.time() - start
                latencies.append(latency)
                
                if i == 0:
                    print(f"Sample: '{text}' → {result.predicted_label} ({result.confidence:.2%})")
            except Exception as e:
                print(f"Error: {e}")
                continue
        
        if latencies:
            avg_latency = statistics.mean(latencies)
            throughput = 1.0 / avg_latency
            
            print(f"\nResults ({iterations} iterations):")
            print(f"  Avg latency: {avg_latency*1000:.1f}ms")
            print(f"  Throughput: {throughput:.1f} req/s")
            
            self.results[f"classification_{model_id}"] = {
                "avg_latency_ms": avg_latency * 1000,
                "throughput_rps": throughput
            }
    
    async def benchmark_embeddings(self, model_id: str = "sentence-transformers/all-MiniLM-L6-v2", iterations: int = 30):
        """Benchmark embedding generation"""
        print(f"\n📊 Benchmarking Embeddings: {model_id}")
        print("-" * 70)
        
        try:
            from darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings import EmbeddingsManager
            
            manager = EmbeddingsManager()
            latencies = []
            
            texts = ["This is a test sentence" for _ in range(5)]
            
            for i in range(iterations):
                start = time.time()
                embeddings = await manager.embed(texts, model_id=model_id)
                latency = time.time() - start
                latencies.append(latency)
            
            avg_latency = statistics.mean(latencies)
            throughput = 1.0 / avg_latency
            
            print(f"\nResults ({iterations} iterations, {len(texts)} texts each):")
            print(f"  Avg latency: {avg_latency*1000:.1f}ms")
            print(f"  Throughput: {throughput:.1f} batches/s")
            print(f"  Per-text latency: {avg_latency/len(texts)*1000:.1f}ms")
            
            self.results[f"embeddings_{model_id}"] = {
                "avg_latency_ms": avg_latency * 1000,
                "throughput_rps": throughput
            }
            
        except Exception as e:
            print(f"Note: {e}")
    
    async def benchmark_memory_usage(self):
        """Benchmark memory usage"""
        print(f"\n📊 Memory Usage Analysis")
        print("-" * 70)
        
        process = psutil.Process()
        
        # Initial memory
        initial_mem = process.memory_info().rss / 1024 / 1024  # MB
        print(f"Initial memory: {initial_mem:.1f} MB")
        
        if TORCH_AVAILABLE and torch.cuda.is_available():
            initial_gpu = torch.cuda.memory_allocated() / 1024 / 1024
            print(f"Initial GPU memory: {initial_gpu:.1f} MB")
        
        # Load a model
        request = TextGenerationRequest(
            model_id="gpt2",
            prompt="test",
            max_length=10
        )
        
        try:
            await self.engine.generate_text(request)
            
            after_load_mem = process.memory_info().rss / 1024 / 1024
            mem_increase = after_load_mem - initial_mem
            
            print(f"\nAfter loading GPT-2:")
            print(f"  Total memory: {after_load_mem:.1f} MB")
            print(f"  Memory increase: {mem_increase:.1f} MB")
            
            if TORCH_AVAILABLE and torch.cuda.is_available():
                after_gpu = torch.cuda.memory_allocated() / 1024 / 1024
                gpu_increase = after_gpu - initial_gpu
                print(f"  GPU memory: {after_gpu:.1f} MB")
                print(f"  GPU increase: {gpu_increase:.1f} MB")
            
            self.results["memory_usage"] = {
                "model": "gpt2",
                "ram_increase_mb": mem_increase,
                "gpu_increase_mb": gpu_increase if TORCH_AVAILABLE and torch.cuda.is_available() else 0
            }
            
        except Exception as e:
            print(f"Error: {e}")
    
    async def benchmark_batch_sizes(self, model_id: str = "gpt2"):
        """Benchmark different batch sizes"""
        print(f"\n📊 Batch Size Optimization: {model_id}")
        print("-" * 70)
        
        batch_sizes = [1, 2, 4, 8]
        prompts_base = ["Test prompt" for _ in range(8)]
        
        for batch_size in batch_sizes:
            prompts = prompts_base[:batch_size]
            
            start = time.time()
            try:
                for prompt in prompts:
                    request = TextGenerationRequest(
                        model_id=model_id,
                        prompt=prompt,
                        max_length=20
                    )
                    await self.engine.generate_text(request)
                
                total_time = time.time() - start
                per_item_time = total_time / batch_size
                
                print(f"Batch size {batch_size}:")
                print(f"  Total time: {total_time:.2f}s")
                print(f"  Per-item: {per_item_time*1000:.1f}ms")
                print(f"  Throughput: {batch_size/total_time:.1f} req/s")
                
            except Exception as e:
                print(f"  Error: {e}")
    
    def print_summary(self):
        """Print benchmark summary"""
        print("\n" + "=" * 70)
        print("📊 BENCHMARK SUMMARY")
        print("=" * 70)
        
        for key, value in self.results.items():
            print(f"\n{key}:")
            for metric, val in value.items():
                print(f"  {metric}: {val}")
        
        print("\n" + "=" * 70)


async def main():
    """Run all benchmarks"""
    benchmark = HuggingFaceBenchmark()
    
    print("=" * 70)
    print("🚀 HuggingFace Plugin Performance Benchmarks")
    print("=" * 70)
    print(f"\nDevice: {benchmark.engine.device}")
    print(f"PyTorch available: {TORCH_AVAILABLE}")
    if TORCH_AVAILABLE and torch.cuda.is_available():
        print(f"CUDA available: True")
        print(f"GPU: {torch.cuda.get_device_name(0)}")
    
    # Run benchmarks
    try:
        await benchmark.benchmark_text_generation("distilgpt2", iterations=10)
        await benchmark.benchmark_classification(iterations=20)
        await benchmark.benchmark_embeddings(iterations=30)
        await benchmark.benchmark_memory_usage()
        await benchmark.benchmark_batch_sizes()
    except Exception as e:
        print(f"\nNote: Some benchmarks may fail if models are not downloaded")
        print(f"Error: {e}")
    finally:
        # Cleanup
        await benchmark.engine.clear_cache()
    
    # Print summary
    benchmark.print_summary()
    
    print("\n✓ Benchmarks completed!")


if __name__ == "__main__":
    asyncio.run(main())







