"""Integration tests for material-aware predictions

Tests the integration of biomaterials catalog with GNN Predictor and KEC Calculator
"""

import pytest
import asyncio
from unittest.mock import Mock, MagicMock

from darwin.backend.kec_unified_api.app.plugins.biomaterials.services.gnn_predictor import (
    GNNPredictor, GNNSuggestion
)
from darwin.backend.kec_unified_api.app.services.kec_calculator import KECCalculatorService
from darwin.backend.kec_unified_api.app.plugins.biomaterials.services.biomaterials_catalog import (
    get_biomaterials_catalog
)


class TestMaterialAwareGNNPredictor:
    """Tests for material-aware GNN predictions"""
    
    @pytest.fixture
    def mock_processor(self):
        """Mock MicroCT processor"""
        processor = Mock()
        processor.get_metrics = Mock(return_value={
            "summary": {
                "porosity": 0.7,
                "surface_area": 1e6,
                "surface_area_density": 1.0,
                "voxel_count": 1e6,
                "permeability_index": 0.8,
                "void_volume": 7e5,
                "solid_volume": 3e5,
            }
        })
        return processor
    
    @pytest.fixture
    def mock_percolation_analyzer(self):
        """Mock percolation analyzer"""
        analyzer = Mock()
        
        async def mock_compute(file_id, threshold):
            result = Mock()
            result.axis_percolation = {
                "x": {"percolates": True},
                "y": {"percolates": True},
                "z": {"percolates": True}
            }
            return result
        
        analyzer.compute = mock_compute
        return analyzer
    
    @pytest.fixture
    def gnn_predictor(self, mock_processor, mock_percolation_analyzer):
        """GNN predictor with mocked dependencies"""
        return GNNPredictor(mock_processor, mock_percolation_analyzer)
    
    @pytest.mark.asyncio
    async def test_predict_without_material(self, gnn_predictor):
        """Test prediction without material (baseline)"""
        result = await gnn_predictor.predict("test_file_001")
        
        assert result.file_id == "test_file_001"
        assert result.porosity > 0
        assert result.material_id is None
        assert result.predicted_youngs_modulus is None
    
    @pytest.mark.asyncio
    async def test_predict_with_pcl_material(self, gnn_predictor):
        """Test prediction with PCL material"""
        result = await gnn_predictor.predict("test_file_002", material_id="pcl")
        
        assert result.material_id == "pcl"
        assert result.predicted_youngs_modulus is not None
        assert result.predicted_youngs_modulus < 400  # Less than bulk due to porosity
        
        # Check Gibson-Ashby scaling
        # E_scaffold = E_solid * (1 - porosity)^2
        # With porosity ~0.7, should be ~0.09 * 400 = 36 MPa
        assert 20 < result.predicted_youngs_modulus < 50
    
    @pytest.mark.asyncio
    async def test_predict_with_plga_material(self, gnn_predictor):
        """Test prediction with PLGA 50:50"""
        result = await gnn_predictor.predict("test_file_003", material_id="plga_50_50")
        
        assert result.material_id == "plga_50_50"
        assert result.predicted_youngs_modulus is not None
        assert result.predicted_tensile_strength is not None
        assert result.predicted_degradation_time is not None
        
        # PLGA has E ~ 2000 MPa
        assert result.predicted_youngs_modulus < 2000
        
        # Degradation time should be less than base half-life (45 days) due to surface area
        assert result.predicted_degradation_time < 45
    
    @pytest.mark.asyncio
    async def test_predict_with_hydroxyapatite(self, gnn_predictor):
        """Test prediction with Hydroxyapatite (ceramic)"""
        result = await gnn_predictor.predict("test_file_004", material_id="hydroxyapatite")
        
        assert result.material_id == "hydroxyapatite"
        assert result.predicted_youngs_modulus is not None
        
        # HA has very high E ~ 114,000 MPa
        assert result.predicted_youngs_modulus > 1000  # Still high even with porosity
    
    @pytest.mark.asyncio
    async def test_predict_with_collagen(self, gnn_predictor):
        """Test prediction with Collagen Type I (soft material)"""
        result = await gnn_predictor.predict("test_file_005", material_id="collagen_type1")
        
        assert result.material_id == "collagen_type1"
        assert result.predicted_youngs_modulus is not None
        
        # Collagen has low E ~ 5 MPa
        assert result.predicted_youngs_modulus < 5
        assert result.predicted_degradation_time is not None
        assert result.predicted_degradation_time < 14  # Fast degradation
    
    @pytest.mark.asyncio
    async def test_metadata_includes_material_info(self, gnn_predictor):
        """Test metadata includes material properties"""
        result = await gnn_predictor.predict("test_file_006", material_id="pcl")
        
        assert "material_id" in result.metadata
        assert "material_name" in result.metadata
        assert "base_youngs_modulus" in result.metadata
        assert result.metadata["material_name"] == "Polycaprolactone (PCL)"
        assert result.metadata["base_youngs_modulus"] == 400


class TestMaterialAwareKECRecommendations:
    """Tests for material-aware KEC recommendations"""
    
    @pytest.fixture
    def kec_service(self):
        """KEC calculator service"""
        return KECCalculatorService()
    
    def test_recommendations_without_material(self, kec_service):
        """Test recommendations without material (baseline)"""
        kec_metrics = {
            "mean_forman": 0.6,
            "sigma": 2.0,
            "d_perc": 0.8,
            "H_spectral": 2.5
        }
        
        recommendations = kec_service.generate_tissue_recommendations(
            kec_metrics, tissue_type="bone"
        )
        
        assert len(recommendations) > 0
        assert not any("Material selected" in rec for rec in recommendations)
    
    def test_recommendations_with_pcl_for_bone(self, kec_service):
        """Test recommendations with PCL for bone tissue"""
        kec_metrics = {
            "mean_forman": 0.6,
            "sigma": 2.0,
            "d_perc": 0.8
        }
        
        recommendations = kec_service.generate_tissue_recommendations(
            kec_metrics, tissue_type="bone", material_id="pcl"
        )
        
        assert len(recommendations) > 0
        assert any("Polycaprolactone" in rec for rec in recommendations)
        assert any("recommended for bone" in rec for rec in recommendations)
        assert any("FDA-approved" in rec for rec in recommendations)
    
    def test_recommendations_with_plga_degradation(self, kec_service):
        """Test degradation guidance for PLGA"""
        kec_metrics = {"mean_forman": 0.5, "sigma": 2.0}
        
        recommendations = kec_service.generate_tissue_recommendations(
            kec_metrics, tissue_type="bone", material_id="plga_50_50"
        )
        
        # PLGA 50:50 has fast degradation (45 days)
        assert any("Degradation" in rec for rec in recommendations)
        assert any("45" in rec for rec in recommendations)  # Check for the number, not exact text
    
    def test_recommendations_with_collagen_for_skin(self, kec_service):
        """Test Collagen for skin tissue"""
        kec_metrics = {"mean_forman": 0.7, "d_perc": 0.85}
        
        recommendations = kec_service.generate_tissue_recommendations(
            kec_metrics, tissue_type="skin", material_id="collagen_type1"
        )
        
        assert any("Collagen" in rec for rec in recommendations)
        # Collagen is recommended for skin
        assert any("recommended for skin" in rec or "skin" in rec 
                  for rec in recommendations)
    
    def test_recommendations_with_titanium_stiffness_warning(self, kec_service):
        """Test stiffness warning for Titanium in bone"""
        kec_metrics = {"mean_forman": 0.6}
        
        recommendations = kec_service.generate_tissue_recommendations(
            kec_metrics, tissue_type="bone", material_id="titanium_ti6al4v"
        )
        
        # Titanium has very high stiffness
        assert any("stiffness" in rec.lower() or "stress shielding" in rec.lower() 
                  for rec in recommendations)
    
    def test_recommendations_material_tissue_mismatch(self, kec_service):
        """Test warning when material doesn't match tissue"""
        kec_metrics = {"mean_forman": 0.5}
        
        # Try using a bone material for vascular application
        # (most materials aren't recommended for vascular)
        recommendations = kec_service.generate_tissue_recommendations(
            kec_metrics, tissue_type="vascular", material_id="hydroxyapatite"
        )
        
        # Should have warning about material not typically used for this tissue
        # HA is contraindicated for soft tissue
        assert any("not typically used" in rec or "not recommended" in rec 
                  for rec in recommendations)


class TestEndToEndMaterialAwareWorkflow:
    """End-to-end tests for complete material-aware workflow"""
    
    def test_catalog_to_gnn_to_kec_workflow(self):
        """Test complete workflow: catalog → GNN → KEC"""
        # 1. Get material from catalog
        catalog = get_biomaterials_catalog()
        material = catalog.get_material("plga_50_50")
        
        assert material is not None
        assert material.name == "PLGA 50:50 (Poly(lactic-co-glycolic acid))"
        assert material.youngs_modulus == 2000
        assert material.fda_approved is True
        
        # 2. Export for analysis
        export = catalog.export_material_for_analysis("plga_50_50")
        
        assert export is not None
        assert export["mechanical"]["youngs_modulus"] == 2000
        assert export["degradation"]["half_life_days"] == 45
        
        # 3. Use in KEC recommendations
        kec_service = KECCalculatorService()
        recommendations = kec_service.generate_tissue_recommendations(
            {"mean_forman": 0.6, "sigma": 2.0},
            tissue_type="bone",
            material_id="plga_50_50"
        )
        
        assert len(recommendations) > 0
        assert any("PLGA" in rec for rec in recommendations)
    
    def test_haussen_lab_materials_workflow(self):
        """Test workflow with Haussen lab materials"""
        catalog = get_biomaterials_catalog()
        
        # Get Haussen lab material
        material = catalog.get_material("fibroin_pldla_blend")
        
        assert material is not None
        assert material.haussen_lab is True
        assert "bone" in material.recommended_tissues
        
        # Use in recommendations
        kec_service = KECCalculatorService()
        recommendations = kec_service.generate_tissue_recommendations(
            {"mean_forman": 0.7},
            tissue_type="bone",
            material_id="fibroin_pldla_blend"
        )
        
        assert any("Fibroin" in rec or "PLDLA" in rec for rec in recommendations)

