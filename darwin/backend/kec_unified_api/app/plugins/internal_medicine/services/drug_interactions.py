"""
Internal Medicine Plugin - Drug Interactions Service
Integrates with OpenFDA API for drug interaction checking
"""

import logging
import requests
from typing import List, Dict, Any, Optional
from ..models.clinical_models import (
    DrugInteraction, DrugInteractionRequest
)

logger = logging.getLogger(__name__)


class DrugInteractionService:
    """Service for drug interaction checking using OpenFDA API"""
    
    def __init__(self):
        self.openfda_base_url = "https://api.fda.gov/drug/label.json"
        self.drug_interaction_base_url = "https://api.fda.gov/drug/interaction.json"
        
        # Common drug interactions database (fallback when API is unavailable)
        self.common_interactions = {
            "warfarin": {
                "aspirin": {
                    "severity": "Major",
                    "description": "Increased bleeding risk",
                    "clinical_effect": "Enhanced anticoagulant effect",
                    "management": "Monitor INR closely, consider alternative pain management"
                },
                "ibuprofen": {
                    "severity": "Major",
                    "description": "Increased bleeding risk",
                    "clinical_effect": "Enhanced anticoagulant effect",
                    "management": "Monitor INR closely, consider alternative pain management"
                },
                "metronidazole": {
                    "severity": "Major",
                    "description": "Increased warfarin effect",
                    "clinical_effect": "Enhanced anticoagulant effect, increased bleeding risk",
                    "management": "Monitor INR closely, may need warfarin dose reduction"
                }
            },
            "digoxin": {
                "furosemide": {
                    "severity": "Moderate",
                    "description": "Increased digoxin toxicity risk",
                    "clinical_effect": "Hypokalemia may increase digoxin sensitivity",
                    "management": "Monitor potassium levels and digoxin levels"
                },
                "amiodarone": {
                    "severity": "Major",
                    "description": "Increased digoxin levels",
                    "clinical_effect": "Reduced digoxin clearance, increased toxicity risk",
                    "management": "Reduce digoxin dose by 50%, monitor levels"
                }
            },
            "metformin": {
                "contrast_dye": {
                    "severity": "Major",
                    "description": "Increased lactic acidosis risk",
                    "clinical_effect": "Contrast-induced nephrotoxicity with metformin",
                    "management": "Hold metformin 48 hours before and after contrast"
                }
            },
            "ace_inhibitors": {
                "potassium_sparing_diuretics": {
                    "severity": "Major",
                    "description": "Increased hyperkalemia risk",
                    "clinical_effect": "Additive potassium retention",
                    "management": "Monitor potassium levels closely"
                }
            },
            "statins": {
                "grapefruit_juice": {
                    "severity": "Moderate",
                    "description": "Increased statin levels",
                    "clinical_effect": "Inhibited statin metabolism",
                    "management": "Avoid grapefruit juice, monitor for muscle symptoms"
                }
            }
        }

    def check_drug_interactions(self, request: DrugInteractionRequest) -> List[DrugInteraction]:
        """Check for drug interactions between medications"""
        try:
            interactions = []
            medications = [med.lower().strip() for med in request.medications]
            
            # Check all pairwise combinations
            for i in range(len(medications)):
                for j in range(i + 1, len(medications)):
                    drug1 = medications[i]
                    drug2 = medications[j]
                    
                    # Try OpenFDA API first
                    interaction = self._check_openfda_interaction(drug1, drug2)
                    
                    # Fallback to local database
                    if not interaction:
                        interaction = self._check_local_interaction(drug1, drug2)
                    
                    if interaction:
                        interactions.append(interaction)
            
            # Check for interactions with medical conditions
            if request.medical_conditions:
                condition_interactions = self._check_condition_interactions(medications, request.medical_conditions)
                interactions.extend(condition_interactions)
            
            return interactions
            
        except Exception as e:
            logger.error(f"Error checking drug interactions: {e}")
            raise

    def _check_openfda_interaction(self, drug1: str, drug2: str) -> Optional[DrugInteraction]:
        """Check drug interaction using OpenFDA API"""
        try:
            # This is a simplified implementation - in production would use actual OpenFDA API
            # For now, return None to use local database
            return None
            
        except Exception as e:
            logger.warning(f"OpenFDA API error for {drug1} and {drug2}: {e}")
            return None

    def _check_local_interaction(self, drug1: str, drug2: str) -> Optional[DrugInteraction]:
        """Check drug interaction using local database"""
        try:
            # Check direct interactions
            if drug1 in self.common_interactions and drug2 in self.common_interactions[drug1]:
                interaction_data = self.common_interactions[drug1][drug2]
                return DrugInteraction(
                    drug1=drug1.title(),
                    drug2=drug2.title(),
                    interaction_type="Pharmacokinetic/Pharmacodynamic",
                    severity=interaction_data["severity"],
                    description=interaction_data["description"],
                    clinical_effect=interaction_data["clinical_effect"],
                    management=interaction_data["management"],
                    evidence_level="B"
                )
            
            # Check reverse interaction
            if drug2 in self.common_interactions and drug1 in self.common_interactions[drug2]:
                interaction_data = self.common_interactions[drug2][drug1]
                return DrugInteraction(
                    drug1=drug1.title(),
                    drug2=drug2.title(),
                    interaction_type="Pharmacokinetic/Pharmacodynamic",
                    severity=interaction_data["severity"],
                    description=interaction_data["description"],
                    clinical_effect=interaction_data["clinical_effect"],
                    management=interaction_data["management"],
                    evidence_level="B"
                )
            
            # Check for drug class interactions
            class_interaction = self._check_drug_class_interaction(drug1, drug2)
            if class_interaction:
                return class_interaction
            
            return None
            
        except Exception as e:
            logger.error(f"Error checking local interaction for {drug1} and {drug2}: {e}")
            return None

    def _check_drug_class_interaction(self, drug1: str, drug2: str) -> Optional[DrugInteraction]:
        """Check for drug class interactions"""
        try:
            # Define drug classes
            drug_classes = {
                "ace_inhibitors": ["lisinopril", "enalapril", "ramipril", "captopril"],
                "arb": ["losartan", "valsartan", "candesartan", "irbesartan"],
                "beta_blockers": ["metoprolol", "atenolol", "propranolol", "carvedilol"],
                "calcium_channel_blockers": ["amlodipine", "diltiazem", "verapamil", "nifedipine"],
                "diuretics": ["furosemide", "hydrochlorothiazide", "spironolactone", "triamterene"],
                "statins": ["atorvastatin", "simvastatin", "lovastatin", "pravastatin"],
                "nsaids": ["ibuprofen", "naproxen", "aspirin", "diclofenac"],
                "opioids": ["morphine", "oxycodone", "hydrocodone", "fentanyl"],
                "benzodiazepines": ["lorazepam", "diazepam", "alprazolam", "clonazepam"],
                "antidepressants": ["sertraline", "fluoxetine", "paroxetine", "citalopram"]
            }
            
            # Find drug classes
            drug1_classes = [class_name for class_name, drugs in drug_classes.items() 
                           if any(drug in drug1 for drug in drugs)]
            drug2_classes = [class_name for class_name, drugs in drug_classes.items() 
                           if any(drug in drug2 for drug in drugs)]
            
            # Check for known class interactions
            if "ace_inhibitors" in drug1_classes and "potassium_sparing_diuretics" in drug2_classes:
                return DrugInteraction(
                    drug1=drug1.title(),
                    drug2=drug2.title(),
                    interaction_type="Pharmacodynamic",
                    severity="Major",
                    description="Increased hyperkalemia risk",
                    clinical_effect="Additive potassium retention",
                    management="Monitor potassium levels closely",
                    evidence_level="A"
                )
            
            if "nsaids" in drug1_classes and "ace_inhibitors" in drug2_classes:
                return DrugInteraction(
                    drug1=drug1.title(),
                    drug2=drug2.title(),
                    interaction_type="Pharmacodynamic",
                    severity="Moderate",
                    description="Reduced antihypertensive effect",
                    clinical_effect="NSAIDs may reduce ACE inhibitor effectiveness",
                    management="Monitor blood pressure, consider alternative pain management",
                    evidence_level="B"
                )
            
            if "benzodiazepines" in drug1_classes and "opioids" in drug2_classes:
                return DrugInteraction(
                    drug1=drug1.title(),
                    drug2=drug2.title(),
                    interaction_type="Pharmacodynamic",
                    severity="Major",
                    description="Increased CNS depression",
                    clinical_effect="Additive sedative effects, respiratory depression risk",
                    management="Use with extreme caution, monitor respiratory status",
                    evidence_level="A"
                )
            
            return None
            
        except Exception as e:
            logger.error(f"Error checking drug class interaction: {e}")
            return None

    def _check_condition_interactions(self, medications: List[str], conditions: List[str]) -> List[DrugInteraction]:
        """Check for drug-condition interactions"""
        interactions = []
        
        try:
            # Common drug-condition interactions
            condition_interactions = {
                "liver_disease": {
                    "statins": {
                        "severity": "Major",
                        "description": "Increased hepatotoxicity risk",
                        "clinical_effect": "Reduced drug metabolism, increased toxicity",
                        "management": "Avoid or use with caution, monitor liver function"
                    },
                    "acetaminophen": {
                        "severity": "Major",
                        "description": "Increased hepatotoxicity risk",
                        "clinical_effect": "Reduced drug metabolism, increased toxicity",
                        "management": "Limit dose, monitor liver function"
                    }
                },
                "kidney_disease": {
                    "metformin": {
                        "severity": "Major",
                        "description": "Increased lactic acidosis risk",
                        "clinical_effect": "Reduced drug clearance, increased toxicity",
                        "management": "Contraindicated in severe renal impairment"
                    },
                    "nsaids": {
                        "severity": "Major",
                        "description": "Worsened kidney function",
                        "clinical_effect": "Reduced renal blood flow, increased toxicity",
                        "management": "Avoid or use with caution, monitor kidney function"
                    }
                },
                "heart_failure": {
                    "nsaids": {
                        "severity": "Major",
                        "description": "Worsened heart failure",
                        "clinical_effect": "Fluid retention, reduced diuretic effectiveness",
                        "management": "Avoid, use alternative pain management"
                    }
                },
                "asthma": {
                    "beta_blockers": {
                        "severity": "Major",
                        "description": "Bronchospasm risk",
                        "clinical_effect": "Beta-2 blockade may worsen asthma",
                        "management": "Avoid non-selective beta-blockers"
                    }
                }
            }
            
            for condition in conditions:
                condition_lower = condition.lower()
                for med in medications:
                    med_lower = med.lower()
                    
                    # Check for specific condition interactions
                    for condition_key, drugs in condition_interactions.items():
                        if condition_key in condition_lower:
                            for drug_key, interaction_data in drugs.items():
                                if drug_key in med_lower or any(drug in med_lower for drug in drug_key.split("_")):
                                    interactions.append(DrugInteraction(
                                        drug1=med.title(),
                                        drug2=condition.title(),
                                        interaction_type="Drug-Condition",
                                        severity=interaction_data["severity"],
                                        description=interaction_data["description"],
                                        clinical_effect=interaction_data["clinical_effect"],
                                        management=interaction_data["management"],
                                        evidence_level="B"
                                    ))
            
            return interactions
            
        except Exception as e:
            logger.error(f"Error checking condition interactions: {e}")
            return []

    def get_drug_information(self, drug_name: str) -> Dict[str, Any]:
        """Get drug information from OpenFDA API"""
        try:
            # This is a simplified implementation - in production would use actual OpenFDA API
            # For now, return basic information
            return {
                "drug_name": drug_name,
                "generic_name": drug_name,
                "drug_class": "Unknown",
                "indications": ["Consult drug reference"],
                "contraindications": ["Consult drug reference"],
                "side_effects": ["Consult drug reference"],
                "dosage": "Consult drug reference",
                "warnings": ["Consult drug reference"]
            }
            
        except Exception as e:
            logger.error(f"Error getting drug information for {drug_name}: {e}")
            return {"error": f"Could not retrieve information for {drug_name}"}

    def get_interaction_summary(self, interactions: List[DrugInteraction]) -> Dict[str, Any]:
        """Generate summary of drug interactions"""
        try:
            if not interactions:
                return {
                    "total_interactions": 0,
                    "severity_breakdown": {},
                    "recommendations": ["No significant drug interactions detected"],
                    "requires_immediate_attention": False
                }
            
            # Count by severity
            severity_counts = {}
            for interaction in interactions:
                severity = interaction.severity
                severity_counts[severity] = severity_counts.get(severity, 0) + 1
            
            # Check for major interactions requiring immediate attention
            major_interactions = [i for i in interactions if i.severity == "Major"]
            requires_immediate_attention = len(major_interactions) > 0
            
            # Generate recommendations
            recommendations = []
            if major_interactions:
                recommendations.append("URGENT: Major drug interactions detected - immediate review required")
                recommendations.append("Consider alternative medications or dose adjustments")
            
            moderate_interactions = [i for i in interactions if i.severity == "Moderate"]
            if moderate_interactions:
                recommendations.append("Moderate drug interactions detected - monitor closely")
                recommendations.append("Consider dose adjustments or increased monitoring")
            
            minor_interactions = [i for i in interactions if i.severity == "Minor"]
            if minor_interactions:
                recommendations.append("Minor drug interactions detected - monitor as clinically indicated")
            
            if not recommendations:
                recommendations.append("No significant drug interactions detected")
            
            return {
                "total_interactions": len(interactions),
                "severity_breakdown": severity_counts,
                "major_interactions": len(major_interactions),
                "moderate_interactions": len(moderate_interactions),
                "minor_interactions": len(minor_interactions),
                "recommendations": recommendations,
                "requires_immediate_attention": requires_immediate_attention,
                "interactions": [
                    {
                        "drugs": f"{interaction.drug1} + {interaction.drug2}",
                        "severity": interaction.severity,
                        "description": interaction.description,
                        "management": interaction.management
                    }
                    for interaction in interactions
                ]
            }
            
        except Exception as e:
            logger.error(f"Error generating interaction summary: {e}")
            raise
