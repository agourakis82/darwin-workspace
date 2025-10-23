"""Biomaterials Catalog Service

Service for managing biomaterials catalog with:
- Validated biomaterials from public datasets and research labs
- Custom user-defined biomaterials
- Search, filter, and CRUD operations
- Integration with scaffold analysis pipeline
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime

from loguru import logger

from ..models.biomaterial_properties import (
    BiomaterialProperties,
    MaterialType,
    VALIDATED_BIOMATERIALS,
    HAUSSEN_LAB_MATERIALS,
)


class BiomaterialsCatalogService:
    """
    Service for managing biomaterials catalog
    
    Features:
    - Load validated biomaterials from public datasets
    - Create/edit/delete custom biomaterials
    - Search and filter materials
    - Export material properties for analysis
    - Integration with Dr. Moema Haussen's research materials
    """
    
    def __init__(self, custom_materials_db_path: Optional[Path] = None):
        """
        Initialize biomaterials catalog service
        
        Args:
            custom_materials_db_path: Path to JSON file for custom materials storage
        """
        self.custom_db_path = custom_materials_db_path or Path("data/custom_biomaterials.json")
        self.validated_materials = VALIDATED_BIOMATERIALS.copy()
        self.custom_materials: Dict[str, BiomaterialProperties] = {}
        
        self._load_custom_materials()
        
        haussen_count = len(HAUSSEN_LAB_MATERIALS)
        logger.info(f"Biomaterials Catalog initialized: "
                   f"{len(self.validated_materials)} validated "
                   f"(including {haussen_count} from Haussen lab), "
                   f"{len(self.custom_materials)} custom")
    
    # ==================== VALIDATED MATERIALS ====================
    
    def get_validated_material(self, material_id: str) -> Optional[BiomaterialProperties]:
        """
        Get a validated biomaterial by ID
        
        Args:
            material_id: Unique material identifier
            
        Returns:
            BiomaterialProperties if found, None otherwise
        """
        return self.validated_materials.get(material_id)
    
    def list_validated_materials(
        self,
        material_type: Optional[str] = None,
        tissue_type: Optional[str] = None,
        haussen_lab_only: bool = False
    ) -> List[BiomaterialProperties]:
        """
        List all validated biomaterials with optional filters
        
        Args:
            material_type: Filter by MaterialType (polymer, ceramic, etc.)
            tissue_type: Filter by recommended tissue (bone, skin, etc.)
            haussen_lab_only: Only return materials from Haussen lab
            
        Returns:
            List of BiomaterialProperties
        """
        materials = list(self.validated_materials.values())
        
        if haussen_lab_only:
            materials = [m for m in materials if m.haussen_lab]
        
        if material_type:
            materials = [m for m in materials if m.material_type == material_type]
        
        if tissue_type:
            materials = [
                m for m in materials 
                if m.recommended_tissues and tissue_type in m.recommended_tissues
            ]
        
        return materials
    
    def get_haussen_lab_materials(self) -> List[BiomaterialProperties]:
        """
        Get all materials from Dr. Moema Haussen's research
        
        Returns:
            List of materials with haussen_lab=True
        """
        return [m for m in self.validated_materials.values() if m.haussen_lab]
    
    # ==================== CUSTOM MATERIALS ====================
    
    def create_custom_material(
        self,
        material_data: Dict,
        user_id: Optional[str] = None
    ) -> BiomaterialProperties:
        """
        Create a new custom biomaterial
        
        Args:
            material_data: Dictionary with material properties
            user_id: Optional user identifier
            
        Returns:
            Created BiomaterialProperties
            
        Raises:
            ValueError: If material_id already exists
        """
        # Ensure custom flag and metadata
        material_data["is_custom"] = True
        material_data["created_by"] = user_id
        material_data["created_at"] = datetime.now().isoformat()
        material_data["validation_status"] = "custom"
        
        # Create material
        material = BiomaterialProperties(**material_data)
        
        # Check if ID already exists
        if material.material_id in self.custom_materials:
            raise ValueError(f"Custom material {material.material_id} already exists")
        
        if material.material_id in self.validated_materials:
            raise ValueError(f"Material {material.material_id} conflicts with validated material")
        
        # Store
        self.custom_materials[material.material_id] = material
        self._save_custom_materials()
        
        logger.info(f"Created custom material: {material.name} ({material.material_id})")
        return material
    
    def update_custom_material(
        self,
        material_id: str,
        updates: Dict
    ) -> BiomaterialProperties:
        """
        Update an existing custom biomaterial
        
        Args:
            material_id: Material to update
            updates: Dictionary with fields to update
            
        Returns:
            Updated BiomaterialProperties
            
        Raises:
            ValueError: If material not found or is not custom
        """
        if material_id not in self.custom_materials:
            raise ValueError(f"Custom material {material_id} not found")
        
        material = self.custom_materials[material_id]
        
        # Update fields
        material_dict = material.model_dump()
        material_dict.update(updates)
        
        # Recreate material with updated data
        updated_material = BiomaterialProperties(**material_dict)
        self.custom_materials[material_id] = updated_material
        
        self._save_custom_materials()
        logger.info(f"Updated custom material: {material_id}")
        return updated_material
    
    def delete_custom_material(self, material_id: str) -> bool:
        """
        Delete a custom biomaterial
        
        Args:
            material_id: Material to delete
            
        Returns:
            True if deleted, False if not found
        """
        if material_id in self.custom_materials:
            del self.custom_materials[material_id]
            self._save_custom_materials()
            logger.info(f"Deleted custom material: {material_id}")
            return True
        return False
    
    def get_custom_material(self, material_id: str) -> Optional[BiomaterialProperties]:
        """Get a custom biomaterial by ID"""
        return self.custom_materials.get(material_id)
    
    def list_custom_materials(self) -> List[BiomaterialProperties]:
        """List all custom biomaterials"""
        return list(self.custom_materials.values())
    
    # ==================== UNIFIED ACCESS ====================
    
    def get_material(self, material_id: str) -> Optional[BiomaterialProperties]:
        """
        Get any material (validated or custom)
        
        Args:
            material_id: Material identifier
            
        Returns:
            BiomaterialProperties if found, None otherwise
        """
        return (
            self.validated_materials.get(material_id) or
            self.custom_materials.get(material_id)
        )
    
    def list_all_materials(
        self,
        material_type: Optional[str] = None,
        tissue_type: Optional[str] = None,
        include_custom: bool = True,
        haussen_lab_only: bool = False
    ) -> List[BiomaterialProperties]:
        """
        List all materials with filters
        
        Args:
            material_type: Filter by MaterialType
            tissue_type: Filter by recommended tissue
            include_custom: Include custom materials
            haussen_lab_only: Only Haussen lab materials
            
        Returns:
            Filtered list of BiomaterialProperties
        """
        materials = list(self.validated_materials.values())
        
        if include_custom:
            materials.extend(self.custom_materials.values())
        
        # Apply filters
        if haussen_lab_only:
            materials = [m for m in materials if m.haussen_lab]
        
        if material_type:
            materials = [m for m in materials if m.material_type == material_type]
        
        if tissue_type:
            materials = [
                m for m in materials
                if m.recommended_tissues and tissue_type in m.recommended_tissues
            ]
        
        return materials
    
    # ==================== SEARCH ====================
    
    def search_materials(
        self,
        query: str,
        include_custom: bool = True
    ) -> List[BiomaterialProperties]:
        """
        Search materials by name or ID
        
        Args:
            query: Search query
            include_custom: Include custom materials in search
            
        Returns:
            List of matching BiomaterialProperties
        """
        query_lower = query.lower()
        materials = self.list_all_materials(include_custom=include_custom)
        
        return [
            m for m in materials
            if (query_lower in m.name.lower() or 
                query_lower in m.material_id.lower() or
                (m.notes and query_lower in m.notes.lower()))
        ]
    
    # ==================== STATISTICS ====================
    
    def get_catalog_stats(self) -> Dict:
        """
        Get catalog statistics
        
        Returns:
            Dictionary with catalog statistics
        """
        validated = list(self.validated_materials.values())
        haussen = [m for m in validated if m.haussen_lab]
        
        return {
            "total_validated": len(validated),
            "total_custom": len(self.custom_materials),
            "total_materials": len(validated) + len(self.custom_materials),
            "haussen_lab_materials": len(haussen),
            "materials_by_type": self._count_by_type(validated + list(self.custom_materials.values())),
            "materials_by_tissue": self._count_by_tissue(validated + list(self.custom_materials.values())),
            "fda_approved_count": len([m for m in validated if m.fda_approved]),
        }
    
    def _count_by_type(self, materials: List[BiomaterialProperties]) -> Dict[str, int]:
        """Count materials by type"""
        counts = {}
        for material in materials:
            type_str = material.material_type.value
            counts[type_str] = counts.get(type_str, 0) + 1
        return counts
    
    def _count_by_tissue(self, materials: List[BiomaterialProperties]) -> Dict[str, int]:
        """Count materials by recommended tissue"""
        counts = {}
        for material in materials:
            if material.recommended_tissues:
                for tissue in material.recommended_tissues:
                    counts[tissue] = counts.get(tissue, 0) + 1
        return counts
    
    # ==================== PERSISTENCE ====================
    
    def _load_custom_materials(self):
        """Load custom materials from JSON file"""
        if self.custom_db_path.exists():
            try:
                with open(self.custom_db_path, 'r') as f:
                    data = json.load(f)
                
                for material_id, material_data in data.items():
                    self.custom_materials[material_id] = BiomaterialProperties(**material_data)
                
                logger.info(f"Loaded {len(self.custom_materials)} custom materials from {self.custom_db_path}")
            except Exception as e:
                logger.error(f"Error loading custom materials: {e}")
        else:
            logger.debug(f"Custom materials database not found at {self.custom_db_path}")
    
    def _save_custom_materials(self):
        """Save custom materials to JSON file"""
        try:
            self.custom_db_path.parent.mkdir(parents=True, exist_ok=True)
            
            data = {
                material_id: material.model_dump()
                for material_id, material in self.custom_materials.items()
            }
            
            with open(self.custom_db_path, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            
            logger.debug(f"Saved {len(self.custom_materials)} custom materials to {self.custom_db_path}")
        except Exception as e:
            logger.error(f"Error saving custom materials: {e}")
    
    # ==================== EXPORT ====================
    
    def export_material_for_analysis(self, material_id: str) -> Optional[Dict]:
        """
        Export material properties in format suitable for analysis pipeline
        
        Args:
            material_id: Material to export
            
        Returns:
            Dictionary with essential properties for GNN/KEC analysis
        """
        material = self.get_material(material_id)
        if not material:
            return None
        
        return {
            "material_id": material.material_id,
            "name": material.name,
            "type": material.material_type.value,
            "mechanical": {
                "youngs_modulus": material.youngs_modulus,
                "tensile_strength": material.tensile_strength,
                "compressive_strength": material.compressive_strength,
            },
            "degradation": {
                "type": material.degradation_type.value if material.degradation_type else None,
                "half_life_days": material.half_life_days,
                "rate": material.degradation_rate,
            },
            "density": material.density,
            "biocompatibility": {
                "iso10993": material.biocompatibility_iso10993,
                "fda_approved": material.fda_approved,
                "cell_adhesion_score": material.cell_adhesion_score,
            },
            "recommended_tissues": material.recommended_tissues,
        }


# ==================== SINGLETON INSTANCE ====================

_catalog_service: Optional[BiomaterialsCatalogService] = None

def get_biomaterials_catalog() -> BiomaterialsCatalogService:
    """Get singleton instance of biomaterials catalog service"""
    global _catalog_service
    if _catalog_service is None:
        _catalog_service = BiomaterialsCatalogService()
    return _catalog_service




