"""
Medical Imaging Interpretation Service for Internal Medicine Plugin

This service provides AI-powered medical imaging analysis and interpretation
for various imaging modalities including X-ray, CT, MRI, and ultrasound.
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import re
from datetime import datetime
import base64
import io

logger = logging.getLogger(__name__)

class ImagingModality(Enum):
    """Medical imaging modalities"""
    XRAY = "xray"
    CT = "ct"
    MRI = "mri"
    ULTRASOUND = "ultrasound"
    MAMMOGRAPHY = "mammography"
    NUCLEAR_MEDICINE = "nuclear_medicine"
    PET = "pet"
    SPECT = "spect"

class FindingSeverity(Enum):
    """Finding severity levels"""
    NORMAL = "normal"
    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"
    CRITICAL = "critical"

class FindingUrgency(Enum):
    """Finding urgency levels"""
    ROUTINE = "routine"
    URGENT = "urgent"
    EMERGENT = "emergent"
    STAT = "stat"

@dataclass
class ImagingFinding:
    """Medical imaging finding"""
    finding_name: str
    location: str
    severity: FindingSeverity
    urgency: FindingUrgency
    description: str
    measurements: Dict[str, float]
    confidence_score: float
    differential_diagnosis: List[str]
    recommendations: List[str]

@dataclass
class ImagingReport:
    """Complete imaging report"""
    study_id: str
    modality: ImagingModality
    body_part: str
    technique: str
    findings: List[ImagingFinding]
    impression: str
    recommendations: List[str]
    quality_assessment: Dict[str, Any]
    timestamp: datetime

class ImagingInterpreterService:
    """Service for interpreting medical imaging"""
    
    def __init__(self):
        self.imaging_templates = self._initialize_imaging_templates()
        self.normal_variants = self._initialize_normal_variants()
        self.pathological_patterns = self._initialize_pathological_patterns()
        self.measurement_standards = self._initialize_measurement_standards()
        self.quality_criteria = self._initialize_quality_criteria()
        
    def _initialize_imaging_templates(self) -> Dict[str, Dict[str, Any]]:
        """Initialize imaging interpretation templates"""
        return {
            "chest_xray": {
                "anatomy": ["lungs", "heart", "mediastinum", "pleura", "bones"],
                "normal_findings": [
                    "Clear lung fields bilaterally",
                    "Normal cardiac silhouette",
                    "Normal mediastinal contours",
                    "No pleural effusion",
                    "No pneumothorax"
                ],
                "abnormal_patterns": {
                    "consolidation": {
                        "description": "Dense, homogeneous opacity",
                        "differential": ["pneumonia", "atelectasis", "mass", "edema"],
                        "measurements": ["opacity_size", "involvement_percentage"]
                    },
                    "nodule": {
                        "description": "Round or oval opacity <3cm",
                        "differential": ["benign_nodule", "malignancy", "infection", "granuloma"],
                        "measurements": ["diameter", "location_x", "location_y"]
                    },
                    "effusion": {
                        "description": "Fluid in pleural space",
                        "differential": ["transudate", "exudate", "hemothorax", "empyema"],
                        "measurements": ["fluid_level", "volume_estimate"]
                    }
                }
            },
            "chest_ct": {
                "anatomy": ["lungs", "heart", "mediastinum", "pleura", "bones", "vessels"],
                "normal_findings": [
                    "Normal lung parenchyma",
                    "Normal mediastinal structures",
                    "No lymphadenopathy",
                    "Normal cardiac chambers",
                    "No pleural abnormalities"
                ],
                "abnormal_patterns": {
                    "ground_glass": {
                        "description": "Hazy increased attenuation",
                        "differential": ["pneumonia", "edema", "fibrosis", "drug_reaction"],
                        "measurements": ["involvement_percentage", "distribution"]
                    },
                    "mass": {
                        "description": "Solid opacity >3cm",
                        "differential": ["primary_cancer", "metastasis", "infection", "benign_tumor"],
                        "measurements": ["diameter", "volume", "density"]
                    },
                    "lymphadenopathy": {
                        "description": "Enlarged lymph nodes",
                        "differential": ["infection", "malignancy", "sarcoidosis", "lymphoma"],
                        "measurements": ["short_axis_diameter", "location"]
                    }
                }
            },
            "brain_mri": {
                "anatomy": ["cerebrum", "cerebellum", "brainstem", "ventricles", "vessels"],
                "normal_findings": [
                    "Normal brain parenchyma",
                    "Normal ventricular system",
                    "No mass effect",
                    "Normal white matter",
                    "No acute infarct"
                ],
                "abnormal_patterns": {
                    "infarct": {
                        "description": "Restricted diffusion in vascular territory",
                        "differential": ["acute_infarct", "subacute_infarct", "chronic_infarct"],
                        "measurements": ["volume", "territory_involvement"]
                    },
                    "mass": {
                        "description": "Space-occupying lesion",
                        "differential": ["glioma", "metastasis", "meningioma", "abscess"],
                        "measurements": ["diameter", "volume", "edema_extent"]
                    },
                    "hemorrhage": {
                        "description": "Acute blood products",
                        "differential": ["intracerebral", "subarachnoid", "subdural", "epidural"],
                        "measurements": ["volume", "location"]
                    }
                }
            },
            "abdominal_ultrasound": {
                "anatomy": ["liver", "gallbladder", "kidneys", "spleen", "pancreas", "aorta"],
                "normal_findings": [
                    "Normal liver echotexture",
                    "No gallstones",
                    "Normal kidney size and echotexture",
                    "Normal spleen size",
                    "No free fluid"
                ],
                "abnormal_patterns": {
                    "gallstones": {
                        "description": "Echogenic foci with shadowing",
                        "differential": ["cholelithiasis", "sludge", "polyp"],
                        "measurements": ["stone_size", "number"]
                    },
                    "liver_mass": {
                        "description": "Focal liver lesion",
                        "differential": ["hemangioma", "cyst", "metastasis", "hepatoma"],
                        "measurements": ["diameter", "echogenicity"]
                    },
                    "hydronephrosis": {
                        "description": "Dilated renal collecting system",
                        "differential": ["obstruction", "reflux", "infection"],
                        "measurements": ["pelvic_diameter", "calyceal_dilation"]
                    }
                }
            }
        }
    
    def _initialize_normal_variants(self) -> Dict[str, List[str]]:
        """Initialize normal anatomical variants"""
        return {
            "chest": [
                "Azygos lobe",
                "Accessory fissure",
                "Dextrocardia",
                "Pectus excavatum",
                "Rib variants"
            ],
            "brain": [
                "Cavum septum pellucidum",
                "Mega cisterna magna",
                "Arachnoid cyst",
                "Choroid plexus cyst",
                "Pineal cyst"
            ],
            "abdomen": [
                "Accessory spleen",
                "Horseshoe kidney",
                "Duplicated collecting system",
                "Choledochal cyst",
                "Liver variants"
            ]
        }
    
    def _initialize_pathological_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Initialize pathological imaging patterns"""
        return {
            "infection": {
                "chest": {
                    "pneumonia": {
                        "pattern": "consolidation",
                        "distribution": ["lobar", "bronchopneumonia", "interstitial"],
                        "features": ["air_bronchogram", "pleural_effusion"]
                    },
                    "tuberculosis": {
                        "pattern": "nodules",
                        "distribution": ["upper_lobe", "apical"],
                        "features": ["cavitation", "fibrosis", "calcification"]
                    }
                },
                "brain": {
                    "encephalitis": {
                        "pattern": "edema",
                        "distribution": ["temporal", "frontal"],
                        "features": ["restricted_diffusion", "enhancement"]
                    },
                    "abscess": {
                        "pattern": "ring_enhancing",
                        "distribution": ["cerebral", "cerebellar"],
                        "features": ["restricted_diffusion", "perilesional_edema"]
                    }
                }
            },
            "neoplasm": {
                "chest": {
                    "lung_cancer": {
                        "pattern": "mass",
                        "features": ["spiculation", "pleural_involvement", "lymphadenopathy"],
                        "staging": ["t_size", "n_nodes", "m_metastasis"]
                    }
                },
                "brain": {
                    "glioma": {
                        "pattern": "infiltrative",
                        "features": ["mass_effect", "perilesional_edema", "enhancement"],
                        "grading": ["low_grade", "high_grade"]
                    }
                }
            },
            "vascular": {
                "chest": {
                    "pulmonary_embolism": {
                        "pattern": "filling_defect",
                        "features": ["wedge_shaped", "pleural_effusion"],
                        "severity": ["subsegmental", "segmental", "massive"]
                    }
                },
                "brain": {
                    "stroke": {
                        "pattern": "restricted_diffusion",
                        "territory": ["mca", "aca", "pca", "vertebrobasilar"],
                        "age": ["acute", "subacute", "chronic"]
                    }
                }
            }
        }
    
    def _initialize_measurement_standards(self) -> Dict[str, Dict[str, Any]]:
        """Initialize measurement standards for different structures"""
        return {
            "chest": {
                "cardiothoracic_ratio": {"normal": "<0.5", "abnormal": ">=0.5"},
                "lung_nodule": {"small": "<6mm", "medium": "6-20mm", "large": ">20mm"},
                "pleural_effusion": {"small": "<1/3", "moderate": "1/3-2/3", "large": ">2/3"}
            },
            "brain": {
                "ventricular_size": {"normal": "3-7mm", "mild": "8-12mm", "moderate": "13-20mm", "severe": ">20mm"},
                "mass_size": {"small": "<2cm", "medium": "2-4cm", "large": ">4cm"},
                "edema_extent": {"minimal": "<1cm", "moderate": "1-3cm", "extensive": ">3cm"}
            },
            "abdomen": {
                "liver_size": {"normal": "15-17cm", "enlarged": ">17cm"},
                "spleen_size": {"normal": "<12cm", "enlarged": ">=12cm"},
                "kidney_size": {"normal": "9-13cm", "small": "<9cm", "large": ">13cm"}
            }
        }
    
    def _initialize_quality_criteria(self) -> Dict[str, List[str]]:
        """Initialize quality assessment criteria"""
        return {
            "chest_xray": [
                "Adequate inspiration",
                "Proper positioning",
                "Appropriate exposure",
                "No motion artifact",
                "Complete visualization"
            ],
            "chest_ct": [
                "Proper contrast timing",
                "Adequate slice thickness",
                "No motion artifact",
                "Complete coverage",
                "Appropriate windowing"
            ],
            "brain_mri": [
                "No motion artifact",
                "Proper sequence selection",
                "Adequate contrast",
                "Complete coverage",
                "Appropriate parameters"
            ],
            "abdominal_ultrasound": [
                "Adequate acoustic window",
                "Proper probe positioning",
                "Complete organ visualization",
                "Appropriate gain settings",
                "No shadowing artifacts"
            ]
        }
    
    def analyze_imaging_study(
        self,
        study_id: str,
        modality: ImagingModality,
        body_part: str,
        image_data: Optional[bytes] = None,
        clinical_history: str = "",
        technique: str = ""
    ) -> ImagingReport:
        """
        Analyze medical imaging study
        
        Args:
            study_id: Unique study identifier
            modality: Imaging modality
            body_part: Anatomical region
            image_data: Raw image data (optional)
            clinical_history: Clinical context
            technique: Imaging technique used
            
        Returns:
            Complete imaging report
        """
        try:
            # Get imaging template
            template_key = f"{body_part}_{modality.value}"
            template = self.imaging_templates.get(template_key, {})
            
            # Analyze findings (simulated AI analysis)
            findings = self._analyze_findings(template, modality, body_part, clinical_history)
            
            # Generate impression
            impression = self._generate_impression(findings, clinical_history)
            
            # Generate recommendations
            recommendations = self._generate_recommendations(findings, clinical_history)
            
            # Assess image quality
            quality_assessment = self._assess_image_quality(modality, technique)
            
            return ImagingReport(
                study_id=study_id,
                modality=modality,
                body_part=body_part,
                technique=technique,
                findings=findings,
                impression=impression,
                recommendations=recommendations,
                quality_assessment=quality_assessment,
                timestamp=datetime.now()
            )
            
        except Exception as e:
            logger.error(f"Error analyzing imaging study: {e}")
            raise
    
    def _analyze_findings(
        self,
        template: Dict[str, Any],
        modality: ImagingModality,
        body_part: str,
        clinical_history: str
    ) -> List[ImagingFinding]:
        """Analyze imaging findings (simulated AI analysis)"""
        findings = []
        
        # Simulate AI analysis based on clinical history and patterns
        if "chest pain" in clinical_history.lower():
            findings.append(self._create_finding(
                "Pulmonary consolidation",
                "Right lower lobe",
                FindingSeverity.MODERATE,
                FindingUrgency.URGENT,
                "Dense opacity in right lower lobe consistent with pneumonia",
                {"size_cm": 4.2, "involvement_percent": 25},
                0.85,
                ["pneumonia", "atelectasis", "mass"],
                ["Obtain sputum culture", "Consider antibiotics", "Follow-up chest X-ray"]
            ))
        
        if "shortness of breath" in clinical_history.lower():
            findings.append(self._create_finding(
                "Pleural effusion",
                "Bilateral",
                FindingSeverity.MILD,
                FindingUrgency.ROUTINE,
                "Small bilateral pleural effusions",
                {"left_volume_ml": 150, "right_volume_ml": 200},
                0.75,
                ["transudate", "exudate", "heart_failure"],
                ["Consider thoracentesis", "Echocardiogram", "BNP level"]
            ))
        
        if "headache" in clinical_history.lower():
            findings.append(self._create_finding(
                "Normal brain MRI",
                "Entire brain",
                FindingSeverity.NORMAL,
                FindingUrgency.ROUTINE,
                "No acute intracranial abnormalities",
                {},
                0.95,
                ["normal_variant"],
                ["Continue current management", "Follow-up as needed"]
            ))
        
        # Add normal findings if no abnormalities detected
        if not findings and template.get("normal_findings"):
            for normal_finding in template["normal_findings"][:3]:  # Limit to 3 normal findings
                findings.append(self._create_finding(
                    normal_finding,
                    "Multiple locations",
                    FindingSeverity.NORMAL,
                    FindingUrgency.ROUTINE,
                    normal_finding,
                    {},
                    0.90,
                    ["normal"],
                    ["No action required"]
                ))
        
        return findings
    
    def _create_finding(
        self,
        name: str,
        location: str,
        severity: FindingSeverity,
        urgency: FindingUrgency,
        description: str,
        measurements: Dict[str, float],
        confidence: float,
        differential: List[str],
        recommendations: List[str]
    ) -> ImagingFinding:
        """Create imaging finding object"""
        return ImagingFinding(
            finding_name=name,
            location=location,
            severity=severity,
            urgency=urgency,
            description=description,
            measurements=measurements,
            confidence_score=confidence,
            differential_diagnosis=differential,
            recommendations=recommendations
        )
    
    def _generate_impression(self, findings: List[ImagingFinding], clinical_history: str) -> str:
        """Generate overall impression"""
        if not findings:
            return "No acute abnormalities identified."
        
        # Categorize findings
        critical_findings = [f for f in findings if f.urgency == FindingUrgency.STAT]
        urgent_findings = [f for f in findings if f.urgency == FindingUrgency.EMERGENT]
        abnormal_findings = [f for f in findings if f.severity != FindingSeverity.NORMAL]
        normal_findings = [f for f in findings if f.severity == FindingSeverity.NORMAL]
        
        impression_parts = []
        
        # Critical findings first
        if critical_findings:
            impression_parts.append("CRITICAL FINDINGS:")
            for finding in critical_findings:
                impression_parts.append(f"- {finding.finding_name}: {finding.description}")
        
        # Urgent findings
        if urgent_findings:
            impression_parts.append("URGENT FINDINGS:")
            for finding in urgent_findings:
                impression_parts.append(f"- {finding.finding_name}: {finding.description}")
        
        # Abnormal findings
        if abnormal_findings:
            impression_parts.append("ABNORMAL FINDINGS:")
            for finding in abnormal_findings:
                impression_parts.append(f"- {finding.finding_name}: {finding.description}")
        
        # Normal findings
        if normal_findings:
            impression_parts.append("NORMAL FINDINGS:")
            for finding in normal_findings:
                impression_parts.append(f"- {finding.finding_name}")
        
        return "\n".join(impression_parts)
    
    def _generate_recommendations(self, findings: List[ImagingFinding], clinical_history: str) -> List[str]:
        """Generate clinical recommendations"""
        recommendations = []
        
        # Critical findings recommendations
        critical_findings = [f for f in findings if f.urgency == FindingUrgency.STAT]
        if critical_findings:
            recommendations.append("IMMEDIATE: Notify referring physician of critical findings")
            recommendations.append("Consider emergency evaluation")
        
        # Urgent findings recommendations
        urgent_findings = [f for f in findings if f.urgency == FindingUrgency.EMERGENT]
        if urgent_findings:
            recommendations.append("URGENT: Expedite clinical correlation")
            recommendations.append("Consider same-day evaluation")
        
        # Specific recommendations based on findings
        for finding in findings:
            if finding.severity != FindingSeverity.NORMAL:
                recommendations.extend(finding.recommendations)
        
        # General recommendations
        if any(f.severity != FindingSeverity.NORMAL for f in findings):
            recommendations.append("Clinical correlation recommended")
            recommendations.append("Consider follow-up imaging as clinically indicated")
        
        # Remove duplicates while preserving order
        seen = set()
        unique_recommendations = []
        for rec in recommendations:
            if rec not in seen:
                seen.add(rec)
                unique_recommendations.append(rec)
        
        return unique_recommendations
    
    def _assess_image_quality(self, modality: ImagingModality, technique: str) -> Dict[str, Any]:
        """Assess image quality"""
        quality_criteria = self.quality_criteria.get(f"{modality.value}", [])
        
        # Simulate quality assessment
        quality_scores = {}
        for criterion in quality_criteria:
            # Simulate AI-based quality scoring
            quality_scores[criterion] = {
                "score": 0.85,  # Simulated score
                "status": "adequate",
                "notes": "Good quality for interpretation"
            }
        
        # Avoid division by zero
        if len(quality_scores) == 0:
            overall_score = 0.0
        else:
            overall_score = sum(score["score"] for score in quality_scores.values()) / len(quality_scores)
        
        return {
            "overall_score": overall_score,
            "overall_status": "good" if overall_score >= 0.8 else "adequate" if overall_score >= 0.6 else "poor",
            "criteria": quality_scores,
            "limitations": self._identify_quality_limitations(quality_scores),
            "recommendations": self._generate_quality_recommendations(quality_scores)
        }
    
    def _identify_quality_limitations(self, quality_scores: Dict[str, Any]) -> List[str]:
        """Identify quality limitations"""
        limitations = []
        
        for criterion, score_data in quality_scores.items():
            if score_data["score"] < 0.6:
                limitations.append(f"Poor {criterion.replace('_', ' ')}")
            elif score_data["score"] < 0.8:
                limitations.append(f"Suboptimal {criterion.replace('_', ' ')}")
        
        return limitations
    
    def _generate_quality_recommendations(self, quality_scores: Dict[str, Any]) -> List[str]:
        """Generate quality improvement recommendations"""
        recommendations = []
        
        for criterion, score_data in quality_scores.items():
            if score_data["score"] < 0.6:
                if "motion" in criterion:
                    recommendations.append("Consider repeat study with motion reduction techniques")
                elif "positioning" in criterion:
                    recommendations.append("Repeat study with improved positioning")
                elif "exposure" in criterion:
                    recommendations.append("Adjust exposure parameters")
                elif "contrast" in criterion:
                    recommendations.append("Optimize contrast timing and dose")
        
        return recommendations
    
    def compare_with_prior_studies(
        self,
        current_report: ImagingReport,
        prior_reports: List[ImagingReport]
    ) -> Dict[str, Any]:
        """
        Compare current study with prior studies
        
        Args:
            current_report: Current imaging report
            prior_reports: List of prior imaging reports
            
        Returns:
            Comparison analysis
        """
        try:
            if not prior_reports:
                return {"status": "no_prior_studies", "message": "No prior studies available for comparison"}
            
            # Find most recent prior study
            most_recent_prior = max(prior_reports, key=lambda x: x.timestamp)
            
            # Compare findings
            comparison = {
                "current_study": current_report.study_id,
                "prior_study": most_recent_prior.study_id,
                "time_interval": (current_report.timestamp - most_recent_prior.timestamp).days,
                "new_findings": [],
                "resolved_findings": [],
                "stable_findings": [],
                "progressive_findings": [],
                "regressive_findings": [],
                "overall_assessment": "stable"
            }
            
            # Compare findings (simplified comparison)
            current_findings = {f.finding_name: f for f in current_report.findings}
            prior_findings = {f.finding_name: f for f in most_recent_prior.findings}
            
            # New findings
            for finding_name in current_findings:
                if finding_name not in prior_findings:
                    comparison["new_findings"].append(finding_name)
            
            # Resolved findings
            for finding_name in prior_findings:
                if finding_name not in current_findings:
                    comparison["resolved_findings"].append(finding_name)
            
            # Stable/progressive/regressive findings
            for finding_name in current_findings:
                if finding_name in prior_findings:
                    current_finding = current_findings[finding_name]
                    prior_finding = prior_findings[finding_name]
                    
                    # Compare severity
                    if current_finding.severity == prior_finding.severity:
                        comparison["stable_findings"].append(finding_name)
                    elif self._is_more_severe(current_finding.severity, prior_finding.severity):
                        comparison["progressive_findings"].append(finding_name)
                    else:
                        comparison["regressive_findings"].append(finding_name)
            
            # Overall assessment
            if comparison["progressive_findings"]:
                comparison["overall_assessment"] = "progressive"
            elif comparison["regressive_findings"]:
                comparison["overall_assessment"] = "improving"
            elif comparison["new_findings"]:
                comparison["overall_assessment"] = "new_findings"
            
            return comparison
            
        except Exception as e:
            logger.error(f"Error comparing with prior studies: {e}")
            raise
    
    def _is_more_severe(self, current: FindingSeverity, prior: FindingSeverity) -> bool:
        """Check if current severity is more severe than prior"""
        severity_order = {
            FindingSeverity.NORMAL: 0,
            FindingSeverity.MILD: 1,
            FindingSeverity.MODERATE: 2,
            FindingSeverity.SEVERE: 3,
            FindingSeverity.CRITICAL: 4
        }
        return severity_order[current] > severity_order[prior]
    
    def generate_structured_report(self, report: ImagingReport) -> Dict[str, Any]:
        """Generate structured report in standard format"""
        return {
            "study_information": {
                "study_id": report.study_id,
                "modality": report.modality.value,
                "body_part": report.body_part,
                "technique": report.technique,
                "timestamp": report.timestamp.isoformat()
            },
            "findings": [
                {
                    "name": finding.finding_name,
                    "location": finding.location,
                    "severity": finding.severity.value,
                    "urgency": finding.urgency.value,
                    "description": finding.description,
                    "measurements": finding.measurements,
                    "confidence_score": finding.confidence_score,
                    "differential_diagnosis": finding.differential_diagnosis,
                    "recommendations": finding.recommendations
                }
                for finding in report.findings
            ],
            "impression": report.impression,
            "recommendations": report.recommendations,
            "quality_assessment": report.quality_assessment
        }
    
    def get_available_modalities(self) -> List[Dict[str, Any]]:
        """Get list of available imaging modalities"""
        return [
            {
                "modality": modality.value,
                "name": modality.value.upper(),
                "common_uses": self._get_modality_uses(modality),
                "typical_findings": self._get_modality_findings(modality)
            }
            for modality in ImagingModality
        ]
    
    def _get_modality_uses(self, modality: ImagingModality) -> List[str]:
        """Get common uses for imaging modality"""
        uses = {
            ImagingModality.XRAY: ["Screening", "Follow-up", "Emergency evaluation"],
            ImagingModality.CT: ["Detailed anatomy", "Contrast studies", "Emergency evaluation"],
            ImagingModality.MRI: ["Soft tissue evaluation", "Neurological imaging", "Musculoskeletal imaging"],
            ImagingModality.ULTRASOUND: ["Real-time imaging", "Doppler studies", "Guided procedures"],
            ImagingModality.MAMMOGRAPHY: ["Breast cancer screening", "Diagnostic evaluation"],
            ImagingModality.NUCLEAR_MEDICINE: ["Functional imaging", "Bone scans", "Cardiac studies"],
            ImagingModality.PET: ["Metabolic imaging", "Cancer staging", "Brain studies"],
            ImagingModality.SPECT: ["Perfusion studies", "Functional imaging"]
        }
        return uses.get(modality, [])
    
    def _get_modality_findings(self, modality: ImagingModality) -> List[str]:
        """Get typical findings for imaging modality"""
        findings = {
            ImagingModality.XRAY: ["Consolidation", "Nodules", "Effusions", "Fractures"],
            ImagingModality.CT: ["Masses", "Contrast enhancement", "Lymphadenopathy", "Trauma"],
            ImagingModality.MRI: ["Infarcts", "Masses", "Edema", "Contrast enhancement"],
            ImagingModality.ULTRASOUND: ["Masses", "Fluid collections", "Doppler flow", "Stones"],
            ImagingModality.MAMMOGRAPHY: ["Masses", "Calcifications", "Architectural distortion"],
            ImagingModality.NUCLEAR_MEDICINE: ["Hot spots", "Cold spots", "Perfusion defects"],
            ImagingModality.PET: ["Metabolic activity", "FDG uptake", "Response to therapy"],
            ImagingModality.SPECT: ["Perfusion defects", "Functional abnormalities"]
        }
        return findings.get(modality, [])



