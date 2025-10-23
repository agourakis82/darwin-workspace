"""
Example 5: Ensemble Inference and Consensus

Demonstrates:
- Multi-model debate
- Consensus synthesis
- Disagreement detection
- Uncertainty quantification
"""

import asyncio


async def main():
    """Main example function"""
    print("=" * 70)
    print("Ensemble Inference Examples")
    print("=" * 70)
    
    try:
        from darwin.backend.kec_unified_api.app.plugins.huggingface.services.embeddings import EmbeddingsManager
        from darwin.backend.kec_unified_api.app.plugins.huggingface.services.uncertainty import UncertaintyQuantifier
        from darwin.backend.kec_unified_api.app.plugins.huggingface.services.ensemble import EnsembleEngine
        from darwin.backend.kec_unified_api.app.plugins.huggingface.services.vllm_engine import VLLMEngine
        
        # Initialize services
        embeddings = EmbeddingsManager()
        uncertainty = UncertaintyQuantifier()
        ensemble = EnsembleEngine(embeddings, uncertainty)
        vllm_engine = VLLMEngine()
        
        ensemble.attach_vllm(vllm_engine)
        
        # Example 1: Multi-model debate
        print("\n1. Multi-Model Debate:")
        print("-" * 70)
        models = ["gpt2", "distilgpt2", "EleutherAI/gpt-neo-125M"]
        query = "What are the three laws of robotics?"
        
        opinions = await ensemble.debate(models, query, max_tokens=150)
        
        print(f"Query: {query}\n")
        for i, opinion in enumerate(opinions, 1):
            print(f"Model {i} ({opinion['model_id']}):")
            print(f"  Response: {opinion['response'][:100]}...")
            print(f"  Confidence: {opinion['confidence']:.2f}")
            print(f"  Latency: {opinion['latency_ms']:.0f}ms\n")
        
        # Example 2: Synthesize consensus
        print("\n2. Synthesize Consensus:")
        print("-" * 70)
        consensus, score = await ensemble.synthesize_consensus(opinions)
        
        print(f"Consensus response:")
        print(f"  {consensus[:200]}...")
        print(f"  Consensus score: {score:.2%}")
        
        # Example 3: Detect disagreements
        print("\n3. Detect Disagreements:")
        print("-" * 70)
        disagreements = await ensemble.detect_disagreements(opinions)
        
        if disagreements:
            print(f"Found {len(disagreements)} disagreements:")
            for d in disagreements:
                print(f"  • {d}")
        else:
            print("No significant disagreements detected")
        
        # Example 4: Uncertainty quantification
        print("\n4. Uncertainty Quantification:")
        print("-" * 70)
        uncertainty_metrics = await uncertainty.quantify(opinions)
        
        print(f"Mean confidence: {uncertainty_metrics['mean_confidence']:.2%}")
        print(f"Std deviation: {uncertainty_metrics['std_confidence']:.3f}")
        print(f"Uncertainty level: {uncertainty_metrics['uncertainty_level']}")
        print(f"Reliable: {uncertainty_metrics['reliable']}")
        
        # Cleanup
        await vllm_engine.shutdown()
        print("\n✓ Example completed!")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Install required: pip install vllm sentence-transformers")


if __name__ == "__main__":
    asyncio.run(main())







