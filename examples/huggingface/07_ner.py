"""
Example 7: Named Entity Recognition (NER)

Demonstrates:
- Extracting named entities from text
- Different NER models
- Entity types (PER, ORG, LOC, MISC)
- Confidence scores
"""

import asyncio
from darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine import InferenceEngine
from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import NamedEntityRecognitionRequest


async def main():
    """Main example function"""
    engine = InferenceEngine()
    
    print("=" * 70)
    print("Named Entity Recognition Examples")
    print("=" * 70)
    
    # Example 1: Extract entities from news text
    print("\n1. News Article NER:")
    print("-" * 70)
    text = """
    Apple Inc. announced that CEO Tim Cook will visit Paris next month 
    to meet with French President Emmanuel Macron. The meeting will take 
    place at the Élysée Palace in France's capital.
    """
    
    request = NamedEntityRecognitionRequest(
        model_id="dslim/bert-base-NER",
        text=text.strip()
    )
    
    try:
        result = await engine.extract_entities(request)
        
        print(f"Text: {result.text[:100]}...")
        print(f"\nEntities found: {len(result.entities)}")
        print(f"Inference time: {result.inference_time:.3f}s\n")
        
        # Group by entity type
        entities_by_type = {}
        for entity in result.entities:
            entity_type = entity['label']
            if entity_type not in entities_by_type:
                entities_by_type[entity_type] = []
            entities_by_type[entity_type].append(entity['text'])
        
        for entity_type, entities in sorted(entities_by_type.items()):
            print(f"{entity_type}:")
            for entity in entities:
                print(f"  • {entity}")
        
    except Exception as e:
        print(f"Note: {e}")
        print("(This is expected if model is not downloaded)")
    
    # Example 2: Scientific text NER
    print("\n2. Scientific Text NER:")
    print("-" * 70)
    scientific_text = """
    The CRISPR-Cas9 system developed at MIT has revolutionized gene editing.
    Dr. Jennifer Doudna and Dr. Emmanuelle Charpentier received the Nobel Prize 
    in Chemistry for this breakthrough discovery.
    """
    
    request = NamedEntityRecognitionRequest(
        model_id="dslim/bert-base-NER",
        text=scientific_text.strip()
    )
    
    try:
        result = await engine.extract_entities(request)
        
        print("Extracted entities:")
        for entity in result.entities:
            print(f"  • {entity['text']:30} → {entity['label']:10} (confidence: {entity['score']:.2%})")
        
    except Exception as e:
        print(f"Note: {e}")
    
    # Example 3: Multiple texts processing
    print("\n3. Batch NER Processing:")
    print("-" * 70)
    texts = [
        "Microsoft was founded by Bill Gates in Seattle.",
        "Google's headquarters are in Mountain View, California.",
        "Tesla CEO Elon Musk announced new factory in Berlin."
    ]
    
    for i, text in enumerate(texts, 1):
        request = NamedEntityRecognitionRequest(
            model_id="dslim/bert-base-NER",
            text=text
        )
        
        try:
            result = await engine.extract_entities(request)
            print(f"\n{i}. {text}")
            print(f"   Entities: {', '.join([e['text'] for e in result.entities])}")
        except Exception as e:
            print(f"   Note: {e}")
    
    # Cleanup
    print("\n" + "-" * 70)
    await engine.clear_cache()
    print("✓ Example completed!")


if __name__ == "__main__":
    asyncio.run(main())







