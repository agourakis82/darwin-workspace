"""Unit tests for Biomaterials Catalog Service"""

import pytest
import tempfile
from pathlib import Path

from darwin.backend.kec_unified_api.app.plugins.biomaterials.services.biomaterials_catalog import (
    BiomaterialsCatalogService
)
from darwin.backend.kec_unified_api.app.plugins.biomaterials.models.biomaterial_properties import (
    BiomaterialProperties,
    MaterialType,
    DegradationType,
    HAUSSEN_LAB_MATERIALS,
)


class TestBiomaterialsCatalogService:
    """Tests for BiomaterialsCatalogService"""
    
    @pytest.fixture
    def temp_db_path(self):
        """Temporary database file for testing"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            path = Path(f.name)
        yield path
        if path.exists():
            path.unlink()
    
    @pytest.fixture
    def catalog_service(self, temp_db_path):
        """Catalog service with temporary database"""
        return BiomaterialsCatalogService(custom_materials_db_path=temp_db_path)
    
    # ==================== INITIALIZATION ====================
    
    def test_service_initialization(self, catalog_service):
        """Test service initializes correctly"""
        assert len(catalog_service.validated_materials) > 0
        assert len(catalog_service.custom_materials) == 0
    
    def test_haussen_materials_loaded(self, catalog_service):
        """Test Haussen lab materials are loaded"""
        haussen_materials = catalog_service.get_haussen_lab_materials()
        assert len(haussen_materials) == len(HAUSSEN_LAB_MATERIALS)
        assert all(m.haussen_lab for m in haussen_materials)
    
    # ==================== VALIDATED MATERIALS ====================
    
    def test_get_validated_material(self, catalog_service):
        """Test getting a validated material"""
        material = catalog_service.get_validated_material("pcl")
        assert material is not None
        assert material.name == "Polycaprolactone (PCL)"
        assert material.material_type == MaterialType.POLYMER
    
    def test_get_validated_material_not_found(self, catalog_service):
        """Test getting non-existent material returns None"""
        material = catalog_service.get_validated_material("nonexistent")
        assert material is None
    
    def test_list_validated_materials(self, catalog_service):
        """Test listing all validated materials"""
        materials = catalog_service.list_validated_materials()
        assert len(materials) > 0
        assert all(not m.is_custom for m in materials)
    
    def test_filter_by_material_type(self, catalog_service):
        """Test filtering by material type"""
        polymers = catalog_service.list_validated_materials(material_type="polymer")
        assert len(polymers) > 0
        assert all(m.material_type == MaterialType.POLYMER for m in polymers)
    
    def test_filter_by_tissue_type(self, catalog_service):
        """Test filtering by tissue type"""
        bone_materials = catalog_service.list_validated_materials(tissue_type="bone")
        assert len(bone_materials) > 0
        assert all(
            m.recommended_tissues and "bone" in m.recommended_tissues 
            for m in bone_materials
        )
    
    def test_filter_haussen_lab_only(self, catalog_service):
        """Test filtering for Haussen lab materials only"""
        haussen = catalog_service.list_validated_materials(haussen_lab_only=True)
        assert len(haussen) > 0
        assert all(m.haussen_lab for m in haussen)
    
    # ==================== HAUSSEN LAB MATERIALS ====================
    
    def test_get_haussen_lab_materials(self, catalog_service):
        """Test getting all Haussen lab materials"""
        materials = catalog_service.get_haussen_lab_materials()
        assert len(materials) == len(HAUSSEN_LAB_MATERIALS)
        
        # Check specific materials
        material_ids = [m.material_id for m in materials]
        assert "fibroin_pldla_haussen_001" in material_ids
        assert "pdlla_tmc_haussen_002" in material_ids
        assert "carboapatite_haussen_004" in material_ids
    
    def test_haussen_material_properties(self, catalog_service):
        """Test specific Haussen material properties"""
        fibroin = catalog_service.get_validated_material("fibroin_pldla_blend")
        assert fibroin is not None
        assert fibroin.haussen_lab is True
        assert fibroin.validation_status == "haussen_validated"
        assert "bone" in fibroin.recommended_tissues
        assert "Dra. Moema" in str(fibroin.references)
    
    # ==================== CUSTOM MATERIALS ====================
    
    def test_create_custom_material(self, catalog_service):
        """Test creating a custom material"""
        material_data = {
            "material_id": "custom_001",
            "name": "Custom Polymer",
            "material_type": "polymer",
            "density": 1.2,
            "youngs_modulus": 500,
        }
        
        material = catalog_service.create_custom_material(material_data, user_id="test_user")
        
        assert material.material_id == "custom_001"
        assert material.is_custom is True
        assert material.created_by == "test_user"
        assert material.validation_status == "custom"
        assert material.created_at is not None
    
    def test_create_duplicate_custom_material_fails(self, catalog_service):
        """Test creating duplicate custom material fails"""
        material_data = {
            "material_id": "custom_002",
            "name": "Custom Material",
            "material_type": "polymer",
        }
        
        catalog_service.create_custom_material(material_data)
        
        with pytest.raises(ValueError, match="already exists"):
            catalog_service.create_custom_material(material_data)
    
    def test_create_custom_conflicting_with_validated_fails(self, catalog_service):
        """Test custom material can't use validated material ID"""
        material_data = {
            "material_id": "pcl",  # Conflicts with validated PCL
            "name": "My PCL",
            "material_type": "polymer",
        }
        
        with pytest.raises(ValueError, match="conflicts with validated"):
            catalog_service.create_custom_material(material_data)
    
    def test_update_custom_material(self, catalog_service):
        """Test updating a custom material"""
        # Create material
        material_data = {
            "material_id": "custom_003",
            "name": "Original Name",
            "material_type": "polymer",
            "density": 1.0,
        }
        catalog_service.create_custom_material(material_data)
        
        # Update
        updates = {
            "name": "Updated Name",
            "density": 1.5,
            "notes": "Test notes"
        }
        updated = catalog_service.update_custom_material("custom_003", updates)
        
        assert updated.name == "Updated Name"
        assert updated.density == 1.5
        assert updated.notes == "Test notes"
    
    def test_update_nonexistent_custom_material_fails(self, catalog_service):
        """Test updating non-existent custom material fails"""
        with pytest.raises(ValueError, match="not found"):
            catalog_service.update_custom_material("nonexistent", {"name": "New Name"})
    
    def test_delete_custom_material(self, catalog_service):
        """Test deleting a custom material"""
        # Create material
        material_data = {
            "material_id": "custom_004",
            "name": "To Delete",
            "material_type": "polymer",
        }
        catalog_service.create_custom_material(material_data)
        
        # Delete
        success = catalog_service.delete_custom_material("custom_004")
        assert success is True
        
        # Verify deleted
        material = catalog_service.get_custom_material("custom_004")
        assert material is None
    
    def test_delete_nonexistent_custom_material(self, catalog_service):
        """Test deleting non-existent material returns False"""
        success = catalog_service.delete_custom_material("nonexistent")
        assert success is False
    
    def test_list_custom_materials(self, catalog_service):
        """Test listing custom materials"""
        # Create a few
        for i in range(3):
            catalog_service.create_custom_material({
                "material_id": f"custom_{i}",
                "name": f"Custom {i}",
                "material_type": "polymer",
            })
        
        custom_materials = catalog_service.list_custom_materials()
        assert len(custom_materials) == 3
        assert all(m.is_custom for m in custom_materials)
    
    # ==================== UNIFIED ACCESS ====================
    
    def test_get_material_validated(self, catalog_service):
        """Test get_material finds validated materials"""
        material = catalog_service.get_material("pcl")
        assert material is not None
        assert material.is_custom is False
    
    def test_get_material_custom(self, catalog_service):
        """Test get_material finds custom materials"""
        catalog_service.create_custom_material({
            "material_id": "custom_005",
            "name": "Custom",
            "material_type": "polymer",
        })
        
        material = catalog_service.get_material("custom_005")
        assert material is not None
        assert material.is_custom is True
    
    def test_list_all_materials(self, catalog_service):
        """Test listing all materials includes both validated and custom"""
        # Add custom material
        catalog_service.create_custom_material({
            "material_id": "custom_006",
            "name": "Custom",
            "material_type": "polymer",
        })
        
        all_materials = catalog_service.list_all_materials(include_custom=True)
        custom_count = len(catalog_service.custom_materials)
        validated_count = len(catalog_service.validated_materials)
        
        assert len(all_materials) == validated_count + custom_count
    
    def test_list_all_materials_exclude_custom(self, catalog_service):
        """Test listing all materials can exclude custom"""
        catalog_service.create_custom_material({
            "material_id": "custom_007",
            "name": "Custom",
            "material_type": "polymer",
        })
        
        materials = catalog_service.list_all_materials(include_custom=False)
        assert all(not m.is_custom for m in materials)
    
    # ==================== SEARCH ====================
    
    def test_search_by_name(self, catalog_service):
        """Test searching by material name"""
        results = catalog_service.search_materials("polycaprolactone")
        assert len(results) > 0
        assert any("Polycaprolactone" in m.name for m in results)
    
    def test_search_case_insensitive(self, catalog_service):
        """Test search is case-insensitive"""
        results = catalog_service.search_materials("POLYCAPROLACTONE")
        assert len(results) > 0
    
    def test_search_by_id(self, catalog_service):
        """Test searching by material ID"""
        results = catalog_service.search_materials("pcl")
        assert len(results) > 0
        assert any("pcl" in m.material_id for m in results)
    
    def test_search_haussen_materials(self, catalog_service):
        """Test searching for Haussen materials"""
        results = catalog_service.search_materials("haussen")
        assert len(results) > 0
        # Should find materials with "haussen" in ID
    
    # ==================== STATISTICS ====================
    
    def test_get_catalog_stats(self, catalog_service):
        """Test getting catalog statistics"""
        stats = catalog_service.get_catalog_stats()
        
        assert "total_validated" in stats
        assert "total_custom" in stats
        assert "total_materials" in stats
        assert "haussen_lab_materials" in stats
        assert "materials_by_type" in stats
        assert "materials_by_tissue" in stats
        
        assert stats["total_validated"] > 0
        assert stats["haussen_lab_materials"] == len(HAUSSEN_LAB_MATERIALS)
    
    def test_materials_by_type_count(self, catalog_service):
        """Test counting materials by type"""
        stats = catalog_service.get_catalog_stats()
        type_counts = stats["materials_by_type"]
        
        assert "polymer" in type_counts
        assert "ceramic" in type_counts
        assert type_counts["polymer"] > 0
    
    def test_materials_by_tissue_count(self, catalog_service):
        """Test counting materials by tissue"""
        stats = catalog_service.get_catalog_stats()
        tissue_counts = stats["materials_by_tissue"]
        
        assert "bone" in tissue_counts
        assert tissue_counts["bone"] > 0
    
    # ==================== EXPORT ====================
    
    def test_export_material_for_analysis(self, catalog_service):
        """Test exporting material for analysis pipeline"""
        export = catalog_service.export_material_for_analysis("pcl")
        
        assert export is not None
        assert "material_id" in export
        assert "mechanical" in export
        assert "degradation" in export
        assert "biocompatibility" in export
        
        assert export["mechanical"]["youngs_modulus"] is not None
    
    def test_export_nonexistent_material(self, catalog_service):
        """Test exporting non-existent material returns None"""
        export = catalog_service.export_material_for_analysis("nonexistent")
        assert export is None
    
    # ==================== PERSISTENCE ====================
    
    def test_custom_materials_persistence(self, temp_db_path):
        """Test custom materials are saved and loaded"""
        # Create service and add material
        service1 = BiomaterialsCatalogService(custom_materials_db_path=temp_db_path)
        service1.create_custom_material({
            "material_id": "persistent_001",
            "name": "Persistent Material",
            "material_type": "polymer",
            "density": 1.5,
        })
        
        # Create new service instance (simulating restart)
        service2 = BiomaterialsCatalogService(custom_materials_db_path=temp_db_path)
        
        # Check material was loaded
        material = service2.get_custom_material("persistent_001")
        assert material is not None
        assert material.name == "Persistent Material"
        assert material.density == 1.5

