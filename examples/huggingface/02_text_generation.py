"""
Example 2: Text Generation

This example demonstrates:
- Generating text with GPT models
- Controlling generation parameters (temperature, top_p, top_k)
- Different generation strategies
- Prompt engineering
"""

import asyncio
from darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine import InferenceEngine
from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import TextGenerationRequest


async def main():
    """Main example function"""
    engine = InferenceEngine()
    
    print("=" * 70)
    print("Text Generation Examples")
    print("=" * 70)
    
    # Example 1: Basic text generation
    print("\n1. Basic Text Generation:")
    print("-" * 70)
    request = TextGenerationRequest(
        model_id="gpt2",
        prompt="Once upon a time in a distant galaxy",
        max_length=100,
        temperature=0.7
    )
    
    try:
        result = await engine.generate_text(request)
        print(f"Prompt: {result.prompt}")
        print(f"Generated: {result.generated_text}")
        print(f"Time: {result.inference_time:.2f}s")
    except Exception as e:
        print(f"Note: {e}")
        print("(This is expected if model is not downloaded locally)")
    
    # Example 2: Creative generation (high temperature)
    print("\n2. Creative Generation (temperature=1.5):")
    print("-" * 70)
    request = TextGenerationRequest(
        model_id="gpt2",
        prompt="The future of artificial intelligence is",
        max_length=80,
        temperature=1.5,  # More random/creative
        top_p=0.95
    )
    
    try:
        result = await engine.generate_text(request)
        print(f"Generated: {result.generated_text}")
    except Exception as e:
        print(f"Note: {e}")
    
    # Example 3: Deterministic generation (temperature=0)
    print("\n3. Deterministic Generation (temperature=0.1):")
    print("-" * 70)
    request = TextGenerationRequest(
        model_id="distilgpt2",
        prompt="The capital of France is",
        max_length=50,
        temperature=0.1,  # Almost deterministic
        do_sample=False
    )
    
    try:
        result = await engine.generate_text(request)
        print(f"Generated: {result.generated_text}")
    except Exception as e:
        print(f"Note: {e}")
    
    # Example 4: Multiple sequences
    print("\n4. Generate Multiple Sequences:")
    print("-" * 70)
    request = TextGenerationRequest(
        model_id="gpt2",
        prompt="In conclusion,",
        max_length=60,
        num_return_sequences=3
    )
    
    try:
        result = await engine.generate_text(request)
        print(f"Generated sequences:")
        print(f"  {result.generated_text}")
    except Exception as e:
        print(f"Note: {e}")
    
    # Example 5: Check loaded models
    print("\n5. Currently Loaded Models:")
    print("-" * 70)
    loaded = await engine.get_loaded_models()
    print(f"Loaded: {len(loaded)} models")
    for model in loaded:
        print(f"  • {model}")
    
    # Cleanup
    print("\n6. Cleanup - Unloading models:")
    print("-" * 70)
    await engine.clear_cache()
    print("✓ Cache cleared")
    
    print("\n" + "=" * 70)
    print("Example completed!")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())







