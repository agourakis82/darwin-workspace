"""Biomarker Interpretation Service

🧪 BIOMARKER INTERPRETER - Clinical Laboratory Analysis
High-rigor implementation of biomarker interpretation with clinical context.

Features:
- Comprehensive biomarker interpretation
- Clinical context-aware recommendations  
- Multi-risk factor assessment
- Evidence-based reference ranges
- Diabetes, cardiovascular, renal, hepatic markers
"""
from typing import Dict, List, Any, Optional
from loguru import logger


class BiomarkerInterpreter:
    """
    Advanced biomarker interpretation service for clinical decision support.
    
    Interprets laboratory results with clinical context and generates
    evidence-based recommendations.
    """
    
    # Reference ranges for common biomarkers
    REFERENCE_RANGES = {
        # Diabetes markers
        "hba1c": {"normal": (0, 5.7), "borderline": (5.7, 6.6), "elevated": (6.6, 8.0), "high": (8.0, float('inf')), "unit": "%"},
        "glucose": {"normal": (70, 100), "borderline": (100, 126), "elevated": (126, 200), "high": (200, float('inf')), "unit": "mg/dL"},
        "fructosamine": {"normal": (0, 285), "elevated": (285, 400), "high": (400, float('inf')), "unit": "μmol/L"},
        
        # Lipid panel
        "ldl": {"optimal": (0, 100), "near_optimal": (100, 130), "elevated": (130, 160), "high": (160, 190), "very_high": (190, float('inf')), "unit": "mg/dL"},
        "hdl": {"low": (0, 40), "normal": (40, 60), "optimal": (60, float('inf')), "unit": "mg/dL"},
        "triglycerides": {"normal": (0, 150), "borderline": (150, 200), "high": (200, 500), "very_high": (500, float('inf')), "unit": "mg/dL"},
        "total_cholesterol": {"desirable": (0, 200), "borderline": (200, 240), "high": (240, float('inf')), "unit": "mg/dL"},
        
        # Cardiovascular
        "crp": {"low_risk": (0, 1.0), "moderate_risk": (1.0, 3.0), "high_risk": (3.0, 10.0), "very_high": (10.0, float('inf')), "unit": "mg/L"},
        
        # Renal function
        "creatinine": {"normal": (0.6, 1.2), "elevated": (1.2, 2.0), "high": (2.0, float('inf')), "unit": "mg/dL"},
        "bun": {"normal": (7, 20), "elevated": (20, 50), "high": (50, float('inf')), "unit": "mg/dL"},
        "egfr": {"normal": (90, float('inf')), "mildly_decreased": (60, 90), "moderately_decreased": (30, 60), "severely_decreased": (15, 30), "kidney_failure": (0, 15), "unit": "mL/min/1.73m²"},
        
        # Liver function
        "alt": {"normal": (0, 40), "elevated": (40, 100), "high": (100, float('inf')), "unit": "U/L"},
        "ast": {"normal": (0, 40), "elevated": (40, 100), "high": (100, float('inf')), "unit": "U/L"},
        "bilirubin": {"normal": (0, 1.2), "elevated": (1.2, 3.0), "high": (3.0, float('inf')), "unit": "mg/dL"},
        
        # Complete blood count
        "wbc": {"low": (0, 4500), "normal": (4500, 11000), "high": (11000, float('inf')), "unit": "cells/μL"},
        "hemoglobin": {"low": (0, 12), "normal": (12, 16), "high": (16, float('inf')), "unit": "g/dL"},
        "platelets": {"low": (0, 150000), "normal": (150000, 400000), "high": (400000, float('inf')), "unit": "cells/μL"},
        
        # Thyroid
        "tsh": {"low": (0, 0.4), "normal": (0.4, 4.0), "elevated": (4.0, 10.0), "high": (10.0, float('inf')), "unit": "mIU/L"},
    }
    
    def __init__(self):
        logger.info("🧪 Biomarker Interpreter initialized")
    
    async def interpret_labs(self, lab_results: Dict) -> Dict:
        """
        Interpret laboratory results with clinical context.
        
        Args:
            lab_results: Dictionary of lab results with value and unit
            
        Returns:
            Dictionary with results, interpretation, and recommendations
        """
        interpretation = {}
        recommendations = []
        risk_factors = []
        
        # Interpret each biomarker
        for marker_name, marker_data in lab_results.items():
            if not isinstance(marker_data, dict):
                continue
                
            try:
                value = marker_data.get("value")
                if value is None or not isinstance(value, (int, float)):
                    continue
                
                # Interpret the marker
                marker_interpretation = self._interpret_marker(marker_name, value)
                if marker_interpretation:
                    interpretation[marker_name] = marker_interpretation
                    
                    # Track risk factors
                    if marker_interpretation.get("status") not in ["normal", "optimal", "desirable", "low_risk"]:
                        risk_factors.append(marker_name)
            except Exception as e:
                logger.warning(f"Error interpreting marker {marker_name}: {e}")
                continue
        
        # Generate context-aware recommendations
        recommendations = self._generate_recommendations(interpretation, risk_factors)
        
        return {
            "results": lab_results,
            "interpretation": interpretation,
            "recommendations": recommendations,
            "risk_factors": risk_factors,
            "summary": self._generate_summary(interpretation, risk_factors)
        }
    
    def _interpret_marker(self, marker_name: str, value: float) -> Optional[Dict[str, Any]]:
        """Interpret a single biomarker value."""
        if marker_name not in self.REFERENCE_RANGES:
            return None
        
        ranges = self.REFERENCE_RANGES[marker_name]
        unit = ranges.get("unit", "")
        
        # Find the status based on value
        status = "unknown"
        reference = ""
        
        for status_name, (min_val, max_val) in ranges.items():
            if status_name == "unit":
                continue
            if min_val <= value < max_val:
                status = status_name
                break
        
        # Get normal range for reference (always show normal/optimal range)
        normal_range_names = ["normal", "optimal", "desirable", "low_risk"]
        for range_name in normal_range_names:
            if range_name in ranges:
                min_val, max_val = ranges[range_name]
                if max_val == float('inf'):
                    reference = f"> {min_val}"
                else:
                    reference = f"< {max_val}"
                break
        
        # If no normal range found, use the first non-unit range
        if not reference:
            for status_name, (min_val, max_val) in ranges.items():
                if status_name == "unit":
                    continue
                reference = f"{min_val}-{max_val}" if max_val != float('inf') else f"> {min_val}"
                break
        
        return {
            "value": value,
            "status": status,
            "reference": reference,
            "unit": unit
        }
    
    def _generate_recommendations(self, interpretation: Dict, risk_factors: List[str]) -> List[str]:
        """Generate clinical recommendations based on interpretation."""
        recommendations = []
        
        # Check for diabetes/prediabetes
        diabetes_markers = ["hba1c", "glucose", "fructosamine"]
        has_diabetes_risk = any(marker in risk_factors for marker in diabetes_markers)
        
        if has_diabetes_risk:
            hba1c_status = interpretation.get("hba1c", {}).get("status", "")
            glucose_status = interpretation.get("glucose", {}).get("status", "")
            hba1c_value = interpretation.get("hba1c", {}).get("value", 0)
            glucose_value = interpretation.get("glucose", {}).get("value", 0)
            
            if hba1c_status == "high" or glucose_status == "high" or hba1c_value >= 8.0 or glucose_value >= 200:
                recommendations.append("Significantly elevated glucose markers - diabetes diagnosis indicated")
                recommendations.append("Initiate diabetes management: lifestyle modification (diet, exercise)")
                recommendations.append("Consider metformin therapy if lifestyle modifications insufficient")
                recommendations.append("Monitor glucose levels regularly")
            elif hba1c_status == "elevated" or glucose_status == "elevated":
                recommendations.append("Elevated glucose markers - consider diabetes diagnosis")
                recommendations.append("Intensive lifestyle modification: diet, exercise, weight management")
                recommendations.append("Consider metformin therapy in high-risk patients")
                recommendations.append("Regular HbA1c and glucose monitoring")
            elif hba1c_status == "borderline" or glucose_status == "borderline":
                recommendations.append("Borderline glucose control - prediabetes concern")
                recommendations.append("Lifestyle modification: balanced diet and regular exercise")
                recommendations.append("Weight loss of 5-7% if overweight")
                recommendations.append("Monitor HbA1c and glucose levels regularly")
        
        # Check for cardiovascular risk
        cv_markers = ["ldl", "hdl", "triglycerides", "total_cholesterol", "crp"]
        has_cv_risk = any(marker in risk_factors for marker in cv_markers)
        
        if has_cv_risk:
            ldl_status = interpretation.get("ldl", {}).get("status", "")
            ldl_value = interpretation.get("ldl", {}).get("value", 0)
            hdl_status = interpretation.get("hdl", {}).get("status", "")
            
            if "high" in ldl_status or "very_high" in ldl_status or ldl_value >= 160:
                recommendations.append("Elevated LDL cholesterol - consider statin therapy")
                recommendations.append("Lifestyle modification: heart-healthy diet, regular exercise")
                recommendations.append("Target LDL < 100 mg/dL (< 70 mg/dL if high cardiovascular risk)")
            elif "elevated" in ldl_status:
                recommendations.append("Borderline high LDL - lifestyle modification recommended")
                recommendations.append("Consider statin therapy if additional risk factors present")
            
            if hdl_status == "low":
                recommendations.append("Low HDL cholesterol - increase physical activity")
                recommendations.append("Consider niacin or fibrate if lifestyle changes insufficient")
            
            triglycerides_status = interpretation.get("triglycerides", {}).get("status", "")
            if "high" in triglycerides_status or "very_high" in triglycerides_status:
                recommendations.append("Elevated triglycerides - reduce refined carbohydrates and alcohol")
                recommendations.append("Consider fibrate therapy or high-dose omega-3 fatty acids")
            
            crp_status = interpretation.get("crp", {}).get("status", "")
            if "high_risk" in crp_status or "very_high" in crp_status:
                recommendations.append("Elevated inflammatory marker (CRP) - cardiovascular risk assessment")
                recommendations.append("Address modifiable cardiovascular risk factors")
        
        # Check for renal dysfunction
        renal_markers = ["creatinine", "bun", "egfr"]
        has_renal_risk = any(marker in risk_factors for marker in renal_markers)
        
        if has_renal_risk:
            recommendations.append("Renal function monitoring indicated")
            recommendations.append("Review medications for renal dosing adjustments")
            recommendations.append("Consider nephrology consultation if persistent elevation")
        
        # Check for liver dysfunction
        hepatic_markers = ["alt", "ast", "bilirubin"]
        has_hepatic_risk = any(marker in risk_factors for marker in hepatic_markers)
        
        if has_hepatic_risk:
            recommendations.append("Elevated liver enzymes - assess for underlying liver disease")
            recommendations.append("Review medications and alcohol use")
            recommendations.append("Consider hepatology consultation if persistent elevation")
        
        # Multiple risk factors
        if len(risk_factors) >= 3:
            recommendations.append("Multiple risk factors detected - comprehensive risk assessment")
            recommendations.append("Consider multidisciplinary approach to risk reduction")
        
        # If all normal
        if len(risk_factors) == 0 and len(interpretation) > 0:
            recommendations.append("All measured biomarkers within normal limits")
            recommendations.append("Continue healthy lifestyle practices")
            recommendations.append("Routine screening per clinical guidelines")
        
        # Generic recommendations if none generated
        if len(recommendations) == 0 and len(interpretation) > 0:
            recommendations.append("Lifestyle modification: balanced diet and regular exercise")
            recommendations.append("Follow up with healthcare provider for personalized recommendations")
        
        return recommendations
    
    def _generate_summary(self, interpretation: Dict, risk_factors: List[str]) -> str:
        """Generate a clinical summary."""
        if len(risk_factors) == 0:
            return "All biomarkers within acceptable ranges"
        elif len(risk_factors) == 1:
            return f"Single abnormality detected: {risk_factors[0]}"
        elif len(risk_factors) <= 3:
            return f"Multiple abnormalities detected: {', '.join(risk_factors)}"
        else:
            return f"Multiple metabolic abnormalities detected ({len(risk_factors)} markers)"
