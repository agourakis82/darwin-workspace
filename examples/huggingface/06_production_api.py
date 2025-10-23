"""
Example 6: Production API Client

Demonstrates:
- Using HuggingFace plugin via REST API
- Error handling
- Async requests
- Production patterns
"""

import asyncio
import httpx


BASE_URL = "http://localhost:8091/api/v1/plugins/huggingface"


async def main():
    """Main example function"""
    print("=" * 70)
    print("Production API Client Examples")
    print("=" * 70)
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        
        # Example 1: Health check
        print("\n1. Plugin Health Check:")
        print("-" * 70)
        try:
            response = await client.get(f"{BASE_URL}/health")
            if response.status_code == 200:
                data = response.json()
                print(f"Status: {data['status']}")
                print(f"Version: {data['version']}")
                print(f"Services: {', '.join(data['services'].keys())}")
        except Exception as e:
            print(f"Note: Backend not running - {e}")
        
        # Example 2: Search models
        print("\n2. Search Models:")
        print("-" * 70)
        try:
            response = await client.post(
                f"{BASE_URL}/models/search",
                params={"query": "sentiment", "limit": 3}
            )
            if response.status_code == 200:
                data = response.json()
                print(f"Found {data['total_count']} models:")
                for model in data['models']:
                    print(f"  • {model['model_id']}")
        except Exception as e:
            print(f"Note: {e}")
        
        # Example 3: Text generation
        print("\n3. Generate Text:")
        print("-" * 70)
        try:
            response = await client.post(
                f"{BASE_URL}/inference/text-generation",
                params={
                    "model_id": "gpt2",
                    "prompt": "The future of AI is",
                    "max_length": 50,
                    "temperature": 0.7
                }
            )
            if response.status_code == 200:
                data = response.json()
                print(f"Generated: {data['generated_text']}")
                print(f"Time: {data['inference_time']:.2f}s")
        except Exception as e:
            print(f"Note: {e}")
        
        # Example 4: Classification
        print("\n4. Classify Text:")
        print("-" * 70)
        try:
            response = await client.post(
                f"{BASE_URL}/inference/text-classification",
                params={
                    "model_id": "distilbert-base-uncased-finetuned-sst-2-english",
                    "text": "This is amazing!"
                }
            )
            if response.status_code == 200:
                data = response.json()
                print(f"Label: {data['predicted_label']}")
                print(f"Confidence: {data['confidence']:.2%}")
        except Exception as e:
            print(f"Note: {e}")
        
        # Example 5: Check loaded models
        print("\n5. Loaded Models:")
        print("-" * 70)
        try:
            response = await client.get(f"{BASE_URL}/inference/loaded-models")
            if response.status_code == 200:
                data = response.json()
                print(f"Currently loaded: {len(data['loaded_models'])} models")
                for model in data['loaded_models']:
                    print(f"  • {model}")
        except Exception as e:
            print(f"Note: {e}")
    
    print("\n" + "=" * 70)
    print("Example completed!")
    print("To run backend: cd darwin && python -m backend.kec_unified_api.app.main")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())







