"""
Laboratory Analysis Service for Internal Medicine Plugin

This service provides comprehensive laboratory test analysis, interpretation,
and clinical decision support based on lab results.
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import re
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class LabValueStatus(Enum):
    """Laboratory value status"""
    NORMAL = "normal"
    LOW = "low"
    HIGH = "high"
    CRITICAL_LOW = "critical_low"
    CRITICAL_HIGH = "critical_high"
    BORDERLINE = "borderline"

class LabTestCategory(Enum):
    """Laboratory test categories"""
    BASIC_METABOLIC = "basic_metabolic"
    COMPLETE_BLOOD_COUNT = "complete_blood_count"
    LIPID_PANEL = "lipid_panel"
    LIVER_FUNCTION = "liver_function"
    RENAL_FUNCTION = "renal_function"
    THYROID_FUNCTION = "thyroid_function"
    CARDIAC_MARKERS = "cardiac_markers"
    INFLAMMATORY_MARKERS = "inflammatory_markers"
    COAGULATION = "coagulation"
    ENDOCRINE = "endocrine"

@dataclass
class LabReferenceRange:
    """Laboratory reference range"""
    test_name: str
    normal_min: float
    normal_max: float
    critical_low: Optional[float] = None
    critical_high: Optional[float] = None
    unit: str = ""
    age_adjustment: bool = False
    gender_adjustment: bool = False

@dataclass
class LabResult:
    """Laboratory result"""
    test_name: str
    value: float
    unit: str
    reference_range: LabReferenceRange
    status: LabValueStatus
    interpretation: str
    clinical_significance: str
    timestamp: datetime

@dataclass
class LabPanel:
    """Laboratory panel"""
    panel_name: str
    category: LabTestCategory
    tests: List[str]
    clinical_indications: List[str]
    interpretation_notes: str

class LabAnalyzerService:
    """Service for analyzing laboratory results"""
    
    def __init__(self):
        self.reference_ranges = self._initialize_reference_ranges()
        self.lab_panels = self._initialize_lab_panels()
        self.critical_values = self._initialize_critical_values()
        self.drug_interactions = self._initialize_drug_interactions()
        
    def _initialize_reference_ranges(self) -> Dict[str, LabReferenceRange]:
        """Initialize laboratory reference ranges"""
        return {
            # Basic Metabolic Panel
            "glucose": LabReferenceRange("Glucose", 70, 100, 40, 400, "mg/dL", True, False),
            "sodium": LabReferenceRange("Sodium", 136, 145, 120, 160, "mEq/L", False, False),
            "potassium": LabReferenceRange("Potassium", 3.5, 5.0, 2.5, 6.5, "mEq/L", False, False),
            "chloride": LabReferenceRange("Chloride", 98, 107, 80, 120, "mEq/L", False, False),
            "co2": LabReferenceRange("CO2", 22, 28, 15, 35, "mEq/L", False, False),
            "bun": LabReferenceRange("BUN", 7, 20, 5, 50, "mg/dL", True, False),
            "creatinine": LabReferenceRange("Creatinine", 0.6, 1.2, 0.3, 3.0, "mg/dL", True, True),
            "egfr": LabReferenceRange("eGFR", 90, 120, 15, 150, "mL/min/1.73m²", True, True),
            
            # Complete Blood Count
            "wbc": LabReferenceRange("WBC", 4.5, 11.0, 2.0, 30.0, "K/μL", True, False),
            "rbc": LabReferenceRange("RBC", 4.2, 5.4, 2.5, 7.0, "M/μL", True, True),
            "hemoglobin": LabReferenceRange("Hemoglobin", 12.0, 15.5, 7.0, 20.0, "g/dL", True, True),
            "hematocrit": LabReferenceRange("Hematocrit", 36.0, 46.0, 20.0, 60.0, "%", True, True),
            "platelets": LabReferenceRange("Platelets", 150, 450, 50, 1000, "K/μL", False, False),
            "mcv": LabReferenceRange("MCV", 80, 100, 60, 120, "fL", False, False),
            "mch": LabReferenceRange("MCH", 27, 33, 20, 40, "pg", False, False),
            "mchc": LabReferenceRange("MCHC", 32, 36, 25, 40, "g/dL", False, False),
            
            # Lipid Panel
            "total_cholesterol": LabReferenceRange("Total Cholesterol", 0, 200, 0, 300, "mg/dL", False, False),
            "ldl_cholesterol": LabReferenceRange("LDL Cholesterol", 0, 100, 0, 200, "mg/dL", False, False),
            "hdl_cholesterol": LabReferenceRange("HDL Cholesterol", 40, 999, 20, 999, "mg/dL", False, True),
            "triglycerides": LabReferenceRange("Triglycerides", 0, 150, 0, 500, "mg/dL", False, False),
            
            # Liver Function
            "alt": LabReferenceRange("ALT", 7, 56, 5, 200, "U/L", False, True),
            "ast": LabReferenceRange("AST", 10, 40, 5, 200, "U/L", False, True),
            "alkaline_phosphatase": LabReferenceRange("Alkaline Phosphatase", 44, 147, 20, 300, "U/L", True, True),
            "total_bilirubin": LabReferenceRange("Total Bilirubin", 0.3, 1.2, 0.1, 5.0, "mg/dL", True, True),
            "direct_bilirubin": LabReferenceRange("Direct Bilirubin", 0.0, 0.3, 0.0, 2.0, "mg/dL", False, False),
            "albumin": LabReferenceRange("Albumin", 3.5, 5.0, 2.0, 6.0, "g/dL", False, False),
            "total_protein": LabReferenceRange("Total Protein", 6.0, 8.3, 4.0, 10.0, "g/dL", False, False),
            
            # Thyroid Function
            "tsh": LabReferenceRange("TSH", 0.4, 4.0, 0.1, 20.0, "mIU/L", False, False),
            "free_t4": LabReferenceRange("Free T4", 0.8, 1.8, 0.4, 3.0, "ng/dL", False, False),
            "free_t3": LabReferenceRange("Free T3", 2.3, 4.2, 1.5, 6.0, "pg/mL", False, False),
            
            # Cardiac Markers
            "troponin_i": LabReferenceRange("Troponin I", 0.0, 0.04, 0.0, 10.0, "ng/mL", False, False),
            "troponin_t": LabReferenceRange("Troponin T", 0.0, 0.01, 0.0, 5.0, "ng/mL", False, False),
            "ck_mb": LabReferenceRange("CK-MB", 0.0, 6.3, 0.0, 25.0, "ng/mL", False, False),
            "bnp": LabReferenceRange("BNP", 0, 100, 0, 500, "pg/mL", True, True),
            "nt_probnp": LabReferenceRange("NT-proBNP", 0, 125, 0, 1000, "pg/mL", True, True),
            
            # Inflammatory Markers
            "c_reactive_protein": LabReferenceRange("C-Reactive Protein", 0.0, 3.0, 0.0, 50.0, "mg/L", False, False),
            "esr": LabReferenceRange("ESR", 0, 20, 0, 100, "mm/hr", True, True),
            "procalcitonin": LabReferenceRange("Procalcitonin", 0.0, 0.25, 0.0, 10.0, "ng/mL", False, False),
            
            # Coagulation
            "pt": LabReferenceRange("PT", 11.0, 13.5, 8.0, 20.0, "seconds", False, False),
            "ptt": LabReferenceRange("PTT", 25.0, 35.0, 20.0, 50.0, "seconds", False, False),
            "inr": LabReferenceRange("INR", 0.9, 1.1, 0.5, 5.0, "", False, False),
            "fibrinogen": LabReferenceRange("Fibrinogen", 200, 400, 100, 600, "mg/dL", False, False),
            "d_dimer": LabReferenceRange("D-Dimer", 0.0, 0.5, 0.0, 5.0, "mg/L", False, False),
            
            # Endocrine
            "hba1c": LabReferenceRange("HbA1c", 4.0, 5.6, 3.0, 15.0, "%", False, False),
            "insulin": LabReferenceRange("Insulin", 2.6, 24.9, 1.0, 50.0, "μU/mL", False, False),
            "cortisol": LabReferenceRange("Cortisol", 6.2, 19.4, 2.0, 30.0, "μg/dL", False, False),
            "vitamin_d": LabReferenceRange("Vitamin D", 30, 100, 10, 150, "ng/mL", False, False),
            "vitamin_b12": LabReferenceRange("Vitamin B12", 200, 900, 100, 2000, "pg/mL", False, False),
            "folate": LabReferenceRange("Folate", 3.0, 17.0, 1.0, 30.0, "ng/mL", False, False)
        }
    
    def _initialize_lab_panels(self) -> Dict[str, LabPanel]:
        """Initialize laboratory panels"""
        return {
            "basic_metabolic_panel": LabPanel(
                "Basic Metabolic Panel",
                LabTestCategory.BASIC_METABOLIC,
                ["glucose", "sodium", "potassium", "chloride", "co2", "bun", "creatinine"],
                ["General health screening", "Diabetes monitoring", "Kidney function assessment"],
                "Evaluates kidney function, electrolyte balance, and blood sugar levels"
            ),
            "complete_blood_count": LabPanel(
                "Complete Blood Count",
                LabTestCategory.COMPLETE_BLOOD_COUNT,
                ["wbc", "rbc", "hemoglobin", "hematocrit", "platelets", "mcv", "mch", "mchc"],
                ["Anemia evaluation", "Infection screening", "Bleeding disorders"],
                "Comprehensive evaluation of blood cells and their characteristics"
            ),
            "lipid_panel": LabPanel(
                "Lipid Panel",
                LabTestCategory.LIPID_PANEL,
                ["total_cholesterol", "ldl_cholesterol", "hdl_cholesterol", "triglycerides"],
                ["Cardiovascular risk assessment", "Hyperlipidemia screening"],
                "Assessment of cardiovascular risk through lipid profile"
            ),
            "liver_function_panel": LabPanel(
                "Liver Function Panel",
                LabTestCategory.LIVER_FUNCTION,
                ["alt", "ast", "alkaline_phosphatase", "total_bilirubin", "direct_bilirubin", "albumin", "total_protein"],
                ["Liver disease screening", "Hepatitis monitoring", "Medication toxicity"],
                "Comprehensive evaluation of liver function and integrity"
            ),
            "thyroid_function_panel": LabPanel(
                "Thyroid Function Panel",
                LabTestCategory.THYROID_FUNCTION,
                ["tsh", "free_t4", "free_t3"],
                ["Thyroid dysfunction screening", "Hypothyroidism", "Hyperthyroidism"],
                "Evaluation of thyroid gland function and hormone levels"
            ),
            "cardiac_markers": LabPanel(
                "Cardiac Markers",
                LabTestCategory.CARDIAC_MARKERS,
                ["troponin_i", "troponin_t", "ck_mb", "bnp", "nt_probnp"],
                ["Myocardial infarction", "Heart failure", "Cardiac injury"],
                "Assessment of cardiac function and injury markers"
            ),
            "inflammatory_markers": LabPanel(
                "Inflammatory Markers",
                LabTestCategory.INFLAMMATORY_MARKERS,
                ["c_reactive_protein", "esr", "procalcitonin"],
                ["Infection screening", "Inflammatory conditions", "Sepsis evaluation"],
                "Evaluation of inflammatory response and infection markers"
            ),
            "coagulation_panel": LabPanel(
                "Coagulation Panel",
                LabTestCategory.COAGULATION,
                ["pt", "ptt", "inr", "fibrinogen", "d_dimer"],
                ["Bleeding disorders", "Anticoagulation monitoring", "Thrombosis risk"],
                "Assessment of blood clotting function and risk"
            )
        }
    
    def _initialize_critical_values(self) -> Dict[str, Tuple[float, float]]:
        """Initialize critical laboratory values"""
        return {
            "glucose": (40, 400),
            "sodium": (120, 160),
            "potassium": (2.5, 6.5),
            "creatinine": (0.3, 3.0),
            "wbc": (2.0, 30.0),
            "hemoglobin": (7.0, 20.0),
            "platelets": (50, 1000),
            "troponin_i": (0.0, 10.0),
            "troponin_t": (0.0, 5.0),
            "bnp": (0, 500),
            "pt": (8.0, 20.0),
            "inr": (0.5, 5.0)
        }
    
    def _initialize_drug_interactions(self) -> Dict[str, List[str]]:
        """Initialize drug-laboratory interactions"""
        return {
            "warfarin": ["pt", "inr", "ptt"],
            "heparin": ["ptt", "pt", "inr"],
            "metformin": ["creatinine", "egfr", "glucose"],
            "ace_inhibitors": ["creatinine", "potassium", "bun"],
            "diuretics": ["sodium", "potassium", "creatinine"],
            "statins": ["alt", "ast", "ck_mb"],
            "digoxin": ["potassium", "creatinine"],
            "lithium": ["creatinine", "tsh", "sodium"]
        }
    
    def analyze_lab_result(
        self,
        test_name: str,
        value: float,
        unit: str,
        patient_demographics: Dict[str, Any],
        medications: List[str] = None
    ) -> LabResult:
        """
        Analyze individual laboratory result
        
        Args:
            test_name: Name of the laboratory test
            value: Test result value
            unit: Unit of measurement
            patient_demographics: Patient age, gender, medical history
            medications: List of current medications
            
        Returns:
            Analyzed laboratory result
        """
        try:
            # Get reference range
            reference_range = self._get_reference_range(test_name, patient_demographics)
            
            # Determine status
            status = self._determine_lab_status(value, reference_range)
            
            # Generate interpretation
            interpretation = self._generate_interpretation(test_name, value, status, patient_demographics)
            
            # Assess clinical significance
            clinical_significance = self._assess_clinical_significance(
                test_name, value, status, patient_demographics, medications
            )
            
            return LabResult(
                test_name=test_name,
                value=value,
                unit=unit,
                reference_range=reference_range,
                status=status,
                interpretation=interpretation,
                clinical_significance=clinical_significance,
                timestamp=datetime.now()
            )
            
        except Exception as e:
            logger.error(f"Error analyzing lab result: {e}")
            raise
    
    def _get_reference_range(self, test_name: str, demographics: Dict[str, Any]) -> LabReferenceRange:
        """Get reference range with age and gender adjustments"""
        base_range = self.reference_ranges.get(test_name.lower())
        if not base_range:
            raise ValueError(f"Unknown test: {test_name}")
        
        # Create adjusted range
        adjusted_range = LabReferenceRange(
            test_name=base_range.test_name,
            normal_min=base_range.normal_min,
            normal_max=base_range.normal_max,
            critical_low=base_range.critical_low,
            critical_high=base_range.critical_high,
            unit=base_range.unit,
            age_adjustment=base_range.age_adjustment,
            gender_adjustment=base_range.gender_adjustment
        )
        
        # Age adjustments
        if base_range.age_adjustment:
            age = demographics.get("age", 0)
            if age >= 65:
                if test_name.lower() == "creatinine":
                    adjusted_range.normal_max = 1.3  # Higher normal for elderly
                elif test_name.lower() == "egfr":
                    adjusted_range.normal_min = 60  # Lower normal for elderly
                elif test_name.lower() == "glucose":
                    adjusted_range.normal_max = 110  # Slightly higher for elderly
        
        # Gender adjustments
        if base_range.gender_adjustment:
            gender = demographics.get("gender", "").lower()
            if gender == "male":
                if test_name.lower() == "hemoglobin":
                    adjusted_range.normal_min = 13.0
                    adjusted_range.normal_max = 17.0
                elif test_name.lower() == "hematocrit":
                    adjusted_range.normal_min = 40.0
                    adjusted_range.normal_max = 50.0
                elif test_name.lower() == "rbc":
                    adjusted_range.normal_min = 4.5
                    adjusted_range.normal_max = 5.9
            elif gender == "female":
                if test_name.lower() == "hemoglobin":
                    adjusted_range.normal_min = 12.0
                    adjusted_range.normal_max = 15.5
                elif test_name.lower() == "hematocrit":
                    adjusted_range.normal_min = 36.0
                    adjusted_range.normal_max = 46.0
                elif test_name.lower() == "rbc":
                    adjusted_range.normal_min = 4.0
                    adjusted_range.normal_max = 5.2
        
        return adjusted_range
    
    def _determine_lab_status(self, value: float, reference_range: LabReferenceRange) -> LabValueStatus:
        """Determine laboratory value status"""
        if reference_range.critical_low is not None and value <= reference_range.critical_low:
            return LabValueStatus.CRITICAL_LOW
        elif reference_range.critical_high is not None and value >= reference_range.critical_high:
            return LabValueStatus.CRITICAL_HIGH
        elif value < reference_range.normal_min:
            return LabValueStatus.LOW
        elif value > reference_range.normal_max:
            return LabValueStatus.HIGH
        else:
            return LabValueStatus.NORMAL
    
    def _generate_interpretation(
        self,
        test_name: str,
        value: float,
        status: LabValueStatus,
        demographics: Dict[str, Any]
    ) -> str:
        """Generate interpretation of laboratory result"""
        interpretations = {
            "glucose": {
                LabValueStatus.LOW: "Hypoglycemia - consider diabetes medication adjustment, fasting state, or insulin overdose",
                LabValueStatus.HIGH: "Hyperglycemia - consider diabetes, stress, or medication non-compliance",
                LabValueStatus.CRITICAL_LOW: "Critical hypoglycemia - immediate intervention required",
                LabValueStatus.CRITICAL_HIGH: "Critical hyperglycemia - diabetic ketoacidosis or hyperosmolar state possible"
            },
            "creatinine": {
                LabValueStatus.LOW: "Low creatinine - may indicate decreased muscle mass or malnutrition",
                LabValueStatus.HIGH: "Elevated creatinine - possible acute or chronic kidney disease",
                LabValueStatus.CRITICAL_HIGH: "Severely elevated creatinine - acute kidney injury or end-stage renal disease"
            },
            "hemoglobin": {
                LabValueStatus.LOW: "Anemia - consider iron deficiency, chronic disease, or blood loss",
                LabValueStatus.HIGH: "Polycythemia - consider dehydration, polycythemia vera, or chronic hypoxia",
                LabValueStatus.CRITICAL_LOW: "Severe anemia - may require blood transfusion",
                LabValueStatus.CRITICAL_HIGH: "Severe polycythemia - risk of thrombosis"
            },
            "troponin_i": {
                LabValueStatus.NORMAL: "No evidence of myocardial injury",
                LabValueStatus.HIGH: "Elevated troponin - possible myocardial injury or infarction",
                LabValueStatus.CRITICAL_HIGH: "Significantly elevated troponin - acute myocardial infarction likely"
            },
            "tsh": {
                LabValueStatus.LOW: "Low TSH - possible hyperthyroidism or thyroid hormone over-replacement",
                LabValueStatus.HIGH: "Elevated TSH - possible hypothyroidism or thyroid hormone under-replacement",
                LabValueStatus.CRITICAL_HIGH: "Severely elevated TSH - severe hypothyroidism or myxedema"
            }
        }
        
        test_interpretations = interpretations.get(test_name.lower(), {})
        return test_interpretations.get(status, f"Value is {status.value}")
    
    def _assess_clinical_significance(
        self,
        test_name: str,
        value: float,
        status: LabValueStatus,
        demographics: Dict[str, Any],
        medications: List[str]
    ) -> str:
        """Assess clinical significance of laboratory result"""
        significance = []
        
        # Status-based significance
        if status == LabValueStatus.CRITICAL_LOW or status == LabValueStatus.CRITICAL_HIGH:
            significance.append("CRITICAL VALUE - Immediate physician notification required")
        
        # Medication interactions
        if medications:
            for medication in medications:
                if medication.lower() in self.drug_interactions:
                    affected_tests = self.drug_interactions[medication.lower()]
                    if test_name.lower() in affected_tests:
                        significance.append(f"Result may be affected by {medication}")
        
        # Age-specific considerations
        age = demographics.get("age", 0)
        if age >= 65:
            if test_name.lower() in ["creatinine", "egfr"]:
                significance.append("Age-adjusted interpretation - normal aging changes in kidney function")
            elif test_name.lower() == "glucose":
                significance.append("Age-adjusted interpretation - higher glucose tolerance in elderly")
        
        # Medical history considerations
        medical_history = demographics.get("medical_history", [])
        if "diabetes" in medical_history and test_name.lower() == "hba1c":
            if value > 7.0:
                significance.append("Poor glycemic control - consider medication adjustment")
            elif value < 6.5:
                significance.append("Good glycemic control - continue current management")
        
        if "heart_failure" in medical_history and test_name.lower() in ["bnp", "nt_probnp"]:
            if status == LabValueStatus.HIGH:
                significance.append("Consistent with heart failure - consider diuretic adjustment")
        
        if "liver_disease" in medical_history and test_name.lower() in ["alt", "ast", "bilirubin"]:
            if status == LabValueStatus.HIGH:
                significance.append("Consistent with liver disease - monitor for progression")
        
        return "; ".join(significance) if significance else "No specific clinical significance noted"
    
    def analyze_lab_panel(
        self,
        panel_name: str,
        results: Dict[str, float],
        patient_demographics: Dict[str, Any],
        medications: List[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze complete laboratory panel
        
        Args:
            panel_name: Name of the laboratory panel
            results: Dictionary of test results
            patient_demographics: Patient demographics
            medications: List of current medications
            
        Returns:
            Comprehensive panel analysis
        """
        try:
            panel = self.lab_panels.get(panel_name.lower())
            if not panel:
                raise ValueError(f"Unknown panel: {panel_name}")
            
            # Analyze individual results
            analyzed_results = []
            critical_values = []
            abnormal_values = []
            
            for test_name, value in results.items():
                result = self.analyze_lab_result(
                    test_name, value, "", patient_demographics, medications
                )
                analyzed_results.append(result)
                
                if result.status in [LabValueStatus.CRITICAL_LOW, LabValueStatus.CRITICAL_HIGH]:
                    critical_values.append(result)
                elif result.status in [LabValueStatus.LOW, LabValueStatus.HIGH]:
                    abnormal_values.append(result)
            
            # Generate panel interpretation
            panel_interpretation = self._generate_panel_interpretation(
                panel, analyzed_results, patient_demographics
            )
            
            # Generate recommendations
            recommendations = self._generate_panel_recommendations(
                panel, analyzed_results, patient_demographics
            )
            
            return {
                "panel_name": panel.panel_name,
                "category": panel.category.value,
                "clinical_indications": panel.clinical_indications,
                "results": analyzed_results,
                "critical_values": critical_values,
                "abnormal_values": abnormal_values,
                "panel_interpretation": panel_interpretation,
                "recommendations": recommendations,
                "follow_up_tests": self._suggest_follow_up_tests(panel, analyzed_results),
                "quality_indicators": self._assess_panel_quality(analyzed_results)
            }
            
        except Exception as e:
            logger.error(f"Error analyzing lab panel: {e}")
            raise
    
    def _generate_panel_interpretation(
        self,
        panel: LabPanel,
        results: List[LabResult],
        demographics: Dict[str, Any]
    ) -> str:
        """Generate overall panel interpretation"""
        interpretation_parts = []
        
        # Count abnormal results
        abnormal_count = sum(1 for r in results if r.status != LabValueStatus.NORMAL)
        critical_count = sum(1 for r in results if r.status in [LabValueStatus.CRITICAL_LOW, LabValueStatus.CRITICAL_HIGH])
        
        if critical_count > 0:
            interpretation_parts.append(f"CRITICAL: {critical_count} critical value(s) requiring immediate attention")
        
        if abnormal_count > 0:
            interpretation_parts.append(f"ABNORMAL: {abnormal_count} of {len(results)} values outside normal range")
        else:
            interpretation_parts.append("All values within normal limits")
        
        # Panel-specific interpretations
        if panel.category == LabTestCategory.BASIC_METABOLIC:
            if any(r.test_name.lower() == "creatinine" and r.status != LabValueStatus.NORMAL for r in results):
                interpretation_parts.append("Kidney function abnormalities detected")
            if any(r.test_name.lower() == "glucose" and r.status != LabValueStatus.NORMAL for r in results):
                interpretation_parts.append("Glucose metabolism abnormalities detected")
        
        elif panel.category == LabTestCategory.COMPLETE_BLOOD_COUNT:
            if any(r.test_name.lower() == "hemoglobin" and r.status == LabValueStatus.LOW for r in results):
                interpretation_parts.append("Anemia present")
            if any(r.test_name.lower() == "wbc" and r.status != LabValueStatus.NORMAL for r in results):
                interpretation_parts.append("White blood cell abnormalities - possible infection or inflammation")
        
        elif panel.category == LabTestCategory.CARDIAC_MARKERS:
            if any("troponin" in r.test_name.lower() and r.status != LabValueStatus.NORMAL for r in results):
                interpretation_parts.append("Cardiac injury markers elevated - rule out myocardial infarction")
        
        return ". ".join(interpretation_parts)
    
    def _generate_panel_recommendations(
        self,
        panel: LabPanel,
        results: List[LabResult],
        demographics: Dict[str, Any]
    ) -> List[str]:
        """Generate recommendations based on panel results"""
        recommendations = []
        
        # Critical value recommendations
        critical_results = [r for r in results if r.status in [LabValueStatus.CRITICAL_LOW, LabValueStatus.CRITICAL_HIGH]]
        if critical_results:
            recommendations.append("IMMEDIATE: Notify physician of critical values")
            recommendations.append("Consider emergency evaluation if clinically indicated")
        
        # Panel-specific recommendations
        if panel.category == LabTestCategory.BASIC_METABOLIC:
            if any(r.test_name.lower() == "creatinine" and r.status != LabValueStatus.NORMAL for r in results):
                recommendations.append("Consider nephrology consultation")
                recommendations.append("Review medications that may affect kidney function")
            if any(r.test_name.lower() == "glucose" and r.status != LabValueStatus.NORMAL for r in results):
                recommendations.append("Consider diabetes evaluation")
                recommendations.append("Review diabetes medications and diet")
        
        elif panel.category == LabTestCategory.COMPLETE_BLOOD_COUNT:
            if any(r.test_name.lower() == "hemoglobin" and r.status == LabValueStatus.LOW for r in results):
                recommendations.append("Consider iron studies and B12/folate levels")
                recommendations.append("Evaluate for sources of blood loss")
            if any(r.test_name.lower() == "wbc" and r.status == LabValueStatus.HIGH for r in results):
                recommendations.append("Consider infection workup")
                recommendations.append("Monitor for signs of infection")
        
        elif panel.category == LabTestCategory.CARDIAC_MARKERS:
            if any("troponin" in r.test_name.lower() and r.status != LabValueStatus.NORMAL for r in results):
                recommendations.append("IMMEDIATE: Rule out acute coronary syndrome")
                recommendations.append("Consider cardiology consultation")
                recommendations.append("Obtain ECG and consider cardiac imaging")
        
        # General recommendations
        if any(r.status != LabValueStatus.NORMAL for r in results):
            recommendations.append("Repeat abnormal tests as clinically indicated")
            recommendations.append("Consider additional diagnostic testing")
        
        return recommendations
    
    def _suggest_follow_up_tests(
        self,
        panel: LabPanel,
        results: List[LabResult]
    ) -> List[str]:
        """Suggest follow-up tests based on panel results"""
        follow_up_tests = []
        
        # Panel-specific follow-up suggestions
        if panel.category == LabTestCategory.BASIC_METABOLIC:
            if any(r.test_name.lower() == "creatinine" and r.status != LabValueStatus.NORMAL for r in results):
                follow_up_tests.extend(["Urinalysis", "24-hour urine protein", "Renal ultrasound"])
            if any(r.test_name.lower() == "glucose" and r.status != LabValueStatus.NORMAL for r in results):
                follow_up_tests.extend(["HbA1c", "Fasting glucose", "Oral glucose tolerance test"])
        
        elif panel.category == LabTestCategory.COMPLETE_BLOOD_COUNT:
            if any(r.test_name.lower() == "hemoglobin" and r.status == LabValueStatus.LOW for r in results):
                follow_up_tests.extend(["Iron studies", "B12", "Folate", "Reticulocyte count"])
            if any(r.test_name.lower() == "wbc" and r.status != LabValueStatus.NORMAL for r in results):
                follow_up_tests.extend(["Blood culture", "Chest X-ray", "Urinalysis"])
        
        elif panel.category == LabTestCategory.CARDIAC_MARKERS:
            if any("troponin" in r.test_name.lower() and r.status != LabValueStatus.NORMAL for r in results):
                follow_up_tests.extend(["ECG", "Echocardiogram", "Cardiac catheterization"])
        
        return follow_up_tests
    
    def _assess_panel_quality(self, results: List[LabResult]) -> Dict[str, Any]:
        """Assess quality indicators for the panel"""
        total_tests = len(results)
        normal_tests = sum(1 for r in results if r.status == LabValueStatus.NORMAL)
        abnormal_tests = sum(1 for r in results if r.status in [LabValueStatus.LOW, LabValueStatus.HIGH])
        critical_tests = sum(1 for r in results if r.status in [LabValueStatus.CRITICAL_LOW, LabValueStatus.CRITICAL_HIGH])
        
        return {
            "total_tests": total_tests,
            "normal_tests": normal_tests,
            "abnormal_tests": abnormal_tests,
            "critical_tests": critical_tests,
            "normal_percentage": (normal_tests / total_tests * 100) if total_tests > 0 else 0,
            "abnormal_percentage": (abnormal_tests / total_tests * 100) if total_tests > 0 else 0,
            "critical_percentage": (critical_tests / total_tests * 100) if total_tests > 0 else 0,
            "quality_score": self._calculate_quality_score(results)
        }
    
    def _calculate_quality_score(self, results: List[LabResult]) -> float:
        """Calculate overall quality score for the panel"""
        if not results:
            return 0.0
        
        # Base score
        score = 100.0
        
        # Deduct for critical values
        critical_count = sum(1 for r in results if r.status in [LabValueStatus.CRITICAL_LOW, LabValueStatus.CRITICAL_HIGH])
        score -= critical_count * 20  # 20 points per critical value
        
        # Deduct for abnormal values
        abnormal_count = sum(1 for r in results if r.status in [LabValueStatus.LOW, LabValueStatus.HIGH])
        score -= abnormal_count * 5  # 5 points per abnormal value
        
        # Bonus for all normal values
        if all(r.status == LabValueStatus.NORMAL for r in results):
            score += 10
        
        return max(0.0, min(100.0, score))
    
    def get_available_panels(self) -> List[Dict[str, Any]]:
        """Get list of available laboratory panels"""
        return [
            {
                "name": panel.panel_name,
                "category": panel.category.value,
                "tests": panel.tests,
                "clinical_indications": panel.clinical_indications,
                "interpretation_notes": panel.interpretation_notes
            }
            for panel in self.lab_panels.values()
        ]
    
    def get_reference_ranges(self, test_names: List[str] = None) -> Dict[str, Dict[str, Any]]:
        """Get reference ranges for specified tests"""
        if test_names is None:
            test_names = list(self.reference_ranges.keys())
        
        return {
            test_name: {
                "normal_min": self.reference_ranges[test_name].normal_min,
                "normal_max": self.reference_ranges[test_name].normal_max,
                "critical_low": self.reference_ranges[test_name].critical_low,
                "critical_high": self.reference_ranges[test_name].critical_high,
                "unit": self.reference_ranges[test_name].unit,
                "age_adjustment": self.reference_ranges[test_name].age_adjustment,
                "gender_adjustment": self.reference_ranges[test_name].gender_adjustment
            }
            for test_name in test_names
            if test_name in self.reference_ranges
        }