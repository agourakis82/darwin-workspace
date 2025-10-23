"""
PBPK Validation Against 50 Clinical Drugs
==========================================

Comprehensive validation study covering:
- 10 Antidepressants (SSRIs, SNRIs, Tricyclics, Atypical)
- 3 Anxiolytics/Hypnotics
- 3 Antipsychotics (Atypical)
- 3 Mood Stabilizers
- 2 Stimulants (ADHD)
- 3 Opioids
- 2 Anticoagulants (NOACs)
- Plus original 20 drugs (beta-blockers, NSAIDs, PPIs, etc.)

Validation Metrics (Q1/Nature-level):
- R² > 0.90 (coefficient of determination)
- RMSE < 15% (root mean square error)
- AFE: 0.8-1.25 (average fold error)
- AAFE < 1.25 (average absolute fold error)
- % Within 2-fold > 80%

Output: CSV + JSON + Publication-ready figures
"""

import sys
import os
import json
import time
from pathlib import Path
from typing import Dict, List, Tuple, Any
import logging

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

from app.plugins.chemistry.services.pbpk.pbpk_validation import (
    PBPKValidator,
    VALIDATION_DRUGS,
    ValidationResult,
    LiteraturePKData
)
from app.plugins.chemistry.services.pbpk.pbpk_validation_metrics import (
    RigorousValidationMetrics,
    generate_validation_report
)

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


class ComprehensiveValidationStudy:
    """
    50-Drug PBPK Validation Study
    
    Designed for Q1/Nature-level publication standards
    """
    
    def __init__(self, output_dir: str = "/tmp/pbpk_validation_50_drugs"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.validator = PBPKValidator()
        self.metrics = RigorousValidationMetrics()
        
        self.results = []
        self.summary_stats = {}
    
    def categorize_drugs(self) -> Dict[str, List[str]]:
        """Categorize 50 drugs by therapeutic class"""
        categories = {
            "Antidepressants (SSRIs)": [
                "fluoxetine", "sertraline", "paroxetine", "citalopram", "escitalopram"
            ],
            "Antidepressants (SNRIs)": [
                "venlafaxine", "duloxetine", "desvenlafaxine"
            ],
            "Antidepressants (Tricyclics)": [
                "amitriptyline", "nortriptyline"
            ],
            "Antidepressants (Atypical)": [
                "bupropion", "mirtazapine"
            ],
            "Anxiolytics/Hypnotics": [
                "alprazolam", "lorazepam", "zolpidem"
            ],
            "Antipsychotics (Atypical)": [
                "risperidone", "quetiapine", "olanzapine"
            ],
            "Mood Stabilizers": [
                "lithium", "lamotrigine", "valproic_acid"
            ],
            "Stimulants (ADHD)": [
                "methylphenidate", "atomoxetine"
            ],
            "Opioids": [
                "morphine", "oxycodone", "tramadol"
            ],
            "Anticoagulants (NOACs)": [
                "rivaroxaban", "apixaban"
            ],
            "Beta-Blockers": [
                "metoprolol", "propranolol"
            ],
            "NSAIDs": [
                "ibuprofen", "diclofenac"
            ],
            "Anticonvulsants": [
                "carbamazepine"
            ],
            "Proton Pump Inhibitors": [
                "omeprazole"
            ],
            "Simple Drugs (Reference)": [
                "aspirin", "caffeine"
            ],
            "Complex Kinetics": [
                "warfarin", "midazolam", "digoxin"
            ],
            # Add remaining drugs from original 20
            "Antibiotics": ["amoxicillin"],
            "Antifungals": ["fluconazole"],
            "Antivirals": ["acyclovir"],
            "Statins": ["atorvastatin"],
            "Immunosuppressants": ["cyclosporine"],
            "Antiarrhythmics": ["quinidine"],
            "Prodrugs": ["enalapril"],
            "Pediatric Probes": ["zidovudine"]
        }
        
        # Verify all 50 drugs are categorized
        all_categorized = []
        for drugs in categories.values():
            all_categorized.extend(drugs)
        
        all_in_validation = set(VALIDATION_DRUGS.keys())
        categorized_set = set(all_categorized)
        
        missing = all_in_validation - categorized_set
        if missing:
            logger.warning(f"Uncategorized drugs: {missing}")
        
        return categories
    
    def run_single_drug_validation(self, drug_key: str) -> Tuple[ValidationResult, dict]:
        """
        Validate a single drug against literature data
        
        Returns: (ValidationResult, rigorous_metrics)
        """
        logger.info(f"\n{'='*70}")
        logger.info(f"Validating: {drug_key.upper()}")
        logger.info(f"{'='*70}")
        
        lit_data = VALIDATION_DRUGS[drug_key]
        
        try:
            # Run PBPK simulation
            start_time = time.time()
            result = self.validator.validate_drug(drug_key)
            elapsed = time.time() - start_time
            
            logger.info(f"✅ Simulation completed in {elapsed:.2f}s")
            
            # Compute rigorous metrics
            observed = []
            predicted = []
            param_names = []
            
            for param in ['cmax_mg_l', 'tmax_h', 'auc_mg_h_l', 'half_life_h']:
                obs_val = getattr(lit_data, param, None)
                pred_val = result.predicted.get(param, None)
                
                if obs_val is not None and pred_val is not None:
                    observed.append(obs_val)
                    predicted.append(pred_val)
                    param_names.append(param)
            
            if len(observed) >= 3:  # Need at least 3 params for meaningful validation
                rigorous = self.metrics.compute_all_metrics(
                    observed=np.array(observed),
                    predicted=np.array(predicted)
                )
                
                logger.info(f"\nRigorous Metrics:")
                logger.info(f"  R² = {rigorous['r_squared']:.3f}")
                logger.info(f"  RMSE% = {rigorous['rmse_percent']:.1f}%")
                logger.info(f"  AFE = {rigorous['afe']:.3f}")
                logger.info(f"  AAFE = {rigorous['aafe']:.3f}")
                logger.info(f"  Within 2-fold: {rigorous['percent_within_2fold']:.1f}%")
                logger.info(f"  Status: {rigorous['overall_status'].upper()}")
                
                return result, rigorous
            else:
                logger.warning(f"Insufficient data for rigorous metrics (only {len(observed)} params)")
                return result, {}
                
        except Exception as e:
            logger.error(f"❌ Validation failed for {drug_key}: {e}")
            return None, {}
    
    def run_full_validation(self):
        """Run validation for all 50 drugs"""
        logger.info(f"\n{'#'*70}")
        logger.info(f"#  DARWIN PBPK - 50-Drug Validation Study")
        logger.info(f"#  Q1/Nature-Level Publication Standards")
        logger.info(f"{'#'*70}\n")
        
        categories = self.categorize_drugs()
        
        total_start = time.time()
        
        successful_validations = 0
        excellent_count = 0
        good_count = 0
        acceptable_count = 0
        failed_count = 0
        
        all_r2 = []
        all_rmse = []
        all_afe = []
        all_aafe = []
        
        # Validate by category
        for category, drug_list in categories.items():
            logger.info(f"\n{'='*70}")
            logger.info(f"Category: {category}")
            logger.info(f"{'='*70}")
            
            for drug_key in drug_list:
                if drug_key not in VALIDATION_DRUGS:
                    logger.warning(f"⚠️  {drug_key} not found in VALIDATION_DRUGS, skipping")
                    continue
                
                result, metrics = self.run_single_drug_validation(drug_key)
                
                if result and metrics:
                    self.results.append({
                        'drug': drug_key,
                        'category': category,
                        'result': result,
                        'metrics': metrics
                    })
                    
                    successful_validations += 1
                    
                    # Collect stats
                    if 'r_squared' in metrics:
                        all_r2.append(metrics['r_squared'])
                    if 'rmse_percent' in metrics:
                        all_rmse.append(metrics['rmse_percent'])
                    if 'afe' in metrics:
                        all_afe.append(metrics['afe'])
                    if 'aafe' in metrics:
                        all_aafe.append(metrics['aafe'])
                    
                    # Count status
                    status = metrics.get('overall_status', 'unknown')
                    if status == 'excellent':
                        excellent_count += 1
                    elif status == 'good':
                        good_count += 1
                    elif status == 'acceptable':
                        acceptable_count += 1
                    else:
                        failed_count += 1
        
        total_elapsed = time.time() - total_start
        
        # Compute summary statistics
        self.summary_stats = {
            'total_drugs': len(VALIDATION_DRUGS),
            'successful_validations': successful_validations,
            'validation_rate': successful_validations / len(VALIDATION_DRUGS) * 100,
            'excellent': excellent_count,
            'good': good_count,
            'acceptable': acceptable_count,
            'failed': failed_count,
            'mean_r2': np.mean(all_r2) if all_r2 else 0,
            'median_r2': np.median(all_r2) if all_r2 else 0,
            'mean_rmse_percent': np.mean(all_rmse) if all_rmse else 0,
            'mean_afe': np.mean(all_afe) if all_afe else 0,
            'mean_aafe': np.mean(all_aafe) if all_aafe else 0,
            'total_time_s': total_elapsed,
            'avg_time_per_drug_s': total_elapsed / successful_validations if successful_validations > 0 else 0
        }
        
        logger.info(f"\n{'#'*70}")
        logger.info(f"#  VALIDATION COMPLETE")
        logger.info(f"{'#'*70}")
        logger.info(f"\n✅ Validated {successful_validations}/{len(VALIDATION_DRUGS)} drugs")
        logger.info(f"⏱️  Total time: {total_elapsed:.1f}s ({self.summary_stats['avg_time_per_drug_s']:.2f}s per drug)")
        logger.info(f"\nStatus Distribution:")
        logger.info(f"  Excellent: {excellent_count} ({excellent_count/successful_validations*100:.1f}%)")
        logger.info(f"  Good: {good_count} ({good_count/successful_validations*100:.1f}%)")
        logger.info(f"  Acceptable: {acceptable_count} ({acceptable_count/successful_validations*100:.1f}%)")
        logger.info(f"  Failed: {failed_count} ({failed_count/successful_validations*100:.1f}%)")
        logger.info(f"\nAggregate Metrics:")
        logger.info(f"  Mean R² = {self.summary_stats['mean_r2']:.3f}")
        logger.info(f"  Median R² = {self.summary_stats['median_r2']:.3f}")
        logger.info(f"  Mean RMSE% = {self.summary_stats['mean_rmse_percent']:.1f}%")
        logger.info(f"  Mean AFE = {self.summary_stats['mean_afe']:.3f}")
        logger.info(f"  Mean AAFE = {self.summary_stats['mean_aafe']:.3f}")
    
    def generate_publication_figures(self):
        """Generate publication-ready figures"""
        logger.info(f"\n{'='*70}")
        logger.info(f"Generating publication figures...")
        logger.info(f"{'='*70}")
        
        # Set publication style
        sns.set_style("whitegrid")
        sns.set_context("paper", font_scale=1.5)
        
        # Figure 1: Observed vs Predicted (all parameters)
        fig1, axes = plt.subplots(2, 2, figsize=(14, 12))
        
        params_to_plot = ['cmax_mg_l', 'tmax_h', 'auc_mg_h_l', 'half_life_h']
        param_labels = ['Cmax (mg/L)', 'Tmax (h)', 'AUC (mg·h/L)', 't½ (h)']
        
        for idx, (param, label) in enumerate(zip(params_to_plot, param_labels)):
            ax = axes[idx // 2, idx % 2]
            
            obs = []
            pred = []
            
            for res in self.results:
                lit_data = VALIDATION_DRUGS[res['drug']]
                obs_val = getattr(lit_data, param, None)
                pred_val = res['result'].predicted.get(param, None)
                
                if obs_val is not None and pred_val is not None:
                    obs.append(obs_val)
                    pred.append(pred_val)
            
            if obs and pred:
                obs = np.array(obs)
                pred = np.array(pred)
                
                # Log-log plot
                ax.scatter(obs, pred, alpha=0.6, s=80, edgecolors='k', linewidths=0.5)
                
                # Unity line
                min_val = min(obs.min(), pred.min())
                max_val = max(obs.max(), pred.max())
                ax.plot([min_val, max_val], [min_val, max_val], 'k--', label='Unity', linewidth=2)
                
                # 2-fold boundaries
                ax.plot([min_val, max_val], [min_val*2, max_val*2], 'r:', label='2-fold', alpha=0.5)
                ax.plot([min_val, max_val], [min_val/2, max_val/2], 'r:', alpha=0.5)
                
                ax.set_xlabel(f'Observed {label}')
                ax.set_ylabel(f'Predicted {label}')
                ax.set_title(f'{label}')
                ax.set_xscale('log')
                ax.set_yscale('log')
                ax.legend()
                ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        fig1_path = self.output_dir / 'figure1_obs_vs_pred.png'
        plt.savefig(fig1_path, dpi=300, bbox_inches='tight')
        logger.info(f"✅ Figure 1 saved: {fig1_path}")
        plt.close()
        
        # Figure 2: Fold Error Distribution
        fig2, ax = plt.subplots(figsize=(12, 6))
        
        all_fold_errors = []
        for res in self.results:
            if 'afe' in res['metrics']:
                all_fold_errors.append(res['metrics']['afe'])
        
        if all_fold_errors:
            ax.hist(all_fold_errors, bins=30, edgecolor='black', alpha=0.7)
            ax.axvline(1.0, color='green', linestyle='--', linewidth=2, label='Perfect (AFE=1.0)')
            ax.axvline(0.8, color='orange', linestyle=':', linewidth=1.5, label='Acceptable (0.8)')
            ax.axvline(1.25, color='orange', linestyle=':', linewidth=1.5, label='Acceptable (1.25)')
            ax.set_xlabel('Average Fold Error (AFE)')
            ax.set_ylabel('Frequency')
            ax.set_title('Distribution of Fold Errors Across 50 Drugs')
            ax.legend()
            ax.grid(True, alpha=0.3, axis='y')
        
        fig2_path = self.output_dir / 'figure2_fold_error_dist.png'
        plt.savefig(fig2_path, dpi=300, bbox_inches='tight')
        logger.info(f"✅ Figure 2 saved: {fig2_path}")
        plt.close()
        
        # Figure 3: Validation Status by Category
        fig3, ax = plt.subplots(figsize=(14, 8))
        
        categories = self.categorize_drugs()
        category_stats = {cat: {'excellent': 0, 'good': 0, 'acceptable': 0, 'failed': 0} 
                         for cat in categories.keys()}
        
        for res in self.results:
            cat = res['category']
            status = res['metrics'].get('overall_status', 'unknown')
            if status in category_stats[cat]:
                category_stats[cat][status] += 1
        
        # Create stacked bar chart
        cat_names = list(category_stats.keys())
        excellent_counts = [category_stats[cat]['excellent'] for cat in cat_names]
        good_counts = [category_stats[cat]['good'] for cat in cat_names]
        acceptable_counts = [category_stats[cat]['acceptable'] for cat in cat_names]
        failed_counts = [category_stats[cat]['failed'] for cat in cat_names]
        
        x = np.arange(len(cat_names))
        width = 0.6
        
        ax.bar(x, excellent_counts, width, label='Excellent', color='#2ecc71')
        ax.bar(x, good_counts, width, bottom=excellent_counts, label='Good', color='#3498db')
        ax.bar(x, acceptable_counts, width, 
               bottom=np.array(excellent_counts)+np.array(good_counts), 
               label='Acceptable', color='#f39c12')
        ax.bar(x, failed_counts, width, 
               bottom=np.array(excellent_counts)+np.array(good_counts)+np.array(acceptable_counts), 
               label='Failed', color='#e74c3c')
        
        ax.set_xlabel('Drug Category')
        ax.set_ylabel('Number of Drugs')
        ax.set_title('PBPK Validation Status by Therapeutic Category (n=50)')
        ax.set_xticks(x)
        ax.set_xticklabels(cat_names, rotation=45, ha='right')
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        fig3_path = self.output_dir / 'figure3_status_by_category.png'
        plt.savefig(fig3_path, dpi=300, bbox_inches='tight')
        logger.info(f"✅ Figure 3 saved: {fig3_path}")
        plt.close()
    
    def export_results(self):
        """Export results to CSV and JSON"""
        logger.info(f"\n{'='*70}")
        logger.info(f"Exporting results...")
        logger.info(f"{'='*70}")
        
        # Prepare data for DataFrame
        data = []
        for res in self.results:
            drug = res['drug']
            category = res['category']
            metrics = res['metrics']
            result = res['result']
            
            row = {
                'Drug': drug,
                'Category': category,
                'R²': metrics.get('r_squared', np.nan),
                'RMSE%': metrics.get('rmse_percent', np.nan),
                'AFE': metrics.get('afe', np.nan),
                'AAFE': metrics.get('aafe', np.nan),
                'GMFE': metrics.get('gmfe', np.nan),
                'Within_2fold%': metrics.get('percent_within_2fold', np.nan),
                'Status': metrics.get('overall_status', 'unknown')
            }
            
            # Add predicted vs observed for key parameters
            lit_data = VALIDATION_DRUGS[drug]
            for param in ['cmax_mg_l', 'tmax_h', 'auc_mg_h_l', 'half_life_h']:
                obs = getattr(lit_data, param, None)
                pred = result.predicted.get(param, None)
                row[f'{param}_observed'] = obs
                row[f'{param}_predicted'] = pred
                if obs and pred:
                    row[f'{param}_fold_error'] = pred / obs
            
            data.append(row)
        
        df = pd.DataFrame(data)
        
        # Export CSV
        csv_path = self.output_dir / 'validation_results_50_drugs.csv'
        df.to_csv(csv_path, index=False)
        logger.info(f"✅ CSV exported: {csv_path}")
        
        # Export summary JSON
        summary_json = {
            'study_info': {
                'title': 'DARWIN PBPK 50-Drug Validation Study',
                'date': time.strftime('%Y-%m-%d'),
                'total_drugs': self.summary_stats['total_drugs'],
                'successful_validations': self.summary_stats['successful_validations']
            },
            'aggregate_metrics': {
                'mean_r2': float(self.summary_stats['mean_r2']),
                'median_r2': float(self.summary_stats['median_r2']),
                'mean_rmse_percent': float(self.summary_stats['mean_rmse_percent']),
                'mean_afe': float(self.summary_stats['mean_afe']),
                'mean_aafe': float(self.summary_stats['mean_aafe'])
            },
            'status_distribution': {
                'excellent': self.summary_stats['excellent'],
                'good': self.summary_stats['good'],
                'acceptable': self.summary_stats['acceptable'],
                'failed': self.summary_stats['failed']
            },
            'performance': {
                'total_time_s': float(self.summary_stats['total_time_s']),
                'avg_time_per_drug_s': float(self.summary_stats['avg_time_per_drug_s'])
            }
        }
        
        json_path = self.output_dir / 'validation_summary.json'
        with open(json_path, 'w') as f:
            json.dump(summary_json, f, indent=2)
        logger.info(f"✅ JSON exported: {json_path}")
        
        # Export detailed results JSON
        detailed_json = []
        for res in self.results:
            detailed_json.append({
                'drug': res['drug'],
                'category': res['category'],
                'metrics': res['metrics'],
                'predicted': res['result'].predicted,
                'observed': {
                    k: getattr(VALIDATION_DRUGS[res['drug']], k, None)
                    for k in ['cmax_mg_l', 'tmax_h', 'auc_mg_h_l', 'half_life_h', 'clearance_l_h', 'vd_l']
                }
            })
        
        detailed_json_path = self.output_dir / 'validation_detailed_results.json'
        with open(detailed_json_path, 'w') as f:
            json.dump(detailed_json, f, indent=2)
        logger.info(f"✅ Detailed JSON exported: {detailed_json_path}")


def main():
    """Run 50-drug validation study"""
    study = ComprehensiveValidationStudy()
    
    # Run validation
    study.run_full_validation()
    
    # Generate figures
    study.generate_publication_figures()
    
    # Export results
    study.export_results()
    
    logger.info(f"\n{'#'*70}")
    logger.info(f"#  ✅ VALIDATION STUDY COMPLETE!")
    logger.info(f"#  Output directory: {study.output_dir}")
    logger.info(f"{'#'*70}\n")


if __name__ == "__main__":
    main()



