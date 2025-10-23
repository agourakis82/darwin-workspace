"""
DDI Prediction API Endpoints
REST API for drug-drug interaction prediction

Endpoints:
- POST /ddi/predict: Predict DDI between two drugs
- POST /ddi/batch-predict: Predict DDIs for multiple drug pairs
- GET /ddi/drug-profile/{drug_id}: Get drug interaction profile
- POST /ddi/drug-profile: Add/update drug interaction profile
- GET /ddi/severity-levels: Get DDI severity levels
- GET /ddi/interaction-types: Get interaction types
- POST /ddi/check-medication-list: Check medication list for interactions
- GET /ddi/statistics: Get DDI prediction statistics
"""

import logging
from typing import Dict, List, Optional, Any
from fastapi import APIRouter, HTTPException, Body, Query
from pydantic import BaseModel, Field

from ..services.pbpk.ddi_engine import (
    get_ddi_predictor, DDIPrediction, DDIInteraction,
    CYP450Profile, TransporterProfile, InteractionType, SeverityLevel
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ddi", tags=["DDI Prediction"])


# Pydantic models for API
class DDIPredictionRequest(BaseModel):
    """DDI prediction request"""
    drug1: str = Field(..., description="First drug name or ID")
    drug2: str = Field(..., description="Second drug name or ID")
    include_transporters: bool = Field(True, description="Include transporter interactions")
    include_pharmacodynamic: bool = Field(False, description="Include pharmacodynamic interactions")


class BatchDDIPredictionRequest(BaseModel):
    """Batch DDI prediction request"""
    drug_pairs: List[List[str]] = Field(..., description="List of drug pairs")
    include_transporters: bool = Field(True, description="Include transporter interactions")
    include_pharmacodynamic: bool = Field(False, description="Include pharmacodynamic interactions")


class MedicationListRequest(BaseModel):
    """Medication list DDI check request"""
    medications: List[str] = Field(..., description="List of medication names/IDs")
    include_transporters: bool = Field(True, description="Include transporter interactions")
    severity_threshold: str = Field("moderate", description="Minimum severity to report")


class CYP450ProfileRequest(BaseModel):
    """CYP450 profile request"""
    drug_name: str = Field(..., description="Drug name")
    drug_id: str = Field(..., description="Drug ID")
    substrates: Dict[str, float] = Field(default_factory=dict, description="CYP450 substrates")
    inhibitors: Dict[str, float] = Field(default_factory=dict, description="CYP450 inhibitors")
    inducers: Dict[str, float] = Field(default_factory=dict, description="CYP450 inducers")
    metabolites: Dict[str, List[str]] = Field(default_factory=dict, description="CYP450 metabolites")


class TransporterProfileRequest(BaseModel):
    """Transporter profile request"""
    drug_name: str = Field(..., description="Drug name")
    drug_id: str = Field(..., description="Drug ID")
    substrates: Dict[str, float] = Field(default_factory=dict, description="Transporter substrates")
    inhibitors: Dict[str, float] = Field(default_factory=dict, description="Transporter inhibitors")
    inducers: Dict[str, float] = Field(default_factory=dict, description="Transporter inducers")


class DDIPredictionResponse(BaseModel):
    """DDI prediction response"""
    drug_pair: List[str]
    interactions: List[Dict[str, Any]]
    overall_severity: str
    risk_score: float
    clinical_recommendation: str
    monitoring_parameters: List[str]
    alternative_drugs: List[str]
    confidence_score: float
    processing_time: float


class BatchDDIPredictionResponse(BaseModel):
    """Batch DDI prediction response"""
    total_pairs: int
    predictions: List[DDIPredictionResponse]
    summary: Dict[str, Any]
    processing_time: float


class MedicationListResponse(BaseModel):
    """Medication list DDI check response"""
    total_medications: int
    total_interactions: int
    interactions: List[Dict[str, Any]]
    severity_distribution: Dict[str, int]
    high_risk_pairs: List[Dict[str, Any]]
    recommendations: List[str]
    processing_time: float


@router.post("/predict", response_model=DDIPredictionResponse)
async def predict_ddi(request: DDIPredictionRequest):
    """
    Predict drug-drug interactions between two drugs
    
    Args:
        request: DDI prediction request
    
    Returns:
        DDI prediction result
    """
    import time
    start_time = time.time()
    
    try:
        ddi_predictor = get_ddi_predictor()
        
        # Make DDI prediction
        prediction = ddi_predictor.predict_ddi(
            request.drug1,
            request.drug2,
            include_transporters=request.include_transporters
        )
        
        processing_time = time.time() - start_time
        
        # Convert interactions to dict format
        interactions_dict = []
        for interaction in prediction.interactions:
            interactions_dict.append({
                "perpetrator_drug": interaction.perpetrator_drug,
                "victim_drug": interaction.victim_drug,
                "interaction_type": interaction.interaction_type.value,
                "target": interaction.target,
                "mechanism": interaction.mechanism,
                "severity": interaction.severity.value,
                "clinical_significance": interaction.clinical_significance,
                "recommendation": interaction.recommendation,
                "evidence_level": interaction.evidence_level,
                "auc_ratio": interaction.auc_ratio,
                "cmax_ratio": interaction.cmax_ratio,
                "clearance_ratio": interaction.clearance_ratio,
                "ic50": interaction.ic50,
                "ki": interaction.ki,
                "induction_factor": interaction.induction_factor
            })
        
        return DDIPredictionResponse(
            drug_pair=list(prediction.drug_pair),
            interactions=interactions_dict,
            overall_severity=prediction.overall_severity.value,
            risk_score=prediction.risk_score,
            clinical_recommendation=prediction.clinical_recommendation,
            monitoring_parameters=prediction.monitoring_parameters,
            alternative_drugs=prediction.alternative_drugs,
            confidence_score=prediction.confidence_score,
            processing_time=processing_time
        )
    
    except Exception as e:
        logger.error(f"DDI prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/batch-predict", response_model=BatchDDIPredictionResponse)
async def batch_predict_ddi(request: BatchDDIPredictionRequest):
    """
    Predict DDIs for multiple drug pairs
    
    Args:
        request: Batch DDI prediction request
    
    Returns:
        Batch DDI prediction results
    """
    import time
    start_time = time.time()
    
    try:
        ddi_predictor = get_ddi_predictor()
        
        predictions = []
        total_interactions = 0
        severity_counts = {"minor": 0, "moderate": 0, "major": 0, "contraindicated": 0}
        
        for drug_pair in request.drug_pairs:
            if len(drug_pair) != 2:
                continue
            
            drug1, drug2 = drug_pair
            
            # Make DDI prediction
            prediction = ddi_predictor.predict_ddi(
                drug1,
                drug2,
                include_transporters=request.include_transporters
            )
            
            # Convert to response format
            interactions_dict = []
            for interaction in prediction.interactions:
                interactions_dict.append({
                    "perpetrator_drug": interaction.perpetrator_drug,
                    "victim_drug": interaction.victim_drug,
                    "interaction_type": interaction.interaction_type.value,
                    "target": interaction.target,
                    "mechanism": interaction.mechanism,
                    "severity": interaction.severity.value,
                    "clinical_significance": interaction.clinical_significance,
                    "recommendation": interaction.recommendation,
                    "evidence_level": interaction.evidence_level,
                    "auc_ratio": interaction.auc_ratio,
                    "cmax_ratio": interaction.cmax_ratio,
                    "clearance_ratio": interaction.clearance_ratio,
                    "ic50": interaction.ic50,
                    "ki": interaction.ki,
                    "induction_factor": interaction.induction_factor
                })
            
            prediction_response = DDIPredictionResponse(
                drug_pair=[drug1, drug2],
                interactions=interactions_dict,
                overall_severity=prediction.overall_severity.value,
                risk_score=prediction.risk_score,
                clinical_recommendation=prediction.clinical_recommendation,
                monitoring_parameters=prediction.monitoring_parameters,
                alternative_drugs=prediction.alternative_drugs,
                confidence_score=prediction.confidence_score,
                processing_time=0.0  # Individual processing time not tracked in batch
            )
            
            predictions.append(prediction_response)
            total_interactions += len(prediction.interactions)
            severity_counts[prediction.overall_severity.value] += 1
        
        processing_time = time.time() - start_time
        
        # Generate summary
        summary = {
            "total_pairs_processed": len(predictions),
            "total_interactions_found": total_interactions,
            "severity_distribution": severity_counts,
            "average_risk_score": sum(p.risk_score for p in predictions) / len(predictions) if predictions else 0.0,
            "average_confidence_score": sum(p.confidence_score for p in predictions) / len(predictions) if predictions else 0.0
        }
        
        return BatchDDIPredictionResponse(
            total_pairs=len(predictions),
            predictions=predictions,
            summary=summary,
            processing_time=processing_time
        )
    
    except Exception as e:
        logger.error(f"Batch DDI prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/check-medication-list", response_model=MedicationListResponse)
async def check_medication_list(request: MedicationListRequest):
    """
    Check medication list for drug-drug interactions
    
    Args:
        request: Medication list DDI check request
    
    Returns:
        Medication list DDI check results
    """
    import time
    start_time = time.time()
    
    try:
        ddi_predictor = get_ddi_predictor()
        
        medications = request.medications
        interactions = []
        severity_distribution = {"minor": 0, "moderate": 0, "major": 0, "contraindicated": 0}
        high_risk_pairs = []
        
        # Check all pairs of medications
        for i in range(len(medications)):
            for j in range(i + 1, len(medications)):
                drug1, drug2 = medications[i], medications[j]
                
                # Make DDI prediction
                prediction = ddi_predictor.predict_ddi(
                    drug1,
                    drug2,
                    include_transporters=request.include_transporters
                )
                
                # Filter by severity threshold
                severity_threshold_map = {
                    "minor": SeverityLevel.MINOR,
                    "moderate": SeverityLevel.MODERATE,
                    "major": SeverityLevel.MAJOR,
                    "contraindicated": SeverityLevel.CONTRAINDICATED
                }
                
                threshold = severity_threshold_map.get(request.severity_threshold, SeverityLevel.MODERATE)
                
                if prediction.overall_severity.value in ["major", "contraindicated"] or \
                   (request.severity_threshold == "moderate" and prediction.overall_severity.value == "moderate"):
                    
                    # Convert interactions to dict format
                    interactions_dict = []
                    for interaction in prediction.interactions:
                        interactions_dict.append({
                            "perpetrator_drug": interaction.perpetrator_drug,
                            "victim_drug": interaction.victim_drug,
                            "interaction_type": interaction.interaction_type.value,
                            "target": interaction.target,
                            "mechanism": interaction.mechanism,
                            "severity": interaction.severity.value,
                            "clinical_significance": interaction.clinical_significance,
                            "recommendation": interaction.recommendation,
                            "evidence_level": interaction.evidence_level,
                            "auc_ratio": interaction.auc_ratio,
                            "cmax_ratio": interaction.cmax_ratio,
                            "clearance_ratio": interaction.clearance_ratio,
                            "ic50": interaction.ic50,
                            "ki": interaction.ki,
                            "induction_factor": interaction.induction_factor
                        })
                    
                    interactions.append({
                        "drug_pair": [drug1, drug2],
                        "interactions": interactions_dict,
                        "overall_severity": prediction.overall_severity.value,
                        "risk_score": prediction.risk_score,
                        "clinical_recommendation": prediction.clinical_recommendation,
                        "monitoring_parameters": prediction.monitoring_parameters,
                        "alternative_drugs": prediction.alternative_drugs,
                        "confidence_score": prediction.confidence_score
                    })
                    
                    severity_distribution[prediction.overall_severity.value] += 1
                    
                    # Add to high risk pairs if severe
                    if prediction.overall_severity.value in ["major", "contraindicated"]:
                        high_risk_pairs.append({
                            "drug_pair": [drug1, drug2],
                            "severity": prediction.overall_severity.value,
                            "risk_score": prediction.risk_score,
                            "recommendation": prediction.clinical_recommendation
                        })
        
        processing_time = time.time() - start_time
        
        # Generate recommendations
        recommendations = []
        if high_risk_pairs:
            recommendations.append("HIGH RISK: Review high-risk drug pairs immediately")
        if severity_distribution["major"] > 0:
            recommendations.append("MAJOR INTERACTIONS: Consider dose adjustments or alternative therapy")
        if severity_distribution["moderate"] > 0:
            recommendations.append("MODERATE INTERACTIONS: Monitor closely for adverse effects")
        if not interactions:
            recommendations.append("No significant interactions found at specified severity threshold")
        
        return MedicationListResponse(
            total_medications=len(medications),
            total_interactions=len(interactions),
            interactions=interactions,
            severity_distribution=severity_distribution,
            high_risk_pairs=high_risk_pairs,
            recommendations=recommendations,
            processing_time=processing_time
        )
    
    except Exception as e:
        logger.error(f"Medication list DDI check error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/drug-profile/{drug_id}")
async def get_drug_profile(drug_id: str):
    """
    Get drug interaction profile
    
    Args:
        drug_id: Drug ID
    
    Returns:
        Drug interaction profile
    """
    try:
        ddi_predictor = get_ddi_predictor()
        
        # Get CYP450 profile
        cyp450_profile = ddi_predictor.database.get_cyp450_profile(drug_id)
        
        # Get transporter profile
        transporter_profile = ddi_predictor.database.get_transporter_profile(drug_id)
        
        result = {
            "drug_id": drug_id,
            "cyp450_profile": None,
            "transporter_profile": None
        }
        
        if cyp450_profile:
            result["cyp450_profile"] = {
                "drug_name": cyp450_profile.drug_name,
                "drug_id": cyp450_profile.drug_id,
                "substrates": {k.value: v for k, v in cyp450_profile.substrates.items()},
                "inhibitors": {k.value: v for k, v in cyp450_profile.inhibitors.items()},
                "inducers": {k.value: v for k, v in cyp450_profile.inducers.items()},
                "metabolites": {k.value: v for k, v in cyp450_profile.metabolites.items()}
            }
        
        if transporter_profile:
            result["transporter_profile"] = {
                "drug_name": transporter_profile.drug_name,
                "drug_id": transporter_profile.drug_id,
                "substrates": {k.value: v for k, v in transporter_profile.substrates.items()},
                "inhibitors": {k.value: v for k, v in transporter_profile.inhibitors.items()},
                "inducers": {k.value: v for k, v in transporter_profile.inducers.items()}
            }
        
        return {
            "status": "success",
            "profile": result
        }
    
    except Exception as e:
        logger.error(f"Error getting drug profile: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/drug-profile/cyp450")
async def add_cyp450_profile(request: CYP450ProfileRequest):
    """
    Add or update CYP450 profile for a drug
    
    Args:
        request: CYP450 profile request
    
    Returns:
        Confirmation of profile addition
    """
    try:
        ddi_predictor = get_ddi_predictor()
        
        # Convert to CYP450Profile object
        from ..services.pbpk.ddi_engine import CYP450Enzyme
        
        profile = CYP450Profile(
            drug_name=request.drug_name,
            drug_id=request.drug_id,
            substrates={CYP450Enzyme(k): v for k, v in request.substrates.items()},
            inhibitors={CYP450Enzyme(k): v for k, v in request.inhibitors.items()},
            inducers={CYP450Enzyme(k): v for k, v in request.inducers.items()},
            metabolites={CYP450Enzyme(k): v for k, v in request.metabolites.items()}
        )
        
        # Add to database
        ddi_predictor.database.add_cyp450_profile(profile)
        
        return {
            "status": "success",
            "message": f"CYP450 profile added for {request.drug_name}",
            "drug_id": request.drug_id
        }
    
    except Exception as e:
        logger.error(f"Error adding CYP450 profile: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/drug-profile/transporter")
async def add_transporter_profile(request: TransporterProfileRequest):
    """
    Add or update transporter profile for a drug
    
    Args:
        request: Transporter profile request
    
    Returns:
        Confirmation of profile addition
    """
    try:
        ddi_predictor = get_ddi_predictor()
        
        # Convert to TransporterProfile object
        from ..services.pbpk.ddi_engine import Transporter
        
        profile = TransporterProfile(
            drug_name=request.drug_name,
            drug_id=request.drug_id,
            substrates={Transporter(k): v for k, v in request.substrates.items()},
            inhibitors={Transporter(k): v for k, v in request.inhibitors.items()},
            inducers={Transporter(k): v for k, v in request.inducers.items()}
        )
        
        # Add to database
        ddi_predictor.database.add_transporter_profile(profile)
        
        return {
            "status": "success",
            "message": f"Transporter profile added for {request.drug_name}",
            "drug_id": request.drug_id
        }
    
    except Exception as e:
        logger.error(f"Error adding transporter profile: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/severity-levels")
async def get_severity_levels():
    """Get available DDI severity levels"""
    return {
        "status": "success",
        "severity_levels": [
            {
                "level": "minor",
                "description": "Minor interaction - monitor as clinically indicated",
                "color": "green"
            },
            {
                "level": "moderate",
                "description": "Moderate interaction - monitor closely for adverse effects",
                "color": "yellow"
            },
            {
                "level": "major",
                "description": "Major interaction - consider dose adjustment or alternative therapy",
                "color": "orange"
            },
            {
                "level": "contraindicated",
                "description": "Contraindicated - avoid concomitant use",
                "color": "red"
            }
        ]
    }


@router.get("/interaction-types")
async def get_interaction_types():
    """Get available interaction types"""
    return {
        "status": "success",
        "interaction_types": [
            {
                "type": "inhibition",
                "description": "Enzyme inhibition - decreases drug metabolism"
            },
            {
                "type": "induction",
                "description": "Enzyme induction - increases drug metabolism"
            },
            {
                "type": "substrate",
                "description": "Drug is substrate of enzyme"
            },
            {
                "type": "transporter_inhibition",
                "description": "Transporter inhibition - alters drug distribution"
            },
            {
                "type": "transporter_substrate",
                "description": "Drug is substrate of transporter"
            },
            {
                "type": "pharmacokinetic",
                "description": "Pharmacokinetic interaction - alters drug levels"
            },
            {
                "type": "pharmacodynamic",
                "description": "Pharmacodynamic interaction - alters drug effects"
            }
        ]
    }


@router.get("/statistics")
async def get_ddi_statistics():
    """Get DDI prediction statistics"""
    try:
        ddi_predictor = get_ddi_predictor()
        
        # Get database statistics
        conn = ddi_predictor.database.db_path
        import sqlite3
        
        with sqlite3.connect(conn) as db_conn:
            cursor = db_conn.cursor()
            
            # Count profiles
            cursor.execute("SELECT COUNT(*) FROM cyp450_profiles")
            cyp450_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM transporter_profiles")
            transporter_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM ddi_interactions")
            interaction_count = cursor.fetchone()[0]
            
            # Count by severity
            cursor.execute("SELECT severity, COUNT(*) FROM ddi_interactions GROUP BY severity")
            severity_counts = dict(cursor.fetchall())
            
            # Count by interaction type
            cursor.execute("SELECT interaction_type, COUNT(*) FROM ddi_interactions GROUP BY interaction_type")
            type_counts = dict(cursor.fetchall())
        
        return {
            "status": "success",
            "statistics": {
                "total_cyp450_profiles": cyp450_count,
                "total_transporter_profiles": transporter_count,
                "total_known_interactions": interaction_count,
                "severity_distribution": severity_counts,
                "interaction_type_distribution": type_counts,
                "database_path": str(ddi_predictor.database.db_path)
            }
        }
    
    except Exception as e:
        logger.error(f"Error getting DDI statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))
