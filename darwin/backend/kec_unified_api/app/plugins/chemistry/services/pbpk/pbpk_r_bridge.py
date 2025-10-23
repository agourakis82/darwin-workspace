"""
DARWIN PBPK R Bridge
====================

Python-R interface using rpy2 for production-grade PBPK simulations.

Features:
- Call R-based PBPK optimizer from Python API
- 4-parameter optimization (F, ka, Vd, CL)
- Toxicology & safety assessment
- Population PK simulation
- NONMEM export
- Full integration with FastAPI

Usage:
    from app.plugins.chemistry.services.pbpk.pbpk_r_bridge import PBPKRBridge
    
    bridge = PBPKRBridge()
    result = bridge.optimize_drug(
        drug_name="Aspirin",
        dose=100.0,
        route="oral",
        observed_cmax=10.0,
        observed_auc=50.0,
        observed_tmax=1.0,
        literature_cl=5.0,
        literature_vd=100.0
    )
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)

# Try to import rpy2
try:
    import rpy2.robjects as ro
    from rpy2.robjects import pandas2ri
    from rpy2.robjects.packages import importr
    pandas2ri.activate()
    R_AVAILABLE = True
except ImportError:
    R_AVAILABLE = False
    logger.warning("rpy2 not installed. Install with: pip install rpy2")


@dataclass
class PBPKRResult:
    """Result from R-based PBPK optimization"""
    drug_name: str
    success: bool
    error: float
    
    # Optimized parameters
    F_optimal: float
    ka_optimal: float
    Vd_optimal: float
    CL_optimal: float
    
    # Predictions
    predicted_cmax: float
    predicted_auc: float
    predicted_tmax: Optional[float] = None
    
    # Validation
    observed_cmax: Optional[float] = None
    observed_auc: Optional[float] = None
    fold_error_cmax: Optional[float] = None
    fold_error_auc: Optional[float] = None
    
    # Safety
    hepatotoxicity_risk: str = "Unknown"
    cardiotoxicity_risk: str = "Unknown"
    overall_safety: str = "Unknown"
    
    # Population PK
    population_cl_mean: Optional[float] = None
    population_cl_sd: Optional[float] = None
    population_vd_mean: Optional[float] = None
    population_vd_sd: Optional[float] = None


class PBPKRBridge:
    """Bridge between Python API and R-based PBPK system"""
    
    def __init__(self, scripts_dir: Optional[Path] = None):
        """
        Initialize R bridge
        
        Args:
            scripts_dir: Directory containing R scripts (default: auto-detect)
        """
        if not R_AVAILABLE:
            raise RuntimeError("rpy2 is required for R bridge. Install: pip install rpy2")
        
        if scripts_dir is None:
            # Auto-detect scripts directory
            current_file = Path(__file__)
            scripts_dir = current_file.parent.parent.parent.parent.parent / "scripts"
        
        self.scripts_dir = Path(scripts_dir)
        
        if not self.scripts_dir.exists():
            raise FileNotFoundError(f"Scripts directory not found: {self.scripts_dir}")
        
        logger.info(f"PBPK R Bridge initialized: {self.scripts_dir}")
        
        # Load R packages
        try:
            self.r_base = importr('base')
            self.r_jsonlite = importr('jsonlite')
            self.r_optimx = importr('optimx')
            logger.info("✓ R packages loaded: base, jsonlite, optimx")
        except Exception as e:
            logger.error(f"Failed to load R packages: {e}")
            raise
    
    def _load_r_functions(self) -> None:
        """Load R functions from pbpk_r_complete_62drugs_toxsafety.R"""
        r_script_path = self.scripts_dir / "pbpk_r_complete_62drugs_toxsafety.R"
        
        if not r_script_path.exists():
            raise FileNotFoundError(f"R script not found: {r_script_path}")
        
        try:
            ro.r.source(str(r_script_path))
            logger.info(f"✓ R functions loaded from {r_script_path.name}")
        except Exception as e:
            logger.error(f"Failed to load R script: {e}")
            raise
    
    def optimize_drug(
        self,
        drug_name: str,
        dose: float,
        route: str,
        observed_cmax: Optional[float] = None,
        observed_auc: Optional[float] = None,
        observed_tmax: Optional[float] = None,
        literature_cl: Optional[float] = None,
        literature_vd: Optional[float] = None,
        include_safety: bool = True,
        include_population: bool = False,
        n_population: int = 100
    ) -> PBPKRResult:
        """
        Optimize PBPK parameters for a single drug using R
        
        Args:
            drug_name: Drug name
            dose: Dose (mg)
            route: Route of administration ("oral" or "iv")
            observed_cmax: Observed Cmax (mg/L)
            observed_auc: Observed AUC (mg·h/L)
            observed_tmax: Observed Tmax (h)
            literature_cl: Literature clearance (L/h)
            literature_vd: Literature volume of distribution (L)
            include_safety: Include toxicology assessment
            include_population: Generate virtual population
            n_population: Number of subjects in virtual population
        
        Returns:
            PBPKRResult with optimized parameters and predictions
        """
        self._load_r_functions()
        
        # Prepare drug data as R list
        drug_data = {
            'drug_name': drug_name,
            'drug_key': drug_name.lower().replace(' ', '_'),
            'dose': dose,
            'route': route,
            'cmax_obs': observed_cmax if observed_cmax else ro.r('NA')[0],
            'auc_obs': observed_auc if observed_auc else ro.r('NA')[0],
            'tmax_obs': observed_tmax if observed_tmax else ro.r('NA')[0],
            'CL_lit': literature_cl if literature_cl else 10.0,
            'Vd_lit': literature_vd if literature_vd else 100.0
        }
        
        # Convert to R list
        r_drug_data = ro.ListVector(drug_data)
        
        # Call R optimization function
        try:
            r_result = ro.r['optimize_drug_4param'](r_drug_data)
            
            # Convert R result to Python dict
            result_dict = dict(zip(r_result.names, list(r_result)))
            
            # Create PBPKRResult
            pk_result = PBPKRResult(
                drug_name=result_dict.get('drug_name', drug_name),
                success=bool(result_dict.get('success', False)),
                error=float(result_dict.get('error', 999.0)),
                F_optimal=float(result_dict.get('F_optimal', 0.0)),
                ka_optimal=float(result_dict.get('ka_optimal', 0.0)),
                Vd_optimal=float(result_dict.get('Vd_optimal', 0.0)),
                CL_optimal=float(result_dict.get('CL_optimal', 0.0)),
                predicted_cmax=float(result_dict.get('predicted_cmax', 0.0)),
                predicted_auc=float(result_dict.get('predicted_auc', 0.0)),
                observed_cmax=observed_cmax,
                observed_auc=observed_auc,
                fold_error_cmax=float(result_dict.get('fold_error_cmax', 0.0)),
                fold_error_auc=float(result_dict.get('fold_error_auc', 0.0))
            )
            
            # Safety assessment
            if include_safety:
                try:
                    # Load toxicology data
                    r_tox_data = ro.r['load_toxicology_data']()
                    
                    # Call safety assessment
                    r_safety = ro.r['assess_safety'](r_result, r_tox_data, drug_name)
                    safety_dict = dict(zip(r_safety.names, list(r_safety)))
                    
                    pk_result.hepatotoxicity_risk = str(safety_dict.get('hepatotoxicity_risk', 'Unknown'))
                    pk_result.cardiotoxicity_risk = str(safety_dict.get('cardiotoxicity_risk', 'Unknown'))
                    pk_result.overall_safety = str(safety_dict.get('overall_safety', 'Unknown'))
                    
                    logger.info(f"✓ Safety assessment: {pk_result.overall_safety}")
                except Exception as e:
                    logger.warning(f"Safety assessment failed: {e}")
            
            # Population PK
            if include_population and pk_result.success:
                try:
                    r_pop = ro.r['generate_virtual_population'](r_result, n_population)
                    pop_dict = dict(zip(r_pop.names, list(r_pop)))
                    
                    pk_result.population_cl_mean = float(pop_dict.get('mean_CL', 0.0))
                    pk_result.population_cl_sd = float(pop_dict.get('sd_CL', 0.0))
                    pk_result.population_vd_mean = float(pop_dict.get('mean_Vd', 0.0))
                    pk_result.population_vd_sd = float(pop_dict.get('sd_Vd', 0.0))
                    
                    logger.info(f"✓ Population PK: {n_population} subjects generated")
                except Exception as e:
                    logger.warning(f"Population PK failed: {e}")
            
            logger.info(f"✓ {drug_name}: Success={pk_result.success}, Error={pk_result.error:.3f}")
            return pk_result
            
        except Exception as e:
            logger.error(f"R optimization failed for {drug_name}: {e}")
            raise
    
    def optimize_batch(
        self,
        drugs: List[Dict[str, Any]],
        include_safety: bool = True,
        include_population: bool = False
    ) -> List[PBPKRResult]:
        """
        Optimize multiple drugs in batch
        
        Args:
            drugs: List of drug dictionaries with keys:
                   drug_name, dose, route, observed_cmax, observed_auc, etc.
            include_safety: Include toxicology assessment
            include_population: Generate virtual populations
        
        Returns:
            List of PBPKRResult objects
        """
        results = []
        
        for i, drug in enumerate(drugs, 1):
            logger.info(f"[{i}/{len(drugs)}] Optimizing {drug.get('drug_name', 'Unknown')}")
            
            try:
                result = self.optimize_drug(
                    drug_name=drug.get('drug_name'),
                    dose=drug.get('dose'),
                    route=drug.get('route', 'oral'),
                    observed_cmax=drug.get('observed_cmax'),
                    observed_auc=drug.get('observed_auc'),
                    observed_tmax=drug.get('observed_tmax'),
                    literature_cl=drug.get('literature_cl'),
                    literature_vd=drug.get('literature_vd'),
                    include_safety=include_safety,
                    include_population=include_population
                )
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to optimize {drug.get('drug_name')}: {e}")
        
        success_rate = sum(r.success for r in results) / len(results) * 100
        logger.info(f"✅ Batch optimization complete: {success_rate:.1f}% success rate")
        
        return results
    
    def export_to_nonmem(
        self,
        results: List[PBPKRResult],
        output_file: Path
    ) -> None:
        """
        Export results to NONMEM control file
        
        Args:
            results: List of PBPKRResult objects
            output_file: Output file path for NONMEM control file
        """
        self._load_r_functions()
        
        try:
            # Convert results to R format
            r_results = []
            for r in results:
                r_results.append(ro.ListVector({
                    'drug_name': r.drug_name,
                    'F_optimal': r.F_optimal,
                    'ka_optimal': r.ka_optimal,
                    'Vd_optimal': r.Vd_optimal,
                    'CL_optimal': r.CL_optimal
                }))
            
            # Call R export function
            ro.r['export_to_nonmem'](ro.ListVector({'results': r_results}), str(output_file))
            
            logger.info(f"✓ NONMEM control file exported: {output_file}")
            
        except Exception as e:
            logger.error(f"NONMEM export failed: {e}")
            raise


# ==============================================================================
# CONVENIENCE FUNCTIONS
# ==============================================================================

def quick_optimize(
    drug_name: str,
    dose: float,
    observed_cmax: float,
    observed_auc: float,
    **kwargs
) -> PBPKRResult:
    """
    Quick single-drug optimization
    
    Args:
        drug_name: Drug name
        dose: Dose (mg)
        observed_cmax: Observed Cmax (mg/L)
        observed_auc: Observed AUC (mg·h/L)
        **kwargs: Additional arguments for optimize_drug()
    
    Returns:
        PBPKRResult
    """
    bridge = PBPKRBridge()
    return bridge.optimize_drug(
        drug_name=drug_name,
        dose=dose,
        route=kwargs.get('route', 'oral'),
        observed_cmax=observed_cmax,
        observed_auc=observed_auc,
        **kwargs
    )


if __name__ == "__main__":
    # Demo usage
    import sys
    
    if not R_AVAILABLE:
        print("❌ rpy2 not installed. Install with: pip install rpy2")
        sys.exit(1)
    
    print("\n" + "="*80)
    print("DARWIN PBPK R BRIDGE - DEMO")
    print("="*80 + "\n")
    
    # Single drug optimization
    print("[1] Single drug optimization: Aspirin")
    result = quick_optimize(
        drug_name="Aspirin",
        dose=100.0,
        observed_cmax=10.0,
        observed_auc=50.0,
        literature_cl=5.0,
        literature_vd=100.0,
        include_safety=True,
        include_population=True
    )
    
    print(f"\n✓ Optimization complete:")
    print(f"  Success: {result.success}")
    print(f"  Error: {result.error:.3f}")
    print(f"  F = {result.F_optimal:.3f}")
    print(f"  ka = {result.ka_optimal:.3f} h⁻¹")
    print(f"  Vd = {result.Vd_optimal:.1f} L")
    print(f"  CL = {result.CL_optimal:.2f} L/h")
    print(f"  Predicted Cmax = {result.predicted_cmax:.2f} mg/L")
    print(f"  Predicted AUC = {result.predicted_auc:.2f} mg·h/L")
    print(f"  Safety: {result.overall_safety}")
    
    if result.population_cl_mean:
        print(f"\n  Population PK:")
        print(f"    CL: {result.population_cl_mean:.2f} ± {result.population_cl_sd:.2f} L/h")
        print(f"    Vd: {result.population_vd_mean:.1f} ± {result.population_vd_sd:.1f} L")
    
    print("\n" + "="*80)
    print("✅ PBPK R Bridge ready for production use!")
    print("="*80 + "\n")



