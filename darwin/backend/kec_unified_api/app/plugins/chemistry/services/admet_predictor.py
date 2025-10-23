"""
ADMET Predictor Service - REAL IMPLEMENTATION
Predicts Absorption, Distribution, Metabolism, Excretion, and Toxicity

Uses RDKit + rules-based models + empirical correlations
For production, would integrate ML models (DeepChem, ChemProp)
"""

import logging
import math
from typing import Dict, Optional, List
import numpy as np

try:
    from rdkit import Chem
    from rdkit.Chem import Descriptors, Crippen, Lipinski, rdMolDescriptors
    from rdkit.Chem import Fragments
    RDKIT_AVAILABLE = True
except ImportError:
    RDKIT_AVAILABLE = False

from .molecular_properties import MolecularPropertiesService

logger = logging.getLogger(__name__)


class ADMETPredictorService:
    """
    Service for predicting ADMET properties
    """

    def __init__(self):
        """Initialize ADMET predictor"""
        if not RDKIT_AVAILABLE:
            logger.warning("RDKit not available - ADMET predictions will be limited")

        self.rdkit_available = RDKIT_AVAILABLE
        self.mol_props = MolecularPropertiesService()

    def _smiles_to_mol(self, smiles: str) -> object:
        """Convert SMILES to RDKit mol"""
        if not self.rdkit_available:
            raise RuntimeError("RDKit not available")

        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            raise ValueError(f"Invalid SMILES: {smiles}")
        return mol

    # =================================================================
    # ABSORPTION
    # =================================================================

    def predict_absorption(self, smiles: str) -> Dict[str, float]:
        """
        Predict absorption properties

        Returns:
            Dict with:
            - human_intestinal_absorption (HIA): probability 0-1
            - caco2_permeability: log Papp in cm/s
            - bioavailability: estimated oral bioavailability 0-1
            - p_glycoprotein_substrate: probability 0-1
        """
        mol = self._smiles_to_mol(smiles)

        # Get molecular properties
        mw = Descriptors.MolWt(mol)
        logp = Crippen.MolLogP(mol)
        tpsa = Descriptors.TPSA(mol)
        hbd = Descriptors.NumHDonors(mol)
        hba = Descriptors.NumHAcceptors(mol)
        rotatable = Descriptors.NumRotatableBonds(mol)

        # Human Intestinal Absorption (HIA)
        # Based on Lipinski + additional rules
        hia = 1.0
        if mw > 500: hia *= 0.7
        if tpsa > 140: hia *= 0.6
        if logp > 5: hia *= 0.8
        if rotatable > 10: hia *= 0.7
        hia = max(0.0, min(1.0, hia))

        # Caco-2 Permeability (log Papp)
        # Empirical correlation from literature
        # log Papp = a*logP + b*TPSA + c*MW + d
        log_papp = (0.4 * logp) - (0.01 * tpsa) - (0.0005 * mw) - 4.5

        # Bioavailability Score
        # Based on multiple factors
        bioavail = 1.0
        if mw > 500: bioavail *= 0.5
        if logp < -0.4 or logp > 5.6: bioavail *= 0.6
        if tpsa > 140: bioavail *= 0.4
        if hbd > 5: bioavail *= 0.5
        if hba > 10: bioavail *= 0.5
        if rotatable > 10: bioavail *= 0.6
        bioavail = max(0.0, min(1.0, bioavail))

        # P-glycoprotein substrate prediction
        # Heuristic based on MW and logP
        pgp_score = 0.0
        if mw > 400: pgp_score += 0.3
        if logp > 3: pgp_score += 0.3
        if tpsa < 80: pgp_score += 0.2
        if rotatable > 8: pgp_score += 0.2
        pgp_substrate = min(1.0, pgp_score)

        return {
            "human_intestinal_absorption": round(hia, 3),
            "caco2_permeability": round(log_papp, 3),
            "bioavailability": round(bioavail, 3),
            "p_glycoprotein_substrate": round(pgp_substrate, 3)
        }

    # =================================================================
    # DISTRIBUTION
    # =================================================================

    def predict_distribution(self, smiles: str) -> Dict[str, float]:
        """
        Predict distribution properties

        Returns:
            Dict with:
            - vd: volume of distribution (L/kg)
            - plasma_protein_binding: percentage bound (0-100)
            - bbb_permeability: blood-brain barrier permeability score (0-1)
            - logd: distribution coefficient at pH 7.4
        """
        mol = self._smiles_to_mol(smiles)

        mw = Descriptors.MolWt(mol)
        logp = Crippen.MolLogP(mol)
        tpsa = Descriptors.TPSA(mol)
        hba = Descriptors.NumHAcceptors(mol)

        # Volume of Distribution (Vd)
        # Empirical formula from Lombardo et al.
        log_vd = 0.5 * logp - 0.3  # Simplified
        vd = 10 ** log_vd

        # Plasma Protein Binding (PPB)
        # Correlation with lipophilicity
        ppb = 0.0
        if logp > 0:
            ppb = min(99.5, 20 * logp + 50)
        else:
            ppb = max(10.0, 50 + 10 * logp)

        # Blood-Brain Barrier (BBB) Permeability
        # Based on TPSA and MW
        bbb_score = 1.0
        if tpsa > 90: bbb_score *= 0.3
        if mw > 450: bbb_score *= 0.4
        if hba > 5: bbb_score *= 0.5
        if logp < 1 or logp > 4: bbb_score *= 0.6
        bbb_permeability = max(0.0, min(1.0, bbb_score))

        # LogD at pH 7.4 (approximation)
        # For neutral molecules, logD ≈ logP
        # For ionizable, would need pKa calculation
        logd = logp  # Simplified

        return {
            "vd": round(vd, 2),
            "plasma_protein_binding": round(ppb, 1),
            "bbb_permeability": round(bbb_permeability, 3),
            "logd": round(logd, 2)
        }

    # =================================================================
    # METABOLISM
    # =================================================================

    def predict_metabolism(self, smiles: str) -> Dict[str, any]:
        """
        Predict metabolism properties

        Returns:
            Dict with:
            - cyp450_substrate: dict of CYP isoforms and probability
            - cyp450_inhibitor: dict of CYP isoforms and probability
            - half_life: estimated half-life in hours
            - clearance: hepatic clearance score (0-1)
        """
        mol = self._smiles_to_mol(smiles)

        mw = Descriptors.MolWt(mol)
        logp = Crippen.MolLogP(mol)
        aromatic_rings = Descriptors.NumAromaticRings(mol)

        # CYP450 Substrate Prediction (simplified rules)
        cyp_substrate = {
            "CYP3A4": self._predict_cyp3a4_substrate(mol),
            "CYP2D6": self._predict_cyp2d6_substrate(mol),
            "CYP2C9": self._predict_cyp2c9_substrate(mol),
            "CYP2C19": self._predict_cyp2c19_substrate(mol),
            "CYP1A2": self._predict_cyp1a2_substrate(mol)
        }

        # CYP450 Inhibitor Prediction
        cyp_inhibitor = {
            "CYP3A4": 0.5 if logp > 3 and aromatic_rings >= 2 else 0.2,
            "CYP2D6": 0.4 if mw > 300 and logp > 2 else 0.1,
            "CYP2C9": 0.3 if aromatic_rings >= 1 else 0.1,
            "CYP2C19": 0.3,
            "CYP1A2": 0.4 if aromatic_rings >= 2 else 0.1
        }

        # Half-life estimation (very rough)
        # Based on MW and logP
        if mw < 300:
            half_life = 2 + (logp * 0.5)
        elif mw < 500:
            half_life = 4 + (logp * 0.8)
        else:
            half_life = 8 + (logp * 1.2)

        # Clearance score (0=slow, 1=fast)
        clearance = 1.0 / (1.0 + math.exp(-0.01 * (mw - 400)))

        return {
            "cyp450_substrate": {k: round(v, 3) for k, v in cyp_substrate.items()},
            "cyp450_inhibitor": {k: round(v, 3) for k, v in cyp_inhibitor.items()},
            "half_life": round(half_life, 1),
            "clearance": round(clearance, 3)
        }

    def _predict_cyp3a4_substrate(self, mol) -> float:
        """Predict CYP3A4 substrate probability"""
        mw = Descriptors.MolWt(mol)
        logp = Crippen.MolLogP(mol)

        score = 0.3
        if 300 < mw < 700: score += 0.3
        if 2 < logp < 5: score += 0.3
        if Descriptors.NumAromaticRings(mol) >= 2: score += 0.1

        return min(1.0, score)

    def _predict_cyp2d6_substrate(self, mol) -> float:
        """Predict CYP2D6 substrate probability"""
        # CYP2D6 prefers basic nitrogen-containing compounds
        n_count = sum(1 for atom in mol.GetAtoms() if atom.GetSymbol() == 'N')

        score = 0.2
        if n_count >= 1: score += 0.4
        if Crippen.MolLogP(mol) > 1: score += 0.2

        return min(1.0, score)

    def _predict_cyp2c9_substrate(self, mol) -> float:
        """Predict CYP2C9 substrate probability"""
        # CYP2C9 prefers acidic compounds
        aromatic = Descriptors.NumAromaticRings(mol)

        score = 0.2
        if aromatic >= 1: score += 0.3
        if Descriptors.MolWt(mol) < 400: score += 0.2

        return min(1.0, score)

    def _predict_cyp2c19_substrate(self, mol) -> float:
        """Predict CYP2C19 substrate probability"""
        return 0.3  # Baseline

    def _predict_cyp1a2_substrate(self, mol) -> float:
        """Predict CYP1A2 substrate probability"""
        aromatic = Descriptors.NumAromaticRings(mol)

        score = 0.2
        if aromatic >= 2: score += 0.4

        return min(1.0, score)

    # =================================================================
    # EXCRETION
    # =================================================================

    def predict_excretion(self, smiles: str) -> Dict[str, float]:
        """
        Predict excretion properties

        Returns:
            Dict with:
            - clearance: total body clearance (L/h/kg)
            - renal_clearance: renal clearance fraction (0-1)
            - half_life: elimination half-life (hours)
        """
        mol = self._smiles_to_mol(smiles)

        mw = Descriptors.MolWt(mol)
        logp = Crippen.MolLogP(mol)

        # Total clearance (empirical)
        clearance = 15.0 / (1.0 + math.exp(0.005 * (mw - 400)))

        # Renal clearance fraction
        # Lower logP = more hydrophilic = more renal excretion
        if logp < 0:
            renal_fraction = 0.7
        elif logp < 2:
            renal_fraction = 0.4
        else:
            renal_fraction = 0.2

        # Half-life (simplified)
        half_life = 5.0 + (mw / 100) - logp

        return {
            "clearance": round(clearance, 2),
            "renal_clearance": round(renal_fraction, 2),
            "half_life": round(max(0.5, half_life), 1)
        }

    # =================================================================
    # TOXICITY
    # =================================================================

    def predict_toxicity(self, smiles: str) -> Dict[str, any]:
        """
        Predict toxicity properties

        Returns:
            Dict with:
            - ld50: acute toxicity (mg/kg, oral rat)
            - ames_mutagenicity: probability (0-1)
            - carcinogenicity: probability (0-1)
            - herg_inhibition: probability (0-1)
            - hepatotoxicity: probability (0-1)
        """
        mol = self._smiles_to_mol(smiles)

        mw = Descriptors.MolWt(mol)
        logp = Crippen.MolLogP(mol)

        # LD50 estimation (oral rat, mg/kg)
        # Empirical correlation
        log_ld50 = 3.5 - (0.2 * logp) + (0.001 * mw)
        ld50 = 10 ** log_ld50

        # Ames mutagenicity (structural alerts)
        ames_score = self._check_mutagenic_alerts(mol)

        # Carcinogenicity
        # Rough heuristic
        carcinogenic_score = 0.1
        if ames_score > 0.5: carcinogenic_score += 0.3
        if Descriptors.NumAromaticRings(mol) >= 3: carcinogenic_score += 0.2

        # hERG inhibition (cardiotoxicity)
        # Larger, lipophilic molecules more likely
        herg_score = 0.0
        if mw > 300: herg_score += 0.2
        if logp > 3: herg_score += 0.3
        if Descriptors.NumAromaticRings(mol) >= 2: herg_score += 0.2

        # Hepatotoxicity
        hepatotox_score = 0.1
        if logp > 3: hepatotox_score += 0.2
        if mw > 500: hepatotox_score += 0.2

        return {
            "ld50": round(ld50, 1),
            "ames_mutagenicity": round(min(1.0, ames_score), 3),
            "carcinogenicity": round(min(1.0, carcinogenic_score), 3),
            "herg_inhibition": round(min(1.0, herg_score), 3),
            "hepatotoxicity": round(min(1.0, hepatotox_score), 3)
        }

    def _check_mutagenic_alerts(self, mol) -> float:
        """Check for known mutagenic structural alerts"""
        score = 0.0

        # Aromatic amines
        if Fragments.fr_Ar_NH(mol) > 0: score += 0.3

        # Nitro groups
        if Fragments.fr_nitro(mol) > 0: score += 0.4

        # Epoxides
        if Fragments.fr_epoxide(mol) > 0: score += 0.5

        # Halogens on aromatic rings
        if Fragments.fr_halogen(mol) > 0 and Descriptors.NumAromaticRings(mol) > 0:
            score += 0.2

        return min(1.0, score)

    # =================================================================
    # COMPREHENSIVE
    # =================================================================

    def predict_comprehensive(self, smiles: str) -> Dict[str, any]:
        """
        Predict all ADMET properties

        Returns:
            Comprehensive ADMET profile with overall score
        """
        absorption = self.predict_absorption(smiles)
        distribution = self.predict_distribution(smiles)
        metabolism = self.predict_metabolism(smiles)
        excretion = self.predict_excretion(smiles)
        toxicity = self.predict_toxicity(smiles)

        # Calculate overall drug-likeness score
        # Higher is better (0-1)
        overall_score = (
            absorption["human_intestinal_absorption"] * 0.25 +
            absorption["bioavailability"] * 0.25 +
            (1 - toxicity["ames_mutagenicity"]) * 0.2 +
            (1 - toxicity["carcinogenicity"]) * 0.15 +
            (1 - toxicity["herg_inhibition"]) * 0.15
        )

        return {
            "absorption": absorption,
            "distribution": distribution,
            "metabolism": metabolism,
            "excretion": excretion,
            "toxicity": toxicity,
            "overall_score": round(overall_score, 3)
        }


# Singleton instance
_admet_predictor = None

def get_admet_predictor() -> ADMETPredictorService:
    """Get singleton instance of ADMETPredictorService"""
    global _admet_predictor
    if _admet_predictor is None:
        _admet_predictor = ADMETPredictorService()
    return _admet_predictor
