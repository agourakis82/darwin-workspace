"""
Integration Tests for API Endpoints
Comprehensive integration testing for all API endpoints

Test Coverage:
- PBPK API endpoints
- DDI prediction endpoints
- Metabolite kinetics endpoints
- ML training endpoints
- Plugin endpoints
- Authentication and authorization
- Error handling
"""

import pytest
import asyncio
import json
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import sys
import os

# Add the backend path to sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'darwin', 'backend', 'kec_unified_api'))

from app.main import app


class TestPBPKEndpoints:
    """Integration tests for PBPK endpoints"""
    
    def setup_method(self):
        """Set up test client"""
        self.client = TestClient(app)
    
    def test_health_endpoint(self):
        """Test health check endpoint"""
        response = self.client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "version" in data
    
    def test_pbpk_simulation_endpoint(self):
        """Test PBPK simulation endpoint"""
        simulation_data = {
            "drug": {
                "name": "Test Drug",
                "molecular_weight": 300.0,
                "logp": 2.5,
                "fu_plasma": 0.1,
                "clearance_hepatic": 0.5,
                "clearance_renal": 0.2
            },
            "dose": 100.0,
            "route": "iv",
            "duration": 0.0,
            "simulation_time": 24.0
        }
        
        response = self.client.post("/api/v1/pbpk/simulate", json=simulation_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "simulation_id" in data
        assert "results" in data
        assert "concentrations" in data["results"]
    
    def test_pbpk_validation_endpoint(self):
        """Test PBPK validation endpoint"""
        validation_data = {
            "predictions": {
                "aspirin": {
                    "cmax_mg_l": 15.2,
                    "tmax_h": 0.5,
                    "auc_mg_h_l": 45.8,
                    "half_life_h": 0.3,
                    "clearance_l_h": 12.5,
                    "vd_l": 0.15
                }
            }
        }
        
        response = self.client.post("/api/v1/plugins/chemistry/compounds/validate-pbpk", json=validation_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "validation_report" in data
    
    def test_compound_registration_endpoint(self):
        """Test compound registration endpoint"""
        compound_data = {
            "name": "Test Compound",
            "smiles": "CCO",
            "molecular_weight": 46.07,
            "logp": -0.31,
            "tpsa": 20.23,
            "hbd": 1,
            "hba": 1,
            "rotatable_bonds": 0,
            "aromatic_rings": 0,
            "formal_charge": 0
        }
        
        response = self.client.post("/api/v1/plugins/chemistry/compounds/register", json=compound_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert data["name"] == "Test Compound"
    
    def test_compound_search_endpoint(self):
        """Test compound search endpoint"""
        response = self.client.get("/api/v1/plugins/chemistry/compounds/search?query=ethanol")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_compound_list_endpoint(self):
        """Test compound list endpoint"""
        response = self.client.get("/api/v1/plugins/chemistry/compounds/?skip=0&limit=10")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


class TestDDIEndpoints:
    """Integration tests for DDI endpoints"""
    
    def setup_method(self):
        """Set up test client"""
        self.client = TestClient(app)
    
    def test_ddi_prediction_endpoint(self):
        """Test DDI prediction endpoint"""
        ddi_data = {
            "drug1": "Ketoconazole",
            "drug2": "Midazolam",
            "include_transporters": True,
            "include_pharmacodynamic": False
        }
        
        response = self.client.post("/api/v1/plugins/chemistry/ddi/predict", json=ddi_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "drug_pair" in data
        assert "interactions" in data
        assert "overall_severity" in data
        assert "risk_score" in data
    
    def test_batch_ddi_prediction_endpoint(self):
        """Test batch DDI prediction endpoint"""
        batch_data = {
            "drug_pairs": [
                ["Ketoconazole", "Midazolam"],
                ["Warfarin", "Aspirin"]
            ],
            "include_transporters": True,
            "include_pharmacodynamic": False
        }
        
        response = self.client.post("/api/v1/plugins/chemistry/ddi/batch-predict", json=batch_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "total_pairs" in data
        assert "predictions" in data
        assert "summary" in data
    
    def test_medication_list_check_endpoint(self):
        """Test medication list DDI check endpoint"""
        medication_data = {
            "medications": ["Warfarin", "Aspirin", "Metformin"],
            "include_transporters": True,
            "severity_threshold": "moderate"
        }
        
        response = self.client.post("/api/v1/plugins/chemistry/ddi/check-medication-list", json=medication_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "total_medications" in data
        assert "total_interactions" in data
        assert "interactions" in data
        assert "severity_distribution" in data
    
    def test_ddi_severity_levels_endpoint(self):
        """Test DDI severity levels endpoint"""
        response = self.client.get("/api/v1/plugins/chemistry/ddi/severity-levels")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "severity_levels" in data
        assert len(data["severity_levels"]) == 4
    
    def test_ddi_interaction_types_endpoint(self):
        """Test DDI interaction types endpoint"""
        response = self.client.get("/api/v1/plugins/chemistry/ddi/interaction-types")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "interaction_types" in data
        assert len(data["interaction_types"]) > 0
    
    def test_ddi_statistics_endpoint(self):
        """Test DDI statistics endpoint"""
        response = self.client.get("/api/v1/plugins/chemistry/ddi/statistics")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "statistics" in data


class TestMetaboliteEndpoints:
    """Integration tests for metabolite endpoints"""
    
    def setup_method(self):
        """Set up test client"""
        self.client = TestClient(app)
    
    def test_metabolite_simulation_endpoint(self):
        """Test metabolite simulation endpoint"""
        simulation_data = {
            "parent_drug_id": "Warfarin",
            "parent_concentrations": {
                "plasma": 5.0,
                "liver": 8.0,
                "kidney": 3.0
            },
            "simulation_time": 24.0,
            "time_step": 0.1
        }
        
        response = self.client.post("/api/v1/plugins/chemistry/metabolites/simulate", json=simulation_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "parent_drug_id" in data
        assert "metabolite_concentrations" in data
        assert "toxicity_risk" in data
    
    def test_metabolite_list_endpoint(self):
        """Test metabolite list endpoint"""
        response = self.client.get("/api/v1/plugins/chemistry/metabolites/Warfarin")
        
        assert response.status_code == 200
        data = response.json()
        assert "parent_drug_id" in data
        assert "metabolites" in data
        assert "total_metabolites" in data
    
    def test_metabolite_formation_prediction_endpoint(self):
        """Test metabolite formation prediction endpoint"""
        formation_data = {
            "parent_drug_id": "Warfarin",
            "parent_concentration": 5.0
        }
        
        response = self.client.post("/api/v1/plugins/chemistry/metabolites/predict-formation", json=formation_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "formation_rates" in data
    
    def test_metabolite_pathways_endpoint(self):
        """Test metabolite pathways endpoint"""
        response = self.client.get("/api/v1/plugins/chemistry/metabolites/pathways")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "metabolism_pathways" in data
        assert len(data["metabolism_pathways"]) > 0
    
    def test_metabolite_types_endpoint(self):
        """Test metabolite types endpoint"""
        response = self.client.get("/api/v1/plugins/chemistry/metabolites/types")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "metabolite_types" in data
        assert len(data["metabolite_types"]) > 0
    
    def test_metabolite_statistics_endpoint(self):
        """Test metabolite statistics endpoint"""
        response = self.client.get("/api/v1/plugins/chemistry/metabolites/statistics")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "statistics" in data


class TestMLEndpoints:
    """Integration tests for ML endpoints"""
    
    def setup_method(self):
        """Set up test client"""
        self.client = TestClient(app)
    
    def test_ml_prediction_endpoint(self):
        """Test ML prediction endpoint"""
        prediction_data = {
            "smiles": "CCO",
            "model_types": ["gnn", "transformer"],
            "include_uncertainty": True
        }
        
        response = self.client.post("/api/v1/plugins/chemistry/ml/predict", json=prediction_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "smiles" in data
        assert "predictions" in data
        assert "model_types_used" in data
    
    def test_ml_models_status_endpoint(self):
        """Test ML models status endpoint"""
        response = self.client.get("/api/v1/plugins/chemistry/ml/models/status")
        
        assert response.status_code == 200
        data = response.json()
        assert "is_training" in data
        assert "current_model" in data
    
    def test_ml_models_history_endpoint(self):
        """Test ML models history endpoint"""
        response = self.client.get("/api/v1/plugins/chemistry/ml/models/history")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "training_history" in data
    
    def test_ml_models_available_endpoint(self):
        """Test ML models available endpoint"""
        response = self.client.get("/api/v1/plugins/chemistry/ml/models/available")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "available_models" in data
    
    def test_ml_evaluation_endpoint(self):
        """Test ML evaluation endpoint"""
        evaluation_data = {
            "test_smiles": ["CCO", "CCCO", "CCCCCO"],
            "model_types": ["gnn", "transformer"]
        }
        
        response = self.client.post("/api/v1/plugins/chemistry/ml/models/evaluate", json=evaluation_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "evaluation_results" in data


class TestPluginEndpoints:
    """Integration tests for plugin endpoints"""
    
    def setup_method(self):
        """Set up test client"""
        self.client = TestClient(app)
    
    def test_psychiatry_health_endpoint(self):
        """Test psychiatry plugin health endpoint"""
        response = self.client.get("/api/v1/plugins/psychiatry/clinical/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "plugin" in data
    
    def test_internal_medicine_health_endpoint(self):
        """Test internal medicine plugin health endpoint"""
        response = self.client.get("/api/v1/plugins/internal_medicine/clinical/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "plugin" in data
    
    def test_heliobiology_health_endpoint(self):
        """Test heliobiology plugin health endpoint"""
        response = self.client.get("/api/v1/plugins/heliobiology/solar/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "plugin" in data
    
    def test_complex_systems_health_endpoint(self):
        """Test complex systems plugin health endpoint"""
        response = self.client.get("/api/v1/plugins/complex_systems/network/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "plugin" in data
    
    def test_chemistry_health_endpoint(self):
        """Test chemistry plugin health endpoint"""
        response = self.client.get("/api/v1/plugins/chemistry/compounds/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "plugin" in data


class TestErrorHandling:
    """Integration tests for error handling"""
    
    def setup_method(self):
        """Set up test client"""
        self.client = TestClient(app)
    
    def test_invalid_endpoint(self):
        """Test invalid endpoint returns 404"""
        response = self.client.get("/api/v1/invalid/endpoint")
        
        assert response.status_code == 404
    
    def test_invalid_json_data(self):
        """Test invalid JSON data returns 422"""
        response = self.client.post(
            "/api/v1/plugins/chemistry/ddi/predict",
            data="invalid json"
        )
        
        assert response.status_code == 422
    
    def test_missing_required_fields(self):
        """Test missing required fields returns 422"""
        response = self.client.post(
            "/api/v1/plugins/chemistry/ddi/predict",
            json={"drug1": "Test"}  # Missing drug2
        )
        
        assert response.status_code == 422
    
    def test_invalid_drug_names(self):
        """Test invalid drug names handling"""
        response = self.client.post(
            "/api/v1/plugins/chemistry/ddi/predict",
            json={
                "drug1": "InvalidDrug1",
                "drug2": "InvalidDrug2",
                "include_transporters": True
            }
        )
        
        # Should still return 200 but with empty or minimal results
        assert response.status_code == 200
        data = response.json()
        assert "drug_pair" in data
        assert "interactions" in data


class TestPerformance:
    """Integration tests for performance"""
    
    def setup_method(self):
        """Set up test client"""
        self.client = TestClient(app)
    
    def test_response_times(self):
        """Test API response times"""
        import time
        
        # Test health endpoint response time
        start_time = time.time()
        response = self.client.get("/health")
        end_time = time.time()
        
        assert response.status_code == 200
        assert (end_time - start_time) < 1.0  # Should respond within 1 second
    
    def test_concurrent_requests(self):
        """Test concurrent request handling"""
        import threading
        import time
        
        results = []
        
        def make_request():
            response = self.client.get("/health")
            results.append(response.status_code)
        
        # Create multiple threads
        threads = []
        for _ in range(10):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # Check all requests succeeded
        assert len(results) == 10
        assert all(status == 200 for status in results)
    
    def test_large_data_handling(self):
        """Test handling of large data requests"""
        # Test with large batch DDI prediction
        large_batch_data = {
            "drug_pairs": [["Drug1", "Drug2"] for _ in range(100)],
            "include_transporters": True,
            "include_pharmacodynamic": False
        }
        
        response = self.client.post(
            "/api/v1/plugins/chemistry/ddi/batch-predict",
            json=large_batch_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "total_pairs" in data
        assert data["total_pairs"] == 100


class TestWebSocketEndpoints:
    """Integration tests for WebSocket endpoints"""
    
    def setup_method(self):
        """Set up test client"""
        self.client = TestClient(app)
    
    def test_websocket_connection(self):
        """Test WebSocket connection"""
        with self.client.websocket_connect("/ws/dashboard") as websocket:
            # Test connection
            assert websocket is not None
    
    def test_websocket_simulation_updates(self):
        """Test WebSocket simulation updates"""
        with self.client.websocket_connect("/ws/simulation/test-simulation-id") as websocket:
            # Test connection
            assert websocket is not None
            
            # Test receiving data
            data = websocket.receive_json()
            assert "type" in data


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
