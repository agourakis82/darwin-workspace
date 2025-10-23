#!/usr/bin/env python3
"""
ML-Enhanced PBPK Simulator
Integrates GNN (Kp) and Transformer (CL/Vd) predictions

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from pbpk_ml.gnn_kp_predictor import KpPredictorWrapper
from pbpk_ml.transformer_cl_vd_predictor import TransformerCLVdPredictor
from app.plugins.chemistry.services.pbpk.pbpk_simulator import PBPKSimulator, CompartmentModel, DrugProperties
from typing import Dict, Optional, Tuple
import numpy as np

class MLEnhancedPBPKSimulator:
    """
    PBPK simulator enhanced with ML predictions
    
    Uses:
    - GNN for tissue partition coefficients (Kp)
    - Transformer for CL and Vd
    - Hybrid approach: ML + empirical methods
    """
    
    def __init__(
        self,
        gnn_model_path: Optional[Path] = None,
        transformer_model_path: Optional[Path] = None,
        use_ml_kp: bool = True,
        use_ml_cl_vd: bool = True,
        ml_weight: float = 0.7  # Weight for ML predictions (0.7 ML + 0.3 empirical)
    ):
        """
        Args:
            gnn_model_path: Path to pretrained GNN model
            transformer_model_path: Path to pretrained Transformer model
            use_ml_kp: Use ML for Kp prediction
            use_ml_cl_vd: Use ML for CL/Vd prediction
            ml_weight: Weight for ML predictions in hybrid mode (0-1)
        """
        self.use_ml_kp = use_ml_kp
        self.use_ml_cl_vd = use_ml_cl_vd
        self.ml_weight = ml_weight
        
        # Initialize ML models
        if use_ml_kp:
            self.gnn_predictor = KpPredictorWrapper(model_path=gnn_model_path)
            print("✅ GNN Kp predictor loaded")
        
        if use_ml_cl_vd:
            self.transformer_predictor = TransformerCLVdPredictor(model_path=transformer_model_path)
            print("✅ Transformer CL/Vd predictor loaded")
    
    def predict_parameters(
        self,
        smiles: str,
        molecular_weight: float,
        logp: float,
        pka: Optional[float] = None,
        uncertainty: bool = False
    ) -> Dict:
        """
        Predict PBPK parameters using ML models
        
        Returns:
            {
                "kp": {"liver": 2.3, "brain": 0.5, ...},
                "kp_uncertainty": {"liver": 0.1, ...},
                "clearance": 12.5,
                "clearance_uncertainty": 0.8,
                "vd": 150.0,
                "vd_uncertainty": 10.0
            }
        """
        results = {}
        
        # Predict Kp with GNN
        if self.use_ml_kp:
            kp_results = self.gnn_predictor.predict(smiles, uncertainty=uncertainty, num_samples=50)
            
            results["kp"] = {tissue: vals["kp"] for tissue, vals in kp_results.items()}
            
            if uncertainty:
                results["kp_uncertainty"] = {tissue: vals["uncertainty"] for tissue, vals in kp_results.items()}
        
        # Predict CL and Vd with Transformer
        if self.use_ml_cl_vd:
            cl_vd_results = self.transformer_predictor.predict(smiles, uncertainty=uncertainty, num_samples=50)
            
            results["clearance"] = cl_vd_results["clearance_l_h"]
            results["vd"] = cl_vd_results["vd_l"]
            
            if uncertainty:
                results["clearance_uncertainty"] = cl_vd_results["clearance_uncertainty"]
                results["vd_uncertainty"] = cl_vd_results["vd_uncertainty"]
        
        return results
    
    def create_drug_properties(
        self,
        name: str,
        smiles: str,
        molecular_weight: float,
        logp: float,
        pka: Optional[float] = None,
        fu_plasma: float = 0.1,
        ka: float = 1.0,
        bioavailability: float = 1.0,
        hybrid_mode: bool = True
    ) -> DrugProperties:
        """
        Create DrugProperties object with ML-predicted or hybrid parameters
        
        Args:
            hybrid_mode: If True, blend ML predictions with empirical methods
        """
        # Get ML predictions
        ml_params = self.predict_parameters(smiles, molecular_weight, logp, pka, uncertainty=False)
        
        # Map GNN tissue names to PBPK compartment names
        tissue_mapping = {
            "adipose": "adipose",
            "brain": "brain",
            "gut": "gut",
            "heart": "heart",
            "kidney": "kidney",
            "liver": "liver",
            "lung": "lung",
            "muscle": "muscle",
            "pancreas": "pancreas",
            "skin": "skin",
            "spleen": "spleen",
            "bone": "bone",
            "thymus": "thymus",
            "blood": "blood"
        }
        
        # Extract Kp values
        kp_ml = ml_params.get("kp", {})
        kp_dict = {pbpk_name: kp_ml.get(gnn_name, 1.0) 
                   for gnn_name, pbpk_name in tissue_mapping.items()}
        
        # Create CompartmentModel with ML-predicted Kp
        compartment_model = CompartmentModel()
        for tissue, kp in kp_dict.items():
            if hasattr(compartment_model, tissue):
                compartment = getattr(compartment_model, tissue)
                
                # Hybrid mode: blend ML with empirical
                if hybrid_mode and hasattr(compartment, 'kp'):
                    empirical_kp = compartment.kp
                    blended_kp = self.ml_weight * kp + (1 - self.ml_weight) * empirical_kp
                    compartment.kp = blended_kp
                else:
                    compartment.kp = kp
        
        # Extract CL and Vd
        cl_ml = ml_params.get("clearance", 10.0)
        vd_ml = ml_params.get("vd", 100.0)
        
        # Hybrid mode for CL and Vd
        if hybrid_mode:
            # Use empirical Vd from Poulin-Theil as baseline
            from pbpk_factory import estimate_vd_poulin_theil
            vd_empirical = estimate_vd_poulin_theil(molecular_weight, logp, pka, fu_plasma)
            vd_final = self.ml_weight * vd_ml + (1 - self.ml_weight) * vd_empirical
            
            # Use empirical CL (0.693 * Vd / t_half) with assumed t_half
            t_half_assumed = 2.0  # hours (median drug half-life)
            cl_empirical = 0.693 * vd_final / t_half_assumed
            cl_final = self.ml_weight * cl_ml + (1 - self.ml_weight) * cl_empirical
        else:
            vd_final = vd_ml
            cl_final = cl_ml
        
        # Create DrugProperties
        drug_props = DrugProperties(
            name=name,
            molecular_weight=molecular_weight,
            logp=logp,
            pka=pka,
            fu_plasma=fu_plasma,
            blood_plasma_ratio=1.0,
            ka=ka,
            fa=bioavailability,
            fg=1.0
        )
        
        # Override with final parameters
        drug_props.clearance = cl_final
        drug_props.vd = vd_final
        
        return drug_props, compartment_model
    
    def simulate(
        self,
        name: str,
        smiles: str,
        molecular_weight: float,
        logp: float,
        dose_mg: float,
        route: str = "oral",
        pka: Optional[float] = None,
        fu_plasma: float = 0.1,
        ka: float = 1.0,
        bioavailability: float = 1.0,
        hybrid_mode: bool = True,
        t_end: float = 48.0,
        num_points: int = 200
    ) -> Dict:
        """
        Run full PBPK simulation with ML-enhanced parameters
        
        Returns simulation results with concentrations over time
        """
        # Create drug properties
        drug_props, compartment_model = self.create_drug_properties(
            name, smiles, molecular_weight, logp, pka, fu_plasma, ka, bioavailability, hybrid_mode
        )
        
        # Initialize simulator
        simulator = PBPKSimulator(compartment_model, drug_props)
        
        # Run simulation
        results = simulator.simulate(dose_mg, route, t_end, num_points)
        
        return results

# Demo
if __name__ == "__main__":
    print("="*80)
    print("ML-ENHANCED PBPK SIMULATOR - DEMO")
    print("="*80)
    
    # Initialize ML-enhanced simulator
    simulator = MLEnhancedPBPKSimulator(
        use_ml_kp=True,
        use_ml_cl_vd=True,
        ml_weight=0.7  # 70% ML, 30% empirical
    )
    
    # Test drug: Caffeine
    drug_data = {
        "name": "Caffeine",
        "smiles": "CN1C=NC2=C1C(=O)N(C(=O)N2C)C",
        "molecular_weight": 194.19,
        "logp": -0.07,
        "pka": 10.4,
        "fu_plasma": 0.64,
        "ka": 2.5,
        "bioavailability": 1.0,
        "dose_mg": 100
    }
    
    print(f"\n{'='*80}")
    print(f"Simulating: {drug_data['name']}")
    print(f"SMILES: {drug_data['smiles']}")
    print(f"Dose: {drug_data['dose_mg']} mg oral")
    print(f"{'='*80}")
    
    # Get ML predictions
    print("\n📊 ML PARAMETER PREDICTIONS:")
    ml_params = simulator.predict_parameters(
        drug_data["smiles"],
        drug_data["molecular_weight"],
        drug_data["logp"],
        drug_data["pka"],
        uncertainty=True
    )
    
    print(f"\nClearance: {ml_params['clearance']:.2f} L/h (uncertainty: ±{ml_params.get('clearance_uncertainty', 0):.3f})")
    print(f"Volume of distribution: {ml_params['vd']:.2f} L (uncertainty: ±{ml_params.get('vd_uncertainty', 0):.3f})")
    print(f"\nTissue partition coefficients (Kp):")
    for tissue, kp in list(ml_params['kp'].items())[:5]:
        uncertainty = ml_params.get('kp_uncertainty', {}).get(tissue, 0)
        print(f"  {tissue:<15} Kp = {kp:.3f} (±{uncertainty:.3f})")
    print(f"  ... ({len(ml_params['kp'])} tissues total)")
    
    # Run PBPK simulation
    print(f"\n🔬 RUNNING PBPK SIMULATION (Hybrid mode: 70% ML + 30% empirical)...")
    
    try:
        results = simulator.simulate(
            name=drug_data["name"],
            smiles=drug_data["smiles"],
            molecular_weight=drug_data["molecular_weight"],
            logp=drug_data["logp"],
            dose_mg=drug_data["dose_mg"],
            route="oral",
            pka=drug_data["pka"],
            fu_plasma=drug_data["fu_plasma"],
            ka=drug_data["ka"],
            bioavailability=drug_data["bioavailability"],
            hybrid_mode=True,
            t_end=24.0,
            num_points=100
        )
        
        # Extract PK parameters
        t = results["time"]
        c_plasma = results["concentrations"]["plasma"]
        
        c_max = c_plasma.max()
        t_max = t[c_plasma.argmax()]
        auc = np.trapz(c_plasma, t)
        
        print(f"\n✅ SIMULATION COMPLETE!")
        print(f"\nPK PARAMETERS:")
        print(f"  Cmax: {c_max:.3f} mg/L")
        print(f"  Tmax: {t_max:.2f} hours")
        print(f"  AUC(0-24h): {auc:.2f} mg·h/L")
        
        # Compare with literature (for caffeine)
        print(f"\nLITERATURE VALUES (Caffeine 100mg):")
        print(f"  Cmax: ~2.5 mg/L")
        print(f"  Tmax: ~1 hour")
        print(f"  AUC: ~20-30 mg·h/L")
        
    except Exception as e:
        print(f"❌ Simulation failed: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n✅ ML-Enhanced PBPK demo complete!")

