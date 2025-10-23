"""Ollama Fine-Tuning Script - Local Model Training

🔥 OLLAMA FINE-TUNING SYSTEM
Script para fine-tuning de modelos locais Ollama usando datasets DARWIN

Processo:
1. Carregar training templates (biomaterials, medical, etc)
2. Converter para formato Ollama training
3. Criar enhanced modelfiles com exemplos
4. Rebuild modelos com conhecimento especializado

Note: Ollama não tem fine-tuning nativo ainda, então usamos
enhanced prompting com muitos exemplos no modelfile.
"""

import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from kec_unified_api.app.services.ollama_client import OllamaClient, OllamaModel
from kec_unified_api.app.core.logging import get_logger

logger = get_logger("darwin.ollama_fine_tuning")


class OllamaFineTuner:
    """
    🔥 OLLAMA FINE-TUNER

    Sistema para "fine-tuning" de modelos Ollama locais usando
    enhanced prompting com training examples.
    """

    def __init__(self, data_path: Path, modelfiles_path: Path):
        self.data_path = data_path
        self.modelfiles_path = modelfiles_path
        self.ollama_client: OllamaClient = None

        logger.info(f"🔥 OllamaFineTuner initialized")
        logger.info(f"  - Data path: {data_path}")
        logger.info(f"  - Modelfiles path: {modelfiles_path}")

    async def initialize(self):
        """Inicializa fine-tuner."""
        self.ollama_client = OllamaClient()
        await self.ollama_client.initialize()
        logger.info("✅ OllamaFineTuner ready")

    def load_training_template(self, template_name: str) -> Dict[str, Any]:
        """Carrega training template JSON."""
        try:
            template_file = self.data_path / f"{template_name}_dataset_template.json"

            if not template_file.exists():
                logger.error(f"Template not found: {template_file}")
                return {}

            with open(template_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            logger.info(f"✅ Loaded template: {template_name}")
            logger.info(f"  - Total categories: {len(data.get('categories', []))}")

            return data

        except Exception as e:
            logger.error(f"Error loading template {template_name}: {e}")
            return {}

    def extract_training_examples(self, template_data: Dict[str, Any]) -> List[Dict[str, str]]:
        """Extrai exemplos de treinamento do template."""
        examples = []

        categories = template_data.get("categories", [])
        for category in categories:
            category_name = category.get("category", "Unknown")
            category_examples = category.get("examples", [])

            for example in category_examples:
                examples.append({
                    "input": example.get("input", ""),
                    "output": example.get("output", ""),
                    "category": category_name
                })

        logger.info(f"  - Extracted {len(examples)} training examples")
        return examples

    def create_enhanced_modelfile(
        self,
        base_modelfile: Path,
        training_examples: List[Dict[str, str]],
        output_modelfile: Path,
        max_examples: int = 10
    ) -> bool:
        """
        Cria modelfile enhanced com training examples.

        Esta é a técnica de "fine-tuning" do Ollama - adicionar
        muitos exemplos MESSAGE no modelfile para o modelo aprender.
        """
        try:
            logger.info(f"🔨 Creating enhanced modelfile: {output_modelfile.name}")

            # Read base modelfile
            with open(base_modelfile, 'r', encoding='utf-8') as f:
                base_content = f.read()

            # Extract system prompt and parameters
            lines = base_content.split('\n')
            enhanced_lines = []
            in_system = False
            system_lines = []

            for line in lines:
                if line.startswith('MESSAGE'):
                    # Skip existing MESSAGE lines (will add new ones)
                    continue
                elif line.startswith('SYSTEM'):
                    in_system = True
                    enhanced_lines.append(line)
                elif in_system and (line.startswith('"""') or line.startswith("'''")):
                    enhanced_lines.append(line)
                    if '"""' in line[3:] or "'''" in line[3:]:
                        in_system = False
                else:
                    enhanced_lines.append(line)

            # Add training examples as MESSAGE pairs
            enhanced_lines.append("\n# Training Examples")

            selected_examples = training_examples[:max_examples]
            for i, example in enumerate(selected_examples):
                enhanced_lines.append(f"\n# Example {i+1}: {example.get('category', 'Unknown')}")
                enhanced_lines.append(f'MESSAGE user "{example["input"]}"')

                # Escape quotes in output
                output_escaped = example["output"].replace('"', '\\"')
                enhanced_lines.append(f'MESSAGE assistant "{output_escaped}"')

            # Write enhanced modelfile
            enhanced_content = '\n'.join(enhanced_lines)

            with open(output_modelfile, 'w', encoding='utf-8') as f:
                f.write(enhanced_content)

            logger.info(f"✅ Enhanced modelfile created with {len(selected_examples)} examples")
            return True

        except Exception as e:
            logger.error(f"Error creating enhanced modelfile: {e}")
            return False

    async def fine_tune_model(
        self,
        model_name: str,
        template_name: str,
        max_examples: int = 10
    ) -> bool:
        """
        Fine-tune modelo Ollama com training template.

        Process:
        1. Load training template
        2. Extract training examples
        3. Create enhanced modelfile with examples
        4. Recreate model with enhanced modelfile
        """
        try:
            logger.info(f"🔥 Fine-tuning model: {model_name}")

            # Load template
            template_data = self.load_training_template(template_name)
            if not template_data:
                return False

            # Extract examples
            training_examples = self.extract_training_examples(template_data)
            if not training_examples:
                logger.error("No training examples found")
                return False

            # Create enhanced modelfile
            base_modelfile = self.modelfiles_path / f"{model_name}.modelfile"
            enhanced_modelfile = self.modelfiles_path / f"{model_name}-finetuned.modelfile"

            success = self.create_enhanced_modelfile(
                base_modelfile,
                training_examples,
                enhanced_modelfile,
                max_examples
            )

            if not success:
                return False

            # Recreate model with enhanced modelfile
            logger.info(f"🔨 Recreating model with enhanced training...")

            with open(enhanced_modelfile, 'r', encoding='utf-8') as f:
                modelfile_content = f.read()

            success = await self.ollama_client.create_model(
                model_name=f"{model_name}-ft",
                base_model="llama3.1:8b-instruct-q4_0",
                modelfile_content=modelfile_content
            )

            if success:
                logger.info(f"✅ Fine-tuned model created: {model_name}-ft")
            else:
                logger.error(f"Failed to create fine-tuned model")

            return success

        except Exception as e:
            logger.error(f"Fine-tuning error: {e}")
            return False

    async def fine_tune_all_darwin_models(self):
        """Fine-tune todos os modelos DARWIN."""
        logger.info("🔥 Fine-tuning ALL DARWIN models...")

        models_to_finetune = [
            ("darwin-biomaterials-local", "biomaterials"),
            ("darwin-medical-local", "medical"),
            ("darwin-pharmacology-local", "pharmacology"),
            ("darwin-quantum-local", "quantum")
        ]

        results = {}

        for model_name, template_name in models_to_finetune:
            logger.info(f"\n{'='*60}")
            logger.info(f"Fine-tuning: {model_name}")
            logger.info(f"{'='*60}")

            success = await self.fine_tune_model(
                model_name,
                template_name,
                max_examples=15  # Use 15 examples per model
            )

            results[model_name] = success

        # Summary
        logger.info(f"\n{'='*60}")
        logger.info("FINE-TUNING SUMMARY")
        logger.info(f"{'='*60}")

        for model, success in results.items():
            status = "✅ SUCCESS" if success else "❌ FAILED"
            logger.info(f"{model}: {status}")

        total_success = sum(1 for s in results.values() if s)
        logger.info(f"\nTotal: {total_success}/{len(results)} models fine-tuned")


async def main():
    """Main function."""
    logger.info("🔥 DARWIN Ollama Fine-Tuning System")
    logger.info("="*60)

    # Paths
    project_root = Path(__file__).parent.parent.parent.parent.parent.parent
    data_path = project_root / "darwin" / "data" / "data" / "training_templates"
    modelfiles_path = project_root / "darwin" / "config" / "ollama-modelfiles"

    logger.info(f"Project root: {project_root}")
    logger.info(f"Data path: {data_path}")
    logger.info(f"Modelfiles path: {modelfiles_path}")

    # Create fine-tuner
    fine_tuner = OllamaFineTuner(data_path, modelfiles_path)
    await fine_tuner.initialize()

    # Fine-tune all models
    await fine_tuner.fine_tune_all_darwin_models()

    logger.info("\n✅ Fine-tuning process complete!")


if __name__ == "__main__":
    asyncio.run(main())
