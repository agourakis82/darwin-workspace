"""
Example 10: Fast Inference with vLLM

Demonstrates:
- vLLM initialization
- Fast text generation
- Batch inference
- Chat completion
- Performance comparison
"""

import asyncio
import time


async def main():
    """Main example function"""
    print("=" * 70)
    print("vLLM Fast Inference Examples")
    print("=" * 70)
    
    try:
        from darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine import VLLMEngine
        
        engine = VLLMEngine(gpu_id=0)
        
        print(f"\n✓ vLLM Engine initialized")
        print(f"  Device: {engine.device}")
        
        # Example 1: Basic text generation
        print("\n1. Fast Text Generation:")
        print("-" * 70)
        
        prompt = "The future of artificial intelligence is"
        
        start = time.time()
        result = await engine.generate(
            model_id="gpt2",
            prompt=prompt,
            max_tokens=100,
            temperature=0.7
        )
        elapsed = time.time() - start
        
        print(f"Prompt: {prompt}")
        print(f"Generated: {result.text[:200]}...")
        print(f"Tokens: {result.tokens_used}")
        print(f"Latency: {result.latency_ms:.0f}ms (total: {elapsed:.2f}s)")
        print(f"Throughput: {result.tokens_used / elapsed:.1f} tokens/s")
        
        # Example 2: Batch generation
        print("\n2. Batch Generation:")
        print("-" * 70)
        
        prompts = [
            "Once upon a time",
            "In a galaxy far away",
            "The secret to success is"
        ]
        
        start = time.time()
        results = await engine.batch_generate(
            model_id="distilgpt2",
            prompts=prompts,
            max_tokens=50
        )
        elapsed = time.time() - start
        
        total_tokens = sum(r.tokens_used for r in results)
        print(f"Generated {len(results)} responses")
        print(f"Total tokens: {total_tokens}")
        print(f"Total time: {elapsed:.2f}s")
        print(f"Average latency: {elapsed/len(results)*1000:.0f}ms per prompt")
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. {prompts[i-1][:30]}...")
            print(f"   → {result.text[:60]}...")
        
        # Example 3: Chat completion
        print("\n3. Chat Completion:")
        print("-" * 70)
        
        messages = [
            {"role": "system", "content": "You are a helpful AI assistant"},
            {"role": "user", "content": "What are the three laws of robotics?"},
            {"role": "assistant", "content": "The three laws are:"},
        ]
        
        result = await engine.chat(
            model_id="gpt2",
            messages=messages,
            max_tokens=150
        )
        
        print("Chat response:")
        print(result.text[:300])
        
        # Example 4: Temperature comparison
        print("\n4. Temperature Comparison:")
        print("-" * 70)
        
        prompt = "The meaning of life is"
        temperatures = [0.1, 0.7, 1.5]
        
        for temp in temperatures:
            result = await engine.generate(
                model_id="gpt2",
                prompt=prompt,
                max_tokens=50,
                temperature=temp
            )
            print(f"\nTemperature {temp}:")
            print(f"  {result.text[:100]}...")
        
        # Cleanup
        print("\n" + "-" * 70)
        await engine.shutdown()
        print("✓ vLLM engine shut down")
        
    except ImportError:
        print("\nvLLM not available. Install with:")
        print("  pip install vllm")
        print("\nNote: vLLM requires:")
        print("  - CUDA-compatible GPU")
        print("  - Linux OS")
        print("  - Python 3.8-3.11")
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n" + "=" * 70)
    print("Example completed!")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())







