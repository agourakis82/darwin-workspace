"""
Example 8: Question Answering System

Demonstrates:
- Extractive question answering
- Context-based Q&A
- Multiple questions on same context
- Confidence scores
"""

import asyncio
from darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine import InferenceEngine
from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import QuestionAnsweringRequest


async def main():
    """Main example function"""
    engine = InferenceEngine()
    
    print("=" * 70)
    print("Question Answering Examples")
    print("=" * 70)
    
    # Example 1: Basic QA
    print("\n1. Basic Question Answering:")
    print("-" * 70)
    context = """
    Paris is the capital and most populous city of France. With an official 
    estimated population of 2,102,650 residents as of 1 January 2023 in an 
    area of more than 105 km², Paris is the fourth-largest city in the 
    European Union and the 30th most densely populated city in the world.
    """
    
    question = "What is the capital of France?"
    
    request = QuestionAnsweringRequest(
        model_id="distilbert-base-cased-distilled-squad",
        question=question,
        context=context.strip()
    )
    
    try:
        result = await engine.answer_question(request)
        
        print(f"Question: {result.question}")
        print(f"Answer: {result.answer}")
        print(f"Confidence: {result.confidence:.2%}")
        print(f"Position: chars {result.start_position}-{result.end_position}")
        print(f"Time: {result.inference_time:.3f}s")
        
    except Exception as e:
        print(f"Note: {e}")
        print("(This is expected if model is not downloaded)")
    
    # Example 2: Multiple questions on same context
    print("\n2. Multiple Questions:")
    print("-" * 70)
    questions = [
        "What is the population of Paris?",
        "How large is Paris in area?",
        "Where does Paris rank in the EU?"
    ]
    
    for question in questions:
        request = QuestionAnsweringRequest(
            model_id="distilbert-base-cased-distilled-squad",
            question=question,
            context=context.strip()
        )
        
        try:
            result = await engine.answer_question(request)
            print(f"\nQ: {question}")
            print(f"A: {result.answer} (confidence: {result.confidence:.2%})")
        except Exception as e:
            print(f"Note: {e}")
    
    # Example 3: Scientific QA
    print("\n3. Scientific Context Q&A:")
    print("-" * 70)
    scientific_context = """
    CRISPR-Cas9 is a genome editing tool that's creating a buzz in the 
    science world. It is faster, cheaper and more accurate than previous 
    techniques of editing DNA and has a wide range of potential applications.
    CRISPR was adapted from a naturally occurring genome editing system in bacteria.
    The bacteria capture snippets of DNA from invading viruses and use them to 
    create DNA segments known as CRISPR arrays.
    """
    
    questions = [
        "What is CRISPR-Cas9?",
        "Where does CRISPR come from?",
        "What are the advantages of CRISPR?"
    ]
    
    for question in questions:
        request = QuestionAnsweringRequest(
            model_id="distilbert-base-cased-distilled-squad",
            question=question,
            context=scientific_context.strip()
        )
        
        try:
            result = await engine.answer_question(request)
            print(f"\nQ: {question}")
            print(f"A: {result.answer}")
            print(f"   (confidence: {result.confidence:.2%})")
        except Exception as e:
            print(f"Note: {e}")
    
    # Example 4: No answer scenario
    print("\n4. Question Without Answer in Context:")
    print("-" * 70)
    request = QuestionAnsweringRequest(
        model_id="distilbert-base-cased-distilled-squad",
        question="What is the capital of Germany?",
        context=context.strip()  # Context is about Paris/France
    )
    
    try:
        result = await engine.answer_question(request)
        print(f"Q: {request.question}")
        print(f"A: {result.answer}")
        print(f"Confidence: {result.confidence:.2%}")
        print("(Low confidence indicates answer not in context)")
    except Exception as e:
        print(f"Note: {e}")
    
    # Cleanup
    print("\n" + "-" * 70)
    await engine.clear_cache()
    print("✓ Example completed!")


if __name__ == "__main__":
    asyncio.run(main())







