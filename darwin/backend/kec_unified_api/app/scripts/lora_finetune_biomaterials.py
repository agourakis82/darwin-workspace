"""LoRA Fine-Tuning for DARWIN Biomaterials Model

🔥 TRUE FINE-TUNING WITH UNSLOTH + LoRA
Fine-tune Llama 3.1 8B for biomaterials expertise using LoRA adapters.

Features:
- 4-bit quantization (QLoRA) for memory efficiency
- Gradient checkpointing
- Flash Attention 2 for speed
- Automatic mixed precision (AMP)
- Export to GGUF for Ollama

Requirements:
- CUDA GPU (20GB VRAM sufficient)
- Unsloth installed
- Training dataset in JSONL format
"""

import os
import sys
import json
import torch
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from kec_unified_api.app.core.logging import get_logger

logger = get_logger("darwin.lora_finetune")

# Unsloth imports
try:
    from unsloth import FastLanguageModel
    from unsloth import is_bfloat16_supported
    from datasets import load_dataset
    from trl import SFTTrainer
    from transformers import TrainingArguments
    UNSLOTH_AVAILABLE = True
except ImportError as e:
    logger.error(f"Unsloth not available: {e}")
    UNSLOTH_AVAILABLE = False


class DARWINLoRAFineTuner:
    """
    🔥 DARWIN LoRA FINE-TUNER

    True fine-tuning with LoRA adapters for specialized domain expertise.
    """

    def __init__(
        self,
        base_model: str = "unsloth/llama-3.1-8b-bnb-4bit",
        max_seq_length: int = 2048,
        dtype: Any = None,
        load_in_4bit: bool = True
    ):
        self.base_model = base_model
        self.max_seq_length = max_seq_length
        self.dtype = dtype
        self.load_in_4bit = load_in_4bit

        self.model = None
        self.tokenizer = None

        logger.info(f"🔥 DARWINLoRAFineTuner initialized")
        logger.info(f"  - Base model: {base_model}")
        logger.info(f"  - Max seq length: {max_seq_length}")
        logger.info(f"  - 4-bit quantization: {load_in_4bit}")

    def load_base_model(self):
        """Load base model with Unsloth optimizations."""
        try:
            logger.info("📦 Loading base model with Unsloth...")

            self.model, self.tokenizer = FastLanguageModel.from_pretrained(
                model_name=self.base_model,
                max_seq_length=self.max_seq_length,
                dtype=self.dtype,
                load_in_4bit=self.load_in_4bit,
            )

            logger.info("✅ Base model loaded successfully")

            # Model info
            if torch.cuda.is_available():
                model_memory = torch.cuda.max_memory_allocated() / 1024**3
                logger.info(f"📊 Model memory: {model_memory:.2f} GB")

        except Exception as e:
            logger.error(f"Failed to load base model: {e}")
            raise

    def add_lora_adapters(
        self,
        r: int = 16,
        lora_alpha: int = 16,
        lora_dropout: float = 0.0,
        target_modules: List[str] = ["q_proj", "k_proj", "v_proj", "o_proj",
                                      "gate_proj", "up_proj", "down_proj"]
    ):
        """Add LoRA adapters to model."""
        try:
            logger.info("🔧 Adding LoRA adapters...")
            logger.info(f"  - r: {r}")
            logger.info(f"  - alpha: {lora_alpha}")
            logger.info(f"  - dropout: {lora_dropout}")
            logger.info(f"  - target modules: {len(target_modules)}")

            self.model = FastLanguageModel.get_peft_model(
                self.model,
                r=r,
                target_modules=target_modules,
                lora_alpha=lora_alpha,
                lora_dropout=lora_dropout,
                bias="none",
                use_gradient_checkpointing="unsloth",
                random_state=3407,
                use_rslora=False,
                loftq_config=None,
            )

            # Count trainable parameters
            trainable_params = sum(p.numel() for p in self.model.parameters() if p.requires_grad)
            total_params = sum(p.numel() for p in self.model.parameters())
            trainable_pct = 100 * trainable_params / total_params

            logger.info(f"✅ LoRA adapters added")
            logger.info(f"📊 Trainable params: {trainable_params:,} ({trainable_pct:.2f}%)")
            logger.info(f"📊 Total params: {total_params:,}")

        except Exception as e:
            logger.error(f"Failed to add LoRA adapters: {e}")
            raise

    def prepare_dataset(self, dataset_path: Path) -> Any:
        """Prepare training dataset."""
        try:
            logger.info(f"📂 Loading dataset: {dataset_path}")

            # Load JSONL dataset
            dataset = load_dataset("json", data_files=str(dataset_path), split="train")

            logger.info(f"✅ Dataset loaded: {len(dataset)} examples")

            # Format dataset for training
            def formatting_prompts_func(examples):
                """Format examples for instruction fine-tuning."""
                texts = []
                for input_text, output_text in zip(examples["input"], examples["output"]):
                    text = f"""Below is an instruction that describes a task. Write a response that appropriately completes the request.

### Instruction:
{input_text}

### Response:
{output_text}"""
                    texts.append(text)
                return {"text": texts}

            dataset = dataset.map(
                formatting_prompts_func,
                batched=True,
            )

            return dataset

        except Exception as e:
            logger.error(f"Failed to prepare dataset: {e}")
            raise

    def train(
        self,
        dataset: Any,
        output_dir: str = "./darwin-biomaterials-lora",
        num_train_epochs: int = 3,
        per_device_train_batch_size: int = 2,
        gradient_accumulation_steps: int = 4,
        learning_rate: float = 2e-4,
        warmup_steps: int = 5,
        logging_steps: int = 10,
        save_steps: int = 100
    ):
        """Train model with LoRA adapters."""
        try:
            logger.info("🔥 Starting LoRA fine-tuning...")
            logger.info(f"  - Output dir: {output_dir}")
            logger.info(f"  - Epochs: {num_train_epochs}")
            logger.info(f"  - Batch size: {per_device_train_batch_size}")
            logger.info(f"  - Gradient accumulation: {gradient_accumulation_steps}")
            logger.info(f"  - Learning rate: {learning_rate}")

            trainer = SFTTrainer(
                model=self.model,
                tokenizer=self.tokenizer,
                train_dataset=dataset,
                dataset_text_field="text",
                max_seq_length=self.max_seq_length,
                dataset_num_proc=2,
                packing=False,
                args=TrainingArguments(
                    per_device_train_batch_size=per_device_train_batch_size,
                    gradient_accumulation_steps=gradient_accumulation_steps,
                    warmup_steps=warmup_steps,
                    num_train_epochs=num_train_epochs,
                    learning_rate=learning_rate,
                    fp16=not is_bfloat16_supported(),
                    bf16=is_bfloat16_supported(),
                    logging_steps=logging_steps,
                    optim="adamw_8bit",
                    weight_decay=0.01,
                    lr_scheduler_type="linear",
                    seed=3407,
                    output_dir=output_dir,
                    save_steps=save_steps,
                    save_total_limit=3,
                ),
            )

            # Train
            logger.info("🏋️ Training started...")
            trainer_stats = trainer.train()

            logger.info("✅ Training complete!")
            logger.info(f"📊 Training loss: {trainer_stats.training_loss:.4f}")

            return trainer_stats

        except Exception as e:
            logger.error(f"Training failed: {e}")
            raise

    def save_model(self, output_dir: str, save_method: str = "merged_16bit"):
        """Save fine-tuned model."""
        try:
            logger.info(f"💾 Saving model to {output_dir}...")

            if save_method == "merged_16bit":
                # Save merged model (base + LoRA)
                self.model.save_pretrained_merged(
                    output_dir,
                    self.tokenizer,
                    save_method="merged_16bit"
                )
                logger.info("✅ Saved merged 16-bit model")

            elif save_method == "lora":
                # Save only LoRA adapters (small size)
                self.model.save_pretrained(output_dir)
                self.tokenizer.save_pretrained(output_dir)
                logger.info("✅ Saved LoRA adapters only")

            elif save_method == "gguf":
                # Save as GGUF for Ollama
                self.model.save_pretrained_gguf(
                    output_dir,
                    self.tokenizer,
                    quantization_method="q4_k_m"  # 4-bit quantization
                )
                logger.info("✅ Saved as GGUF (Ollama-compatible)")

        except Exception as e:
            logger.error(f"Failed to save model: {e}")
            raise

    def export_to_ollama(self, gguf_path: Path, model_name: str):
        """Export GGUF model to Ollama."""
        try:
            logger.info(f"📤 Exporting to Ollama: {model_name}")

            # Create Modelfile
            modelfile_content = f"""FROM {gguf_path}

PARAMETER temperature 0.6
PARAMETER top_p 0.9
PARAMETER top_k 40
PARAMETER num_ctx 8192

SYSTEM \"\"\"You are a biomaterials expert specialized in scaffold design and KEC metrics analysis.\"\"\"
"""

            modelfile_path = gguf_path.parent / "Modelfile"
            with open(modelfile_path, 'w') as f:
                f.write(modelfile_content)

            # Create model in Ollama
            import subprocess
            result = subprocess.run(
                ["ollama", "create", model_name, "-f", str(modelfile_path)],
                capture_output=True,
                text=True
            )

            if result.returncode == 0:
                logger.info(f"✅ Model exported to Ollama: {model_name}")
            else:
                logger.error(f"Failed to export to Ollama: {result.stderr}")

        except Exception as e:
            logger.error(f"Export to Ollama failed: {e}")


async def main():
    """Main fine-tuning pipeline."""
    logger.info("🔥 DARWIN Biomaterials LoRA Fine-Tuning")
    logger.info("="*60)

    if not UNSLOTH_AVAILABLE:
        logger.error("Unsloth not available. Run: ./scripts/setup_unsloth.sh")
        return

    # Paths
    project_root = Path(__file__).parent.parent.parent.parent.parent.parent
    dataset_path = project_root / "darwin/data/data/training_templates/biomaterials_dataset_template.json"
    output_dir = project_root / "darwin/models/darwin-biomaterials-lora"

    # Convert JSON template to JSONL
    logger.info("📋 Preparing training data...")
    with open(dataset_path, 'r') as f:
        template = json.load(f)

    # Extract examples to JSONL
    jsonl_path = output_dir / "training_data.jsonl"
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(jsonl_path, 'w') as f:
        for category in template.get("categories", []):
            for example in category.get("examples", []):
                json_line = {
                    "input": example["input"],
                    "output": example["output"]
                }
                f.write(json.dumps(json_line) + '\n')

    logger.info(f"✅ Training data saved to {jsonl_path}")

    # Initialize fine-tuner
    fine_tuner = DARWINLoRAFineTuner()

    # Load base model
    fine_tuner.load_base_model()

    # Add LoRA adapters
    fine_tuner.add_lora_adapters(r=16, lora_alpha=16)

    # Prepare dataset
    dataset = fine_tuner.prepare_dataset(jsonl_path)

    # Train
    trainer_stats = fine_tuner.train(
        dataset,
        output_dir=str(output_dir),
        num_train_epochs=3,
        per_device_train_batch_size=2,
        learning_rate=2e-4
    )

    # Save models
    fine_tuner.save_model(str(output_dir / "lora_adapters"), save_method="lora")
    fine_tuner.save_model(str(output_dir / "gguf"), save_method="gguf")

    # Export to Ollama
    gguf_file = list((output_dir / "gguf").glob("*.gguf"))[0]
    fine_tuner.export_to_ollama(gguf_file, "darwin-biomaterials-lora-ft")

    logger.info("🎉 Fine-tuning pipeline complete!")
    logger.info(f"📊 Final training loss: {trainer_stats.training_loss:.4f}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
