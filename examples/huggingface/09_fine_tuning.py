"""
Example 9: Model Fine-Tuning with LoRA

Demonstrates:
- Setting up fine-tuning jobs
- LoRA/QLoRA configuration
- Training progress tracking
- Job management
"""

import asyncio
from darwin.backend.kec_unified_api.app.plugins.huggingface.services.fine_tuner import FineTuner


async def main():
    """Main example function"""
    print("=" * 70)
    print("Model Fine-Tuning Examples")
    print("=" * 70)
    
    try:
        tuner = FineTuner(gpu_id=0)
        
        # Example 1: Start a fine-tuning job
        print("\n1. Start LoRA Fine-Tuning Job:")
        print("-" * 70)
        
        config = {
            "base_model": "gpt2",
            "dataset": "wikitext-2-raw-v1",
            "num_epochs": 3,
            "learning_rate": 2e-4,
            "lora_rank": 8,
            "lora_alpha": 16,
            "batch_size": 4,
            "output_dir": "/tmp/fine-tuned-gpt2"
        }
        
        print("Configuration:")
        for key, value in config.items():
            print(f"  {key}: {value}")
        
        job = await tuner.start_training(config)
        
        print(f"\n✓ Job started: {job.job_id}")
        print(f"  Status: {job.status}")
        print(f"  Total epochs: {job.total_epochs}")
        
        # Example 2: Monitor progress
        print("\n2. Monitor Training Progress:")
        print("-" * 70)
        
        # Wait a bit for training to start
        await asyncio.sleep(2)
        
        status = await tuner.get_status(job.job_id)
        print(f"Job ID: {status.job_id}")
        print(f"Status: {status.status}")
        print(f"Progress: {status.progress:.1f}%")
        print(f"Current epoch: {status.current_epoch}/{status.total_epochs}")
        
        # Example 3: List all jobs
        print("\n3. List All Jobs:")
        print("-" * 70)
        
        jobs = await tuner.list_jobs()
        print(f"Total jobs: {jobs['total']}")
        
        for job_info in jobs['jobs']:
            print(f"\n  Job: {job_info['job_id']}")
            print(f"    Status: {job_info['status']}")
            print(f"    Progress: {job_info['progress']:.1f}%")
            print(f"    Model: {job_info['base_model']}")
            print(f"    Dataset: {job_info['dataset']}")
        
        # Example 4: Stop a job (if needed)
        print("\n4. Stop Training Job:")
        print("-" * 70)
        
        # Wait a bit more
        await asyncio.sleep(1)
        
        # Stop the job
        stopped_job = await tuner.stop_training(job.job_id)
        print(f"✓ Job {stopped_job.job_id} stopped")
        print(f"  Final status: {stopped_job.status}")
        
        # Example 5: Production fine-tuning config
        print("\n5. Production Fine-Tuning Configuration:")
        print("-" * 70)
        
        production_config = {
            "base_model": "meta-llama/Llama-2-7b-hf",
            "dataset": "timdettmers/openassistant-guanaco",
            "num_epochs": 5,
            "learning_rate": 1e-4,
            "lora_rank": 16,
            "lora_alpha": 32,
            "batch_size": 1,  # Large model, small batch
            "gradient_accumulation_steps": 16,
            "output_dir": "/mnt/f/ml-models/fine-tuned/llama-2-custom"
        }
        
        print("Production configuration for Llama-2:")
        for key, value in production_config.items():
            print(f"  {key}: {value}")
        
        print("\nNote: This configuration is for production use with sufficient GPU memory")
        
        # Cleanup
        print("\n" + "-" * 70)
        await tuner.shutdown()
        print("✓ Fine-tuner shut down, all jobs cancelled")
        
    except RuntimeError as e:
        print(f"Note: {e}")
        print("\nFine-tuning requires:")
        print("  pip install transformers peft datasets accelerate")
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n" + "=" * 70)
    print("Example completed!")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())







