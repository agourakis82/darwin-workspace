"""
Metabolite Kinetics API Endpoints
REST API for metabolite kinetics modeling

Endpoints:
- POST /metabolites/simulate: Simulate metabolite kinetics
- GET /metabolites/{drug_id}: Get metabolites for a drug
- POST /metabolites/add: Add metabolite information
- POST /metabolites/profile: Add metabolism profile
- GET /metabolites/pathways: Get metabolism pathways
- POST /metabolites/predict-formation: Predict metabolite formation
- POST /metabolites/predict-effects: Predict active metabolite effects
- GET /metabolites/statistics: Get metabolite statistics
"""

import logging
from typing import Dict, List, Optional, Any
from fastapi import APIRouter, HTTPException, Body, Query
from pydantic import BaseModel, Field

from ..services.pbpk.metabolite_engine import (
    get_metabolite_engine, Metabolite, MetabolismProfile,
    MetaboliteType, MetabolismPathway
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/metabolites", tags=["Metabolite Kinetics"])


# Pydantic models for API
class MetaboliteSimulationRequest(BaseModel):
    """Metabolite simulation request"""
    parent_drug_id: str = Field(..., description="Parent drug ID")
    parent_concentrations: Dict[str, float] = Field(..., description="Parent drug concentrations by compartment")
    simulation_time: float = Field(24.0, description="Simulation time in hours")
    time_step: float = Field(0.1, description="Time step in hours")


class MetaboliteRequest(BaseModel):
    """Metabolite information request"""
    metabolite_id: str = Field(..., description="Metabolite ID")
    parent_drug_id: str = Field(..., description="Parent drug ID")
    name: str = Field(..., description="Metabolite name")
    smiles: str = Field(..., description="SMILES string")
    metabolite_type: str = Field(..., description="Metabolite type")
    formation_pathway: str = Field(..., description="Formation pathway")
    formation_enzyme: str = Field(..., description="Formation enzyme")
    formation_rate: float = Field(..., description="Formation rate constant")
    elimination_rate: float = Field(..., description="Elimination rate constant")
    volume_distribution: float = Field(..., description="Volume of distribution")
    protein_binding: float = Field(..., description="Protein binding fraction")
    clearance: float = Field(..., description="Clearance")
    half_life: float = Field(..., description="Half-life in hours")
    molecular_weight: float = Field(..., description="Molecular weight")
    logp: float = Field(..., description="LogP")
    is_active: bool = Field(False, description="Is pharmacologically active")
    activity_ratio: float = Field(1.0, description="Activity ratio relative to parent")
    toxicity_score: float = Field(0.0, description="Toxicity score (0-1)")


class MetabolismProfileRequest(BaseModel):
    """Metabolism profile request"""
    drug_id: str = Field(..., description="Drug ID")
    drug_name: str = Field(..., description="Drug name")
    metabolites: List[MetaboliteRequest] = Field(..., description="List of metabolites")
    primary_pathways: Dict[str, float] = Field(..., description="Primary metabolism pathways")
    formation_rates: Dict[str, float] = Field(..., description="Formation rates")
    elimination_rates: Dict[str, float] = Field(..., description="Elimination rates")
    total_metabolism_rate: float = Field(..., description="Total metabolism rate")
    active_metabolites: List[str] = Field(..., description="Active metabolite IDs")
    toxic_metabolites: List[str] = Field(..., description="Toxic metabolite IDs")


class MetaboliteFormationRequest(BaseModel):
    """Metabolite formation prediction request"""
    parent_drug_id: str = Field(..., description="Parent drug ID")
    parent_concentration: float = Field(..., description="Parent drug concentration")


class ActiveMetaboliteEffectsRequest(BaseModel):
    """Active metabolite effects prediction request"""
    parent_drug_id: str = Field(..., description="Parent drug ID")
    metabolite_concentrations: Dict[str, float] = Field(..., description="Metabolite concentrations")


class MetaboliteSimulationResponse(BaseModel):
    """Metabolite simulation response"""
    parent_drug_id: str
    simulation_time: float
    parent_concentrations: Dict[str, float]
    metabolite_concentrations: Dict[str, Dict[str, float]]
    total_metabolite_formation: Dict[str, float]
    total_metabolite_elimination: Dict[str, float]
    active_metabolite_exposure: Dict[str, float]
    toxicity_risk: float
    processing_time: float


class MetaboliteListResponse(BaseModel):
    """Metabolite list response"""
    parent_drug_id: str
    metabolites: List[Dict[str, Any]]
    total_metabolites: int
    active_metabolites: int
    toxic_metabolites: int


@router.post("/simulate", response_model=MetaboliteSimulationResponse)
async def simulate_metabolite_kinetics(request: MetaboliteSimulationRequest):
    """
    Simulate metabolite kinetics for a parent drug
    
    Args:
        request: Metabolite simulation request
    
    Returns:
        Metabolite simulation result
    """
    import time
    start_time = time.time()
    
    try:
        metabolite_engine = get_metabolite_engine()
        
        # Run metabolite simulation
        simulation = metabolite_engine.simulate_metabolite_kinetics(
            request.parent_drug_id,
            request.parent_concentrations,
            request.simulation_time,
            request.time_step
        )
        
        processing_time = time.time() - start_time
        
        return MetaboliteSimulationResponse(
            parent_drug_id=simulation.parent_drug_id,
            simulation_time=simulation.simulation_time,
            parent_concentrations=simulation.parent_concentrations,
            metabolite_concentrations=simulation.metabolite_concentrations,
            total_metabolite_formation=simulation.total_metabolite_formation,
            total_metabolite_elimination=simulation.total_metabolite_elimination,
            active_metabolite_exposure=simulation.active_metabolite_exposure,
            toxicity_risk=simulation.toxicity_risk,
            processing_time=processing_time
        )
    
    except Exception as e:
        logger.error(f"Metabolite simulation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{drug_id}", response_model=MetaboliteListResponse)
async def get_metabolites(drug_id: str):
    """
    Get metabolites for a parent drug
    
    Args:
        drug_id: Parent drug ID
    
    Returns:
        List of metabolites
    """
    try:
        metabolite_engine = get_metabolite_engine()
        
        # Get metabolites from database
        metabolites = metabolite_engine.database.get_metabolites(drug_id)
        
        # Convert to dict format
        metabolites_dict = []
        active_count = 0
        toxic_count = 0
        
        for metabolite in metabolites:
            metabolites_dict.append({
                "metabolite_id": metabolite.metabolite_id,
                "parent_drug_id": metabolite.parent_drug_id,
                "name": metabolite.name,
                "smiles": metabolite.smiles,
                "metabolite_type": metabolite.metabolite_type.value,
                "formation_pathway": metabolite.formation_pathway.value,
                "formation_enzyme": metabolite.formation_enzyme,
                "formation_rate": metabolite.formation_rate,
                "elimination_rate": metabolite.elimination_rate,
                "volume_distribution": metabolite.volume_distribution,
                "protein_binding": metabolite.protein_binding,
                "clearance": metabolite.clearance,
                "half_life": metabolite.half_life,
                "molecular_weight": metabolite.molecular_weight,
                "logp": metabolite.logp,
                "is_active": metabolite.is_active,
                "activity_ratio": metabolite.activity_ratio,
                "toxicity_score": metabolite.toxicity_score
            })
            
            if metabolite.is_active:
                active_count += 1
            if metabolite.toxicity_score > 0.5:
                toxic_count += 1
        
        return MetaboliteListResponse(
            parent_drug_id=drug_id,
            metabolites=metabolites_dict,
            total_metabolites=len(metabolites),
            active_metabolites=active_count,
            toxic_metabolites=toxic_count
        )
    
    except Exception as e:
        logger.error(f"Error getting metabolites: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/add")
async def add_metabolite(request: MetaboliteRequest):
    """
    Add metabolite information
    
    Args:
        request: Metabolite information request
    
    Returns:
        Confirmation of metabolite addition
    """
    try:
        metabolite_engine = get_metabolite_engine()
        
        # Convert to Metabolite object
        metabolite = Metabolite(
            metabolite_id=request.metabolite_id,
            parent_drug_id=request.parent_drug_id,
            name=request.name,
            smiles=request.smiles,
            metabolite_type=MetaboliteType(request.metabolite_type),
            formation_pathway=MetabolismPathway(request.formation_pathway),
            formation_enzyme=request.formation_enzyme,
            formation_rate=request.formation_rate,
            elimination_rate=request.elimination_rate,
            volume_distribution=request.volume_distribution,
            protein_binding=request.protein_binding,
            clearance=request.clearance,
            half_life=request.half_life,
            molecular_weight=request.molecular_weight,
            logp=request.logp,
            is_active=request.is_active,
            activity_ratio=request.activity_ratio,
            toxicity_score=request.toxicity_score
        )
        
        # Add to database
        metabolite_engine.database.add_metabolite(metabolite)
        
        return {
            "status": "success",
            "message": f"Metabolite {request.name} added successfully",
            "metabolite_id": request.metabolite_id
        }
    
    except Exception as e:
        logger.error(f"Error adding metabolite: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/profile")
async def add_metabolism_profile(request: MetabolismProfileRequest):
    """
    Add metabolism profile for a drug
    
    Args:
        request: Metabolism profile request
    
    Returns:
        Confirmation of profile addition
    """
    try:
        metabolite_engine = get_metabolite_engine()
        
        # Convert metabolites
        metabolites = []
        for m_req in request.metabolites:
            metabolite = Metabolite(
                metabolite_id=m_req.metabolite_id,
                parent_drug_id=m_req.parent_drug_id,
                name=m_req.name,
                smiles=m_req.smiles,
                metabolite_type=MetaboliteType(m_req.metabolite_type),
                formation_pathway=MetabolismPathway(m_req.formation_pathway),
                formation_enzyme=m_req.formation_enzyme,
                formation_rate=m_req.formation_rate,
                elimination_rate=m_req.elimination_rate,
                volume_distribution=m_req.volume_distribution,
                protein_binding=m_req.protein_binding,
                clearance=m_req.clearance,
                half_life=m_req.half_life,
                molecular_weight=m_req.molecular_weight,
                logp=m_req.logp,
                is_active=m_req.is_active,
                activity_ratio=m_req.activity_ratio,
                toxicity_score=m_req.toxicity_score
            )
            metabolites.append(metabolite)
        
        # Convert primary pathways
        primary_pathways = {MetabolismPathway(k): v for k, v in request.primary_pathways.items()}
        
        # Create metabolism profile
        profile = MetabolismProfile(
            drug_id=request.drug_id,
            drug_name=request.drug_name,
            metabolites=metabolites,
            primary_pathways=primary_pathways,
            formation_rates=request.formation_rates,
            elimination_rates=request.elimination_rates,
            total_metabolism_rate=request.total_metabolism_rate,
            active_metabolites=request.active_metabolites,
            toxic_metabolites=request.toxic_metabolites
        )
        
        # Add to database
        metabolite_engine.database.add_metabolism_profile(profile)
        
        return {
            "status": "success",
            "message": f"Metabolism profile added for {request.drug_name}",
            "drug_id": request.drug_id,
            "total_metabolites": len(metabolites)
        }
    
    except Exception as e:
        logger.error(f"Error adding metabolism profile: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pathways")
async def get_metabolism_pathways():
    """Get available metabolism pathways"""
    return {
        "status": "success",
        "metabolism_pathways": [
            {
                "pathway": "CYP450",
                "description": "Cytochrome P450 enzymes - primary drug metabolism",
                "enzymes": ["CYP1A2", "CYP2B6", "CYP2C8", "CYP2C9", "CYP2C19", "CYP2D6", "CYP2E1", "CYP3A4", "CYP3A5"]
            },
            {
                "pathway": "UGT",
                "description": "UDP-glucuronosyltransferase - glucuronidation",
                "enzymes": ["UGT1A1", "UGT1A3", "UGT1A4", "UGT1A6", "UGT1A9", "UGT2B7", "UGT2B15"]
            },
            {
                "pathway": "SULT",
                "description": "Sulfotransferase - sulfation",
                "enzymes": ["SULT1A1", "SULT1A2", "SULT1A3", "SULT1B1", "SULT1C2", "SULT1E1", "SULT2A1"]
            },
            {
                "pathway": "NAT",
                "description": "N-acetyltransferase - acetylation",
                "enzymes": ["NAT1", "NAT2"]
            },
            {
                "pathway": "MAO",
                "description": "Monoamine oxidase - amine oxidation",
                "enzymes": ["MAO-A", "MAO-B"]
            },
            {
                "pathway": "COMT",
                "description": "Catechol-O-methyltransferase - methylation",
                "enzymes": ["COMT"]
            },
            {
                "pathway": "ALDH",
                "description": "Aldehyde dehydrogenase - aldehyde oxidation",
                "enzymes": ["ALDH1A1", "ALDH1A2", "ALDH1A3", "ALDH2", "ALDH3A1"]
            },
            {
                "pathway": "ADH",
                "description": "Alcohol dehydrogenase - alcohol oxidation",
                "enzymes": ["ADH1A", "ADH1B", "ADH1C", "ADH2", "ADH3", "ADH4", "ADH5", "ADH6", "ADH7"]
            },
            {
                "pathway": "epoxide_hydrolase",
                "description": "Epoxide hydrolase - epoxide hydrolysis",
                "enzymes": ["EPHX1", "EPHX2"]
            },
            {
                "pathway": "esterase",
                "description": "Esterase - ester hydrolysis",
                "enzymes": ["CES1", "CES2", "AChE", "BChE"]
            }
        ]
    }


@router.post("/predict-formation")
async def predict_metabolite_formation(request: MetaboliteFormationRequest):
    """
    Predict metabolite formation rates
    
    Args:
        request: Metabolite formation prediction request
    
    Returns:
        Predicted formation rates
    """
    try:
        metabolite_engine = get_metabolite_engine()
        
        # Predict formation rates
        formation_rates = metabolite_engine.predict_metabolite_formation(
            request.parent_drug_id,
            request.parent_concentration
        )
        
        return {
            "status": "success",
            "parent_drug_id": request.parent_drug_id,
            "parent_concentration": request.parent_concentration,
            "formation_rates": formation_rates,
            "total_metabolites": len(formation_rates)
        }
    
    except Exception as e:
        logger.error(f"Error predicting metabolite formation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/predict-effects")
async def predict_active_metabolite_effects(request: ActiveMetaboliteEffectsRequest):
    """
    Predict active metabolite effects
    
    Args:
        request: Active metabolite effects prediction request
    
    Returns:
        Predicted active metabolite effects
    """
    try:
        metabolite_engine = get_metabolite_engine()
        
        # Predict active metabolite effects
        active_effects = metabolite_engine.predict_active_metabolite_effects(
            request.parent_drug_id,
            request.metabolite_concentrations
        )
        
        return {
            "status": "success",
            "parent_drug_id": request.parent_drug_id,
            "active_metabolite_effects": active_effects,
            "total_active_metabolites": len(active_effects)
        }
    
    except Exception as e:
        logger.error(f"Error predicting active metabolite effects: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/statistics")
async def get_metabolite_statistics():
    """Get metabolite database statistics"""
    try:
        metabolite_engine = get_metabolite_engine()
        
        # Get database statistics
        conn = metabolite_engine.database.db_path
        import sqlite3
        
        with sqlite3.connect(conn) as db_conn:
            cursor = db_conn.cursor()
            
            # Count metabolites
            cursor.execute("SELECT COUNT(*) FROM metabolites")
            total_metabolites = cursor.fetchone()[0]
            
            # Count by type
            cursor.execute("SELECT metabolite_type, COUNT(*) FROM metabolites GROUP BY metabolite_type")
            type_counts = dict(cursor.fetchall())
            
            # Count by pathway
            cursor.execute("SELECT formation_pathway, COUNT(*) FROM metabolites GROUP BY formation_pathway")
            pathway_counts = dict(cursor.fetchall())
            
            # Count active metabolites
            cursor.execute("SELECT COUNT(*) FROM metabolites WHERE is_active = 1")
            active_metabolites = cursor.fetchone()[0]
            
            # Count toxic metabolites
            cursor.execute("SELECT COUNT(*) FROM metabolites WHERE toxicity_score > 0.5")
            toxic_metabolites = cursor.fetchone()[0]
            
            # Count metabolism profiles
            cursor.execute("SELECT COUNT(*) FROM metabolism_profiles")
            metabolism_profiles = cursor.fetchone()[0]
        
        return {
            "status": "success",
            "statistics": {
                "total_metabolites": total_metabolites,
                "active_metabolites": active_metabolites,
                "toxic_metabolites": toxic_metabolites,
                "metabolism_profiles": metabolism_profiles,
                "metabolite_type_distribution": type_counts,
                "pathway_distribution": pathway_counts,
                "database_path": str(metabolite_engine.database.db_path)
            }
        }
    
    except Exception as e:
        logger.error(f"Error getting metabolite statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/types")
async def get_metabolite_types():
    """Get available metabolite types"""
    return {
        "status": "success",
        "metabolite_types": [
            {
                "type": "primary",
                "description": "Direct metabolite of parent drug"
            },
            {
                "type": "secondary",
                "description": "Metabolite of another metabolite"
            },
            {
                "type": "active",
                "description": "Pharmacologically active metabolite"
            },
            {
                "type": "inactive",
                "description": "Pharmacologically inactive metabolite"
            },
            {
                "type": "toxic",
                "description": "Toxic metabolite"
            },
            {
                "type": "reactive",
                "description": "Reactive metabolite"
            }
        ]
    }
