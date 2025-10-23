"""Biomaterials Catalog API Routes

FastAPI endpoints for biomaterials catalog management.
"""

from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query, Body
from pydantic import BaseModel

from ..services.biomaterials_catalog import get_biomaterials_catalog
from ..models.biomaterial_properties import BiomaterialProperties, MaterialType


router = APIRouter(prefix="/biomaterials/catalog", tags=["Biomaterials Catalog"])


# ==================== REQUEST/RESPONSE MODELS ====================

class MaterialSearchRequest(BaseModel):
    """Request model for material search"""
    query: str
    include_custom: bool = True


class MaterialCreateRequest(BaseModel):
    """Request model for creating custom material"""
    material_data: dict
    user_id: Optional[str] = None


class MaterialUpdateRequest(BaseModel):
    """Request model for updating custom material"""
    updates: dict


# ==================== VALIDATED MATERIALS ====================

@router.get("/validated", response_model=List[BiomaterialProperties])
async def list_validated_materials(
    material_type: Optional[str] = Query(None, description="Filter by material type"),
    tissue_type: Optional[str] = Query(None, description="Filter by recommended tissue"),
    haussen_lab_only: bool = Query(False, description="Only Haussen lab materials")
):
    """
    List all validated biomaterials from public datasets and research labs
    
    Filters:
    - material_type: polymer, ceramic, metal, composite, natural, hydrogel
    - tissue_type: bone, skin, cartilage, vascular, etc.
    - haussen_lab_only: Only materials from Dr. Moema Haussen's research (PUCRS)
    """
    catalog = get_biomaterials_catalog()
    return catalog.list_validated_materials(material_type, tissue_type, haussen_lab_only)


@router.get("/validated/{material_id}", response_model=BiomaterialProperties)
async def get_validated_material(material_id: str):
    """Get a specific validated biomaterial by ID"""
    catalog = get_biomaterials_catalog()
    material = catalog.get_validated_material(material_id)
    if not material:
        raise HTTPException(status_code=404, detail=f"Material {material_id} not found")
    return material


@router.get("/haussen-lab", response_model=List[BiomaterialProperties])
async def list_haussen_lab_materials():
    """
    List all materials from Dr. Moema de Alencar Haussen's research (PUCRS)
    
    Includes materials from her supervised theses and research projects:
    - Silk Fibroin/PLDLA blend (3D printing for bone)
    - PDLLA-TMC (vascular grafts)
    - Alginate microspheres (drug delivery)
    - Carboapatite and Zincoapatite nanoparticles
    - Polyurethane (cartilage scaffolds)
    - And more...
    """
    catalog = get_biomaterials_catalog()
    return catalog.get_haussen_lab_materials()


# ==================== CUSTOM MATERIALS ====================

@router.post("/custom", response_model=BiomaterialProperties, status_code=201)
async def create_custom_material(
    material_data: dict = Body(..., description="Material properties"),
    user_id: Optional[str] = Body(None, description="User identifier")
):
    """
    Create a new custom biomaterial
    
    Required fields:
    - material_id: Unique identifier
    - name: Material name
    - material_type: polymer/ceramic/metal/composite/natural/hydrogel
    
    Optional fields:
    - All other BiomaterialProperties fields
    """
    catalog = get_biomaterials_catalog()
    try:
        return catalog.create_custom_material(material_data, user_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating material: {str(e)}")


@router.put("/custom/{material_id}", response_model=BiomaterialProperties)
async def update_custom_material(
    material_id: str,
    updates: dict = Body(..., description="Fields to update")
):
    """Update an existing custom biomaterial"""
    catalog = get_biomaterials_catalog()
    try:
        return catalog.update_custom_material(material_id, updates)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating material: {str(e)}")


@router.delete("/custom/{material_id}", status_code=204)
async def delete_custom_material(material_id: str):
    """Delete a custom biomaterial"""
    catalog = get_biomaterials_catalog()
    success = catalog.delete_custom_material(material_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Custom material {material_id} not found")
    return None


@router.get("/custom", response_model=List[BiomaterialProperties])
async def list_custom_materials():
    """List all custom biomaterials"""
    catalog = get_biomaterials_catalog()
    return catalog.list_custom_materials()


@router.get("/custom/{material_id}", response_model=BiomaterialProperties)
async def get_custom_material(material_id: str):
    """Get a specific custom biomaterial"""
    catalog = get_biomaterials_catalog()
    material = catalog.get_custom_material(material_id)
    if not material:
        raise HTTPException(status_code=404, detail=f"Custom material {material_id} not found")
    return material


# ==================== UNIFIED ACCESS ====================

@router.get("/all", response_model=List[BiomaterialProperties])
async def list_all_materials(
    material_type: Optional[str] = Query(None, description="Filter by material type"),
    tissue_type: Optional[str] = Query(None, description="Filter by recommended tissue"),
    include_custom: bool = Query(True, description="Include custom materials"),
    haussen_lab_only: bool = Query(False, description="Only Haussen lab materials")
):
    """
    List all materials (validated + custom) with filters
    
    This endpoint combines both validated and custom materials.
    Use filters to narrow down results.
    """
    catalog = get_biomaterials_catalog()
    return catalog.list_all_materials(material_type, tissue_type, include_custom, haussen_lab_only)


@router.get("/search", response_model=List[BiomaterialProperties])
async def search_materials(
    q: str = Query(..., description="Search query (name or ID)"),
    include_custom: bool = Query(True, description="Include custom materials")
):
    """
    Search materials by name or ID
    
    Searches in:
    - Material name
    - Material ID
    - Notes field
    """
    catalog = get_biomaterials_catalog()
    return catalog.search_materials(q, include_custom)


@router.get("/{material_id}", response_model=BiomaterialProperties)
async def get_material(material_id: str):
    """
    Get any material (validated or custom) by ID
    
    This is a convenience endpoint that searches both validated and custom materials.
    """
    catalog = get_biomaterials_catalog()
    material = catalog.get_material(material_id)
    if not material:
        raise HTTPException(status_code=404, detail=f"Material {material_id} not found")
    return material


# ==================== STATISTICS & EXPORT ====================

@router.get("/stats/summary", response_model=dict)
async def get_catalog_stats():
    """
    Get catalog statistics
    
    Returns:
    - Total materials count (validated + custom)
    - Haussen lab materials count
    - Materials by type
    - Materials by tissue
    - FDA approved count
    """
    catalog = get_biomaterials_catalog()
    return catalog.get_catalog_stats()


@router.get("/export/{material_id}", response_model=dict)
async def export_material_for_analysis(material_id: str):
    """
    Export material properties for scaffold analysis pipeline
    
    Returns simplified format with:
    - Mechanical properties (Young's modulus, strength)
    - Degradation kinetics
    - Biocompatibility scores
    
    Used for material-aware GNN predictions and KEC analysis.
    """
    catalog = get_biomaterials_catalog()
    export_data = catalog.export_material_for_analysis(material_id)
    if not export_data:
        raise HTTPException(status_code=404, detail=f"Material {material_id} not found")
    return export_data


# ==================== HEALTH CHECK ====================

@router.get("/health", response_model=dict)
async def catalog_health():
    """Health check for biomaterials catalog service"""
    catalog = get_biomaterials_catalog()
    stats = catalog.get_catalog_stats()
    
    return {
        "status": "healthy",
        "service": "biomaterials_catalog",
        "materials_count": stats["total_materials"],
        "haussen_lab_count": stats["haussen_lab_materials"],
    }




