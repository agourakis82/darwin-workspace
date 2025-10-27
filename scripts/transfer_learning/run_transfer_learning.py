#!/usr/bin/env python3
"""
Master script for complete transfer learning pipeline

Orchestrates:
1. Download external data (TDC)
2. Pre-train model (self-supervised + supervised)
3. Fine-tune on our data
4. Evaluate and compare with baseline
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import logging
import subprocess
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def run_command(script_path, description):
    """Run a script and report results"""
    logger.info("=" * 60)
    logger.info(f"RUNNING: {description}")
    logger.info("=" * 60)
    logger.info(f"Script: {script_path}")
    
    start_time = time.time()
    
    try:
        result = subprocess.run(
            [sys.executable, script_path],
            check=True,
            capture_output=True,
            text=True
        )
        
        elapsed = time.time() - start_time
        
        logger.info(f"\n✅ {description} - SUCCESS ({elapsed:.1f}s)")
        logger.info(result.stdout)
        
        return True
        
    except subprocess.CalledProcessError as e:
        elapsed = time.time() - start_time
        
        logger.error(f"\n❌ {description} - FAILED ({elapsed:.1f}s)")
        logger.error(e.stdout)
        logger.error(e.stderr)
        
        return False


def main():
    """Execute complete transfer learning pipeline"""
    
    logger.info("=" * 60)
    logger.info("TRANSFER LEARNING - COMPLETE PIPELINE")
    logger.info("=" * 60)
    logger.info("\nPipeline steps:")
    logger.info("  1. Download TDC data (~10 min)")
    logger.info("  2. Pre-train encoder (~1-2h)")
    logger.info("  3. Fine-tune on our data (~30 min)")
    logger.info("  4. Evaluate and compare")
    logger.info("\nTotal estimated time: 2-3 hours")
    logger.info("=" * 60)
    
    scripts_dir = Path(__file__).parent
    
    # Step 1: Download TDC
    logger.info("\n[STEP 1/4] Downloading TDC ADMET data...")
    success = run_command(
        scripts_dir / 'download_tdc.py',
        'Download TDC data'
    )
    
    if not success:
        logger.error("\n❌ Failed to download TDC data.")
        logger.error("   Trying to continue with existing data...")
    
    # Step 2: Pre-train encoder
    logger.info("\n[STEP 2/4] Pre-training encoder on external data...")
    success = run_command(
        scripts_dir / 'pretrain_model.py',
        'Pre-train encoder'
    )
    
    if not success:
        logger.error("\n❌ Failed to pre-train encoder.")
        logger.error("   Cannot continue without pre-trained model.")
        return
    
    # Step 3: Fine-tune on our data
    logger.info("\n[STEP 3/4] Fine-tuning on our PK data...")
    success = run_command(
        scripts_dir / 'finetune_model.py',
        'Fine-tune model'
    )
    
    if not success:
        logger.error("\n❌ Failed to fine-tune model.")
        return
    
    # Step 4: Summary
    logger.info("\n" + "=" * 60)
    logger.info("✅ TRANSFER LEARNING PIPELINE COMPLETE!")
    logger.info("=" * 60)
    
    logger.info("\n📊 Check results:")
    logger.info("  - Pre-trained encoder: checkpoints/pretrained_encoder_ssl.pt")
    logger.info("  - Fine-tuned model: checkpoints/finetuned_model_final.pt")
    logger.info("  - Logs contain R² comparison with baseline")
    
    logger.info("\n🚀 Next steps:")
    logger.info("  1. If R² improved: Continue with ensemble/HPO")
    logger.info("  2. If R² didn't improve: Try different pre-training strategy")
    logger.info("  3. Either way: Proceed to Phase 1 (HPO with Physics)")


if __name__ == '__main__':
    main()

