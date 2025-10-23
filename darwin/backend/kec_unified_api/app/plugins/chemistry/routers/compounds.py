"""
Compound Registry API Endpoints
Provides REST API for compound management

Endpoints:
- POST /register: Register new compound
- GET /:id: Get compound details
- PUT /:id: Update compound
- DELETE /:id: Delete compound
- GET /search: Search compounds
- POST /:id/pk-parameters: Add PK data
- POST /:id/toxicity: Add toxicity data
- POST /:id/quantum-compute: Trigger quantum calculations
"""

import logging
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, Body
from pydantic import BaseModel, Field

from ..services.pbpk.compound_registry import (
    get_compound_registry,
    Compound,
    PKParameters,
    ToxicityRecord,
    QuantumParameters as QP
)
from ..services.pbpk.drugbank_client import get_drugbank_client
from ..services.pbpk.toxicology_client import get_toxicology_client
from ..services.pbpk.quantum_pharmacology import get_quantum_pipeline
from ..services.pbpk.pbpk_validation import get_pbpk_validator, generate_mock_predictions

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/compounds", tags=["Compound Registry"])


# Pydantic models for API
class CompoundRegisterRequest(BaseModel):
    name: str = Field(..., description="Compound name")
    smiles: str = Field(..., description="SMILES string")
    source: str = Field("User", description="Data source")
    drugbank_id: Optional[str] = Field(None, description="DrugBank ID")
    chembl_id: Optional[str] = Field(None, description="ChEMBL ID")


class CompoundResponse(BaseModel):
    id: Optional[int]
    name: str
    smiles: str
    inchi: Optional[str]
    inchikey: Optional[str]
    molecular_formula: Optional[str]
    molecular_weight: Optional[float]
    created_at: Optional[str]
    updated_at: Optional[str]
    source: str
    drugbank_id: Optional[str]
    chembl_id: Optional[str]


class PKParametersRequest(BaseModel):
    parameter_type: str = Field(..., description="experimental, predicted, or literature")
    clearance_hepatic: Optional[float] = Field(None, description="Hepatic clearance (L/h)")
    clearance_renal: Optional[float] = Field(None, description="Renal clearance (L/h)")
    vd: Optional[float] = Field(None, description="Volume of distribution (L)")
    fu_plasma: Optional[float] = Field(None, description="Fraction unbound in plasma (0-1)")
    cmax: Optional[float] = Field(None, description="Max concentration (mg/L)")
    tmax: Optional[float] = Field(None, description="Time to max concentration (h)")
    half_life: Optional[float] = Field(None, description="Half-life (h)")
    auc: Optional[float] = Field(None, description="Area under curve (mg*h/L)")
    source_reference: Optional[str] = Field(None, description="Literature reference")
    confidence_score: float = Field(0.5, description="Confidence (0-1)")


class ToxicityDataRequest(BaseModel):
    endpoint: str = Field(..., description="Toxicity endpoint")
    value: Optional[float] = Field(None, description="Toxicity value")
    unit: Optional[str] = Field(None, description="Unit")
    assay_type: Optional[str] = Field(None, description="Assay type")
    source: str = Field("unknown", description="Data source")
    confidence_score: float = Field(0.5, description="Confidence (0-1)")


@router.post("/register", response_model=CompoundResponse)
async def register_compound(request: CompoundRegisterRequest):
    """
    Register a new chemical compound
    
    Args:
        request: Compound registration data
    
    Returns:
        Registered compound with assigned ID
    """
    try:
        registry = get_compound_registry()
        
        compound = registry.register_compound(
            name=request.name,
            smiles=request.smiles,
            source=request.source,
            drugbank_id=request.drugbank_id,
            chembl_id=request.chembl_id
        )
        
        if compound is None:
            raise HTTPException(
                status_code=400,
                detail="Invalid SMILES or compound registration failed"
            )
        
        return CompoundResponse(**compound.__dict__)
    
    except Exception as e:
        logger.error(f"Error registering compound: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{compound_id}", response_model=CompoundResponse)
async def get_compound(compound_id: int):
    """Get compound by ID"""
    try:
        registry = get_compound_registry()
        compound = registry.get_compound_by_id(compound_id)
        
        if compound is None:
            raise HTTPException(status_code=404, detail="Compound not found")
        
        return CompoundResponse(**compound.__dict__)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting compound: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search", response_model=List[CompoundResponse])
async def search_compounds(
    q: str = Query(..., description="Search query (name, SMILES, ID)"),
    limit: int = Query(10, ge=1, le=100, description="Max results")
):
    """Search compounds"""
    try:
        registry = get_compound_registry()
        compounds = registry.search_compounds(q, limit)
        
        return [CompoundResponse(**c.__dict__) for c in compounds]
    
    except Exception as e:
        logger.error(f"Error searching compounds: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{compound_id}/pk-parameters")
async def add_pk_parameters(
    compound_id: int,
    request: PKParametersRequest
):
    """Add PK parameters for a compound"""
    try:
        registry = get_compound_registry()
        
        # Verify compound exists
        compound = registry.get_compound_by_id(compound_id)
        if compound is None:
            raise HTTPException(status_code=404, detail="Compound not found")
        
        # Create PK parameters object
        pk_params = PKParameters(
            compound_id=compound_id,
            **request.dict()
        )
        
        success = registry.add_pk_parameters(compound_id, pk_params)
        
        if not success:
            raise HTTPException(
                status_code=500,
                detail="Failed to add PK parameters"
            )
        
        return {"status": "success", "message": "PK parameters added"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding PK parameters: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{compound_id}/pk-parameters")
async def get_pk_parameters(
    compound_id: int,
    parameter_type: Optional[str] = Query(None, description="Filter by type")
):
    """Get PK parameters for a compound"""
    try:
        registry = get_compound_registry()
        pk_params = registry.get_pk_parameters(compound_id, parameter_type)
        
        return {"compound_id": compound_id, "pk_parameters": pk_params}
    
    except Exception as e:
        logger.error(f"Error getting PK parameters: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{compound_id}/toxicity")
async def add_toxicity_data(
    compound_id: int,
    request: ToxicityDataRequest
):
    """Add toxicity data for a compound"""
    try:
        registry = get_compound_registry()
        
        # Verify compound exists
        compound = registry.get_compound_by_id(compound_id)
        if compound is None:
            raise HTTPException(status_code=404, detail="Compound not found")
        
        # Create toxicity record
        tox_record = ToxicityRecord(
            compound_id=compound_id,
            **request.dict()
        )
        
        success = registry.add_toxicity_data(compound_id, tox_record)
        
        if not success:
            raise HTTPException(
                status_code=500,
                detail="Failed to add toxicity data"
            )
        
        return {"status": "success", "message": "Toxicity data added"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding toxicity data: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{compound_id}/toxicity")
async def get_toxicity_data(compound_id: int):
    """Get toxicity data for a compound"""
    try:
        registry = get_compound_registry()
        tox_data = registry.get_toxicity_data(compound_id)
        
        return {"compound_id": compound_id, "toxicity_data": tox_data}
    
    except Exception as e:
        logger.error(f"Error getting toxicity data: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{compound_id}/quantum-compute")
async def compute_quantum_properties(
    compound_id: int,
    method: str = Query("PM6", description="Quantum method (PM6, PM7, DFT-B3LYP)")
):
    """Trigger quantum property calculation for a compound"""
    try:
        registry = get_compound_registry()
        
        # Get compound
        compound = registry.get_compound_by_id(compound_id)
        if compound is None:
            raise HTTPException(status_code=404, detail="Compound not found")
        
        # Compute quantum properties
        quantum_pipeline = get_quantum_pipeline()
        props = quantum_pipeline.compute_properties(compound.smiles, method)
        
        if props.error:
            raise HTTPException(
                status_code=500,
                detail=f"Quantum computation error: {props.error}"
            )
        
        return {
            "status": "success",
            "compound_id": compound_id,
            "properties": {
                "homo_energy": props.homo_energy,
                "lumo_energy": props.lumo_energy,
                "homo_lumo_gap": props.homo_lumo_gap,
                "ionization_potential": props.ionization_potential,
                "electron_affinity": props.electron_affinity,
                "chemical_hardness": props.chemical_hardness,
                "dipole_moment": props.dipole_moment,
                "computation_time": props.computation_time,
                "method": props.method
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error computing quantum properties: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{compound_id}/import-drugbank")
async def import_from_drugbank(compound_id: int):
    """Import PK/toxicity data from DrugBank for a compound"""
    try:
        registry = get_compound_registry()
        
        # Get compound
        compound = registry.get_compound_by_id(compound_id)
        if compound is None:
            raise HTTPException(status_code=404, detail="Compound not found")
        
        if not compound.drugbank_id:
            raise HTTPException(
                status_code=400,
                detail="Compound has no DrugBank ID"
            )
        
        # Fetch from DrugBank
        drugbank_client = get_drugbank_client()
        pk_data = drugbank_client.get_drug_pk_parameters(compound.drugbank_id)
        
        if not pk_data:
            raise HTTPException(
                status_code=404,
                detail="No data found in DrugBank"
            )
        
        # TODO: Parse and store PK parameters
        
        return {
            "status": "success",
            "message": "Data imported from DrugBank",
            "data": pk_data
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error importing from DrugBank: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[CompoundResponse])
async def list_compounds(limit: int = Query(100, ge=1, le=1000)):
    """List all registered compounds"""
    try:
        registry = get_compound_registry()
        compounds = registry.list_all_compounds(limit)
        
        return [CompoundResponse(**c.__dict__) for c in compounds]
    
    except Exception as e:
        logger.error(f"Error listing compounds: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{compound_id}")
async def delete_compound(compound_id: int):
    """Delete a compound and all associated data"""
    try:
        registry = get_compound_registry()
        success = registry.delete_compound(compound_id)
        
        if not success:
            raise HTTPException(
                status_code=500,
                detail="Failed to delete compound"
            )
        
        return {"status": "success", "message": f"Compound {compound_id} deleted"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting compound: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/validate-pbpk")
async def validate_pbpk_model(
    predictions: Optional[Dict[str, Dict[str, float]]] = Body(None, description="Custom predictions (optional)")
):
    """
    Validate PBPK model against benchmark drugs
    
    Args:
        predictions: Optional custom predictions dict
                   If None, uses mock predictions for demonstration
    
    Returns:
        Comprehensive validation report
    """
    try:
        validator = get_pbpk_validator()
        
        # Use provided predictions or generate mock ones
        if predictions is None:
            predictions = generate_mock_predictions()
            logger.info("Using mock predictions for validation demonstration")
        
        # Validate all drugs
        results = validator.validate_all(predictions)
        
        # Generate comprehensive report
        report = validator.generate_report(results)
        
        return {
            "status": "success",
            "validation_report": report,
            "note": "This is a validation framework. Connect to actual PBPK model for real predictions."
        }
    
    except Exception as e:
        logger.error(f"Error validating PBPK model: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/validation-drugs")
async def get_validation_drugs():
    """Get list of benchmark drugs used for PBPK validation"""
    try:
        validator = get_pbpk_validator()
        
        drugs_info = []
        for drug_key, lit_data in validator.validation_drugs.items():
            drugs_info.append({
                "drug_name": lit_data.drug_name,
                "drugbank_id": lit_data.drugbank_id,
                "dose_mg": lit_data.dose_mg,
                "route": lit_data.route,
                "reference": lit_data.reference,
                "pk_parameters": {
                    "cmax_mg_l": lit_data.cmax_mg_l,
                    "tmax_h": lit_data.tmax_h,
                    "auc_mg_h_l": lit_data.auc_mg_h_l,
                    "half_life_h": lit_data.half_life_h,
                    "clearance_l_h": lit_data.clearance_l_h,
                    "vd_l": lit_data.vd_l
                }
            })
        
        return {
            "status": "success",
            "validation_drugs": drugs_info,
            "total_drugs": len(drugs_info)
        }
    
    except Exception as e:
        logger.error(f"Error getting validation drugs: {e}")
        raise HTTPException(status_code=500, detail=str(e))

