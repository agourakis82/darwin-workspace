"""
Parent-Metabolite PBPK Models
Critical drugs with active metabolites

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-20
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple
import numpy as np


@dataclass
class MetaboliteProperties:
    """Properties of drug metabolites"""
    name: str
    formation_pathway: str  # CYP enzyme
    fm_parent: float  # Fraction of parent drug forming this metabolite
    activity_ratio: float  # Potency relative to parent (1.0 = equal)
    CL: float  # Clearance (L/h)
    Vd: float  # Volume of distribution (L/kg)
    

class ParentMetaboliteDatabase:
    """
    Database of parent-metabolite relationships
    
    Based on:
    - Zanger & Schwab (Pharmacol Ther 2013) - CYP drug interactions
    - FDA drug labels (clinical pharmacology sections)
    - Micromedex DrugDex
    """
    
    @staticmethod
    def get_metabolites() -> Dict[str, List[MetaboliteProperties]]:
        """
        Returns metabolite information for drugs with active metabolites
        
        Selection criteria:
        1. Metabolite contributes >20% of total pharmacological activity
        2. Metabolite has different PK properties than parent
        3. Clinically relevant (affects dosing or DDI)
        """
        
        return {
            # 1. SSRIs
            "Fluoxetine": [
                MetaboliteProperties(
                    name="Norfluoxetine",
                    formation_pathway="CYP2D6",
                    fm_parent=0.95,  # Almost complete conversion
                    activity_ratio=0.8,  # 80% as potent as fluoxetine
                    CL=15.0,  # Much longer t½ than parent (7-15 days)
                    Vd=35.0
                )
            ],
            
            "Sertraline": [
                MetaboliteProperties(
                    name="Desmethylsertraline",
                    formation_pathway="CYP2C19",
                    fm_parent=0.85,
                    activity_ratio=0.15,  # Significantly less potent
                    CL=25.0,
                    Vd=20.0
                )
            ],
            
            # 2. Opioids (CRITICAL - prodrugs!)
            "Codeine": [
                MetaboliteProperties(
                    name="Morphine",
                    formation_pathway="CYP2D6",
                    fm_parent=0.10,  # Only 10% converted
                    activity_ratio=10.0,  # 10x MORE potent!
                    CL=60.0,  # Rapid glucuronidation
                    Vd=3.5
                )
            ],
            
            "Tramadol": [
                MetaboliteProperties(
                    name="O-desmethyltramadol (M1)",
                    formation_pathway="CYP2D6",
                    fm_parent=0.20,
                    activity_ratio=4.0,  # 4x more potent at μ-opioid receptor
                    CL=45.0,
                    Vd=2.8
                )
            ],
            
            "Oxycodone": [
                MetaboliteProperties(
                    name="Oxymorphone",
                    formation_pathway="CYP2D6",
                    fm_parent=0.10,
                    activity_ratio=3.0,  # 3x more potent
                    CL=50.0,
                    Vd=2.5
                )
            ],
            
            # 3. Antiplatelet (CRITICAL!)
            "Clopidogrel": [
                MetaboliteProperties(
                    name="Clopidogrel active metabolite",
                    formation_pathway="CYP2C19",  # CRITICAL: CYP2C19 PM = no effect!
                    fm_parent=0.85,  # Prodrug - parent is INACTIVE
                    activity_ratio=100.0,  # Parent has NO activity
                    CL=150.0,  # Very short t½ (~30 min)
                    Vd=0.5
                )
            ],
            
            # 4. Benzodiazepines
            "Diazepam": [
                MetaboliteProperties(
                    name="Desmethyldiazepam (Nordiazepam)",
                    formation_pathway="CYP2C19",
                    fm_parent=0.50,
                    activity_ratio=0.8,  # Almost equipotent
                    CL=0.5,  # VERY long t½ (50-100h)
                    Vd=1.5
                ),
                MetaboliteProperties(
                    name="Temazepam",
                    formation_pathway="CYP3A4",
                    fm_parent=0.20,
                    activity_ratio=0.7,
                    CL=12.0,
                    Vd=1.2
                )
            ],
            
            # 5. Antidepressants (TCAs)
            "Amitriptyline": [
                MetaboliteProperties(
                    name="Nortriptyline",
                    formation_pathway="CYP2C19",
                    fm_parent=0.60,
                    activity_ratio=1.2,  # Actually MORE potent!
                    CL=35.0,
                    Vd=18.0
                )
            ],
            
            "Imipramine": [
                MetaboliteProperties(
                    name="Desipramine",
                    formation_pathway="CYP2C19",
                    fm_parent=0.70,
                    activity_ratio=1.0,  # Equipotent
                    CL=40.0,
                    Vd=20.0
                )
            ],
            
            # 6. Antipsychotics
            "Risperidone": [
                MetaboliteProperties(
                    name="9-hydroxyrisperidone (Paliperidone)",
                    formation_pathway="CYP2D6",
                    fm_parent=0.80,
                    activity_ratio=1.0,  # Equipotent (paliperidone is marketed separately!)
                    CL=8.0,
                    Vd=7.0
                )
            ],
            
            # 7. Anticonvulsants
            "Carbamazepine": [
                MetaboliteProperties(
                    name="Carbamazepine-10,11-epoxide",
                    formation_pathway="CYP3A4",
                    fm_parent=0.40,
                    activity_ratio=0.5,  # Half as potent, but accumulates
                    CL=10.0,
                    Vd=1.5
                )
            ],
            
            # 8. Beta-blockers
            "Metoprolol": [
                MetaboliteProperties(
                    name="α-hydroxymetoprolol",
                    formation_pathway="CYP2D6",
                    fm_parent=0.30,
                    activity_ratio=0.1,  # Much less active
                    CL=80.0,
                    Vd=4.0
                )
            ],
        }
    
    @staticmethod
    def get_drug_list() -> List[str]:
        """Get list of drugs with active metabolites"""
        return list(ParentMetaboliteDatabase.get_metabolites().keys())
    
    @staticmethod
    def is_prodrug(drug: str) -> bool:
        """Check if drug is a prodrug (inactive parent)"""
        prodrugs = {
            "Codeine": True,  # Parent weak, metabolite strong
            "Tramadol": True,  # Parent weak, metabolite strong
            "Clopidogrel": True,  # Parent INACTIVE
            "Oxycodone": True,  # Parent active, but metabolite more potent
        }
        return prodrugs.get(drug, False)
    
    @staticmethod
    def get_critical_cyp(drug: str) -> str:
        """
        Get the CRITICAL CYP enzyme for this drug
        (i.e., the one where genetic variation has biggest impact)
        """
        metabolites = ParentMetaboliteDatabase.get_metabolites()
        if drug not in metabolites:
            return None
        
        # Return the pathway of the first (usually most important) metabolite
        return metabolites[drug][0].formation_pathway
    
    @staticmethod
    def get_pharmacogenomic_impact(drug: str, cyp_phenotype: str) -> Dict[str, float]:
        """
        Calculate impact of CYP phenotype on parent and metabolite exposure
        
        Args:
            drug: Drug name
            cyp_phenotype: "PM", "IM", "EM", or "UM"
        
        Returns:
            dict with 'parent_AUC_ratio' and 'metabolite_AUC_ratio'
        """
        
        critical_cyp = ParentMetaboliteDatabase.get_critical_cyp(drug)
        
        if critical_cyp is None:
            return {"parent_AUC_ratio": 1.0, "metabolite_AUC_ratio": 1.0}
        
        # CYP activity by phenotype (relative to EM)
        cyp_activity = {
            "PM": 0.0,   # No activity
            "IM": 0.5,   # 50% activity
            "EM": 1.0,   # Normal (reference)
            "UM": 2.5,   # 2.5x activity
        }
        
        activity = cyp_activity.get(cyp_phenotype, 1.0)
        
        # Get metabolite info
        metabolites = ParentMetaboliteDatabase.get_metabolites()[drug]
        primary_met = metabolites[0]
        
        # Calculate parent and metabolite exposure changes
        # Parent: inversely proportional to metabolism rate
        parent_ratio = 1.0 / (activity + 0.1) if activity > 0 else 10.0
        
        # Metabolite: directly proportional to formation rate
        metabolite_ratio = activity
        
        # For prodrugs, low metabolite = loss of efficacy
        if ParentMetaboliteDatabase.is_prodrug(drug):
            if activity < 0.5:
                # PM/IM on prodrug = MAJOR clinical concern
                return {
                    "parent_AUC_ratio": parent_ratio,
                    "metabolite_AUC_ratio": metabolite_ratio,
                    "clinical_impact": "CRITICAL - Reduced efficacy or failure",
                    "recommendation": "Consider alternative drug or increase dose"
                }
        
        return {
            "parent_AUC_ratio": parent_ratio,
            "metabolite_AUC_ratio": metabolite_ratio,
            "clinical_impact": "Monitor for efficacy/toxicity",
        }


def get_parent_metabolite_summary() -> str:
    """Generate summary report of parent-metabolite database"""
    
    db = ParentMetaboliteDatabase()
    drugs = db.get_drug_list()
    
    report = []
    report.append("="*80)
    report.append("PARENT-METABOLITE PBPK DATABASE")
    report.append("="*80)
    report.append(f"\nTotal drugs: {len(drugs)}")
    report.append(f"Total metabolites: {sum(len(db.get_metabolites()[d]) for d in drugs)}")
    report.append("\n" + "-"*80)
    
    for drug in drugs:
        metabolites = db.get_metabolites()[drug]
        critical_cyp = db.get_critical_cyp(drug)
        is_prodrug = db.is_prodrug(drug)
        
        report.append(f"\n{drug}:")
        report.append(f"  Critical CYP: {critical_cyp}")
        report.append(f"  Prodrug: {'YES ⚠️' if is_prodrug else 'No'}")
        
        for met in metabolites:
            report.append(f"\n  Metabolite: {met.name}")
            report.append(f"    Formation: {met.formation_pathway}")
            report.append(f"    fm: {met.fm_parent*100:.0f}%")
            report.append(f"    Activity: {met.activity_ratio*100:.0f}% of parent")
            report.append(f"    CL: {met.CL:.1f} L/h")
            report.append(f"    Vd: {met.Vd:.1f} L/kg")
    
    report.append("\n" + "="*80)
    report.append("PHARMACOGENOMIC EXAMPLES:")
    report.append("="*80)
    
    # Examples
    examples = [
        ("Codeine", "PM"),  # No morphine formation
        ("Clopidogrel", "PM"),  # No antiplatelet effect
        ("Tramadol", "UM"),  # Excessive opioid effect
    ]
    
    for drug, phenotype in examples:
        impact = db.get_pharmacogenomic_impact(drug, phenotype)
        report.append(f"\n{drug} + CYP2D6 {phenotype}:")
        report.append(f"  Parent AUC: {impact['parent_AUC_ratio']:.2f}x")
        report.append(f"  Metabolite AUC: {impact['metabolite_AUC_ratio']:.2f}x")
        if 'clinical_impact' in impact:
            report.append(f"  Impact: {impact['clinical_impact']}")
        if 'recommendation' in impact:
            report.append(f"  ⚠️  {impact['recommendation']}")
    
    report.append("\n" + "="*80)
    
    return "\n".join(report)


if __name__ == "__main__":
    print(get_parent_metabolite_summary())

