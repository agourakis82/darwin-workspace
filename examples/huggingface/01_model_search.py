"""
Example 1: Model Search and Discovery

This example demonstrates how to:
- Search for models on HuggingFace Hub
- Filter by task, framework, and language
- Get detailed model information
- Explore popular and trending models
"""

import asyncio
import httpx
from darwin.backend.kec_unified_api.app.plugins.huggingface.services.model_search import ModelSearchService
from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import (
    ModelSearchRequest, ModelTask, ModelFramework
)


async def main():
    """Main example function"""
    service = ModelSearchService()
    
    print("=" * 70)
    print("HuggingFace Model Search Examples")
    print("=" * 70)
    
    # Example 1: Basic search
    print("\n1. Basic Search for 'gpt' models:")
    print("-" * 70)
    request = ModelSearchRequest(query="gpt", limit=5)
    result = await service.search_models(request)
    
    print(f"Found {result.total_count} models:")
    for model in result.models[:3]:
        print(f"  • {model.model_id}")
        print(f"    Downloads: {model.downloads:,}")
        print(f"    Likes: {model.likes}")
    
    # Example 2: Search with task filter
    print("\n2. Search for Text Generation models:")
    print("-" * 70)
    request = ModelSearchRequest(
        query="",
        task=ModelTask.TEXT_GENERATION,
        limit=5
    )
    result = await service.search_models(request)
    
    print(f"Found {result.total_count} text generation models:")
    for model in result.models[:3]:
        print(f"  • {model.model_id} (by {model.author})")
    
    # Example 3: Search with framework filter
    print("\n3. Search for PyTorch models:")
    print("-" * 70)
    request = ModelSearchRequest(
        query="bert",
        framework=ModelFramework.PYTORCH,
        limit=5
    )
    result = await service.search_models(request)
    
    print(f"Found {result.total_count} PyTorch BERT models:")
    for model in result.models[:3]:
        print(f"  • {model.model_id}")
    
    # Example 4: Get detailed model info
    print("\n4. Get Detailed Info for 'gpt2':")
    print("-" * 70)
    model_info = await service.get_model_info("gpt2")
    
    if model_info:
        print(f"Model ID: {model_info.model_id}")
        print(f"Author: {model_info.author}")
        print(f"Downloads: {model_info.downloads:,}")
        print(f"Likes: {model_info.likes:,}")
        print(f"Task: {model_info.task}")
        print(f"Tags: {', '.join(model_info.tags[:5])}")
    
    # Example 5: Get popular models
    print("\n5. Popular Text Generation Models:")
    print("-" * 70)
    popular = await service.get_popular_models("text_generation")
    
    print(f"Top {popular.total_count} popular models:")
    for model in popular.models[:5]:
        print(f"  • {model.model_id}")
    
    # Example 6: Get trending models
    print("\n6. Trending Models (Most Downloads):")
    print("-" * 70)
    trending = await service.get_trending_models(limit=5)
    
    for i, model in enumerate(trending, 1):
        print(f"  {i}. {model.model_id}")
        print(f"     Downloads: {model.downloads:,}")
    
    # Example 7: Search by author
    print("\n7. Models by OpenAI:")
    print("-" * 70)
    openai_models = await service.get_models_by_author("openai", limit=5)
    
    for model in openai_models:
        print(f"  • {model.model_id}")
    
    print("\n" + "=" * 70)
    print("Example completed successfully!")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())







