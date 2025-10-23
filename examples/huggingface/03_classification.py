"""
Example 3: Text Classification and Sentiment Analysis

Demonstrates:
- Sentiment analysis
- Zero-shot classification
- Multi-label classification
- Custom classification models
"""

import asyncio
from darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine import InferenceEngine
from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import TextClassificationRequest


async def main():
    """Main example function"""
    engine = InferenceEngine()
    
    print("=" * 70)
    print("Text Classification Examples")
    print("=" * 70)
    
    # Example 1: Sentiment Analysis
    print("\n1. Sentiment Analysis:")
    print("-" * 70)
    request = TextClassificationRequest(
        model_id="distilbert-base-uncased-finetuned-sst-2-english",
        text="This movie was absolutely fantastic! I loved every minute of it."
    )
    
    try:
        result = await engine.classify_text(request)
        print(f"Text: {result.text}")
        print(f"Prediction: {result.predicted_label}")
        print(f"Confidence: {result.confidence:.2%}")
        print(f"All labels: {dict(zip(result.labels, result.scores))}")
    except Exception as e:
        print(f"Note: {e}")
    
    # Example 2: Zero-shot classification
    print("\n2. Zero-shot Classification (Custom Labels):")
    print("-" * 70)
    request = TextClassificationRequest(
        model_id="facebook/bart-large-mnli",
        text="The new quantum computing breakthrough could revolutionize cryptography.",
        labels=["science", "politics", "sports", "entertainment"]
    )
    
    try:
        result = await engine.classify_text(request)
        print(f"Text: {result.text[:50]}...")
        print(f"Predicted: {result.predicted_label}")
        print(f"Confidence: {result.confidence:.2%}")
    except Exception as e:
        print(f"Note: {e}")
    
    # Cleanup
    await engine.clear_cache()
    print("\n✓ Example completed!")


if __name__ == "__main__":
    asyncio.run(main())







