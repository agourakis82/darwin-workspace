"""
End-to-End Tests for User Workflows
Comprehensive E2E testing for complete user workflows

Test Coverage:
- Complete PBPK simulation workflow
- DDI screening workflow
- Metabolite analysis workflow
- ML model training workflow
- Plugin dashboard workflows
- Multi-step user journeys
"""

import pytest
import asyncio
import json
import time
from playwright.async_api import async_playwright, Page, Browser
from fastapi.testclient import TestClient
import sys
import os

# Add the backend path to sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'darwin', 'backend', 'kec_unified_api'))

from app.main import app


class TestPBPKWorkflow:
    """E2E tests for PBPK simulation workflow"""
    
    @pytest.fixture
    async def browser(self):
        """Set up browser for E2E tests"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            yield browser
            await browser.close()
    
    @pytest.fixture
    async def page(self, browser):
        """Set up page for E2E tests"""
        page = await browser.new_page()
        yield page
        await page.close()
    
    @pytest.fixture
    def api_client(self):
        """Set up API client for backend testing"""
        return TestClient(app)
    
    async def test_complete_pbpk_simulation_workflow(self, page: Page, api_client):
        """Test complete PBPK simulation workflow from frontend to backend"""
        
        # Step 1: Navigate to PBPK Simulator
        await page.goto("http://localhost:3000/pbpk")
        await page.wait_for_load_state("networkidle")
        
        # Step 2: Select drug
        await page.click('[data-testid="drug-search"]')
        await page.fill('[data-testid="drug-search"]', 'Warfarin')
        await page.click('[data-testid="drug-select"]')
        
        # Step 3: Set dosing regimen
        await page.select_option('[data-testid="route-select"]', 'oral')
        await page.fill('[data-testid="dose-input"]', '5')
        await page.select_option('[data-testid="frequency-select"]', 'daily')
        await page.fill('[data-testid="duration-input"]', '7')
        
        # Step 4: Start simulation
        await page.click('[data-testid="start-simulation"]')
        
        # Step 5: Wait for simulation to complete
        await page.wait_for_selector('[data-testid="simulation-complete"]', timeout=30000)
        
        # Step 6: Verify results
        results = await page.text_content('[data-testid="simulation-results"]')
        assert "Simulation completed" in results
        
        # Step 7: Check backend API response
        response = api_client.get("/api/v1/pbpk/simulate/test-simulation-id")
        assert response.status_code == 200
        data = response.json()
        assert "results" in data
        assert "concentrations" in data["results"]
    
    async def test_drug_registration_workflow(self, page: Page, api_client):
        """Test drug registration workflow"""
        
        # Step 1: Navigate to compound registry
        await page.goto("http://localhost:3000/chemistry/compounds")
        await page.wait_for_load_state("networkidle")
        
        # Step 2: Click register new compound
        await page.click('[data-testid="register-compound"]')
        
        # Step 3: Fill compound information
        await page.fill('[data-testid="compound-name"]', 'Test Drug E2E')
        await page.fill('[data-testid="compound-smiles"]', 'CCO')
        await page.fill('[data-testid="molecular-weight"]', '46.07')
        await page.fill('[data-testid="logp"]', '-0.31')
        
        # Step 4: Submit registration
        await page.click('[data-testid="submit-registration"]')
        
        # Step 5: Wait for confirmation
        await page.wait_for_selector('[data-testid="registration-success"]', timeout=10000)
        
        # Step 6: Verify backend registration
        response = api_client.get("/api/v1/plugins/chemistry/compounds/search?query=Test Drug E2E")
        assert response.status_code == 200
        data = response.json()
        assert len(data) > 0
        assert data[0]["name"] == "Test Drug E2E"


class TestDDIWorkflow:
    """E2E tests for DDI screening workflow"""
    
    async def test_ddi_screening_workflow(self, page: Page, api_client):
        """Test DDI screening workflow"""
        
        # Step 1: Navigate to DDI prediction
        await page.goto("http://localhost:3000/chemistry/ddi")
        await page.wait_for_load_state("networkidle")
        
        # Step 2: Enter drug pair
        await page.fill('[data-testid="drug1-input"]', 'Warfarin')
        await page.fill('[data-testid="drug2-input"]', 'Aspirin')
        
        # Step 3: Configure options
        await page.check('[data-testid="include-transporters"]')
        await page.select_option('[data-testid="severity-threshold"]', 'moderate')
        
        # Step 4: Run DDI prediction
        await page.click('[data-testid="predict-ddi"]')
        
        # Step 5: Wait for results
        await page.wait_for_selector('[data-testid="ddi-results"]', timeout=15000)
        
        # Step 6: Verify results display
        severity = await page.text_content('[data-testid="overall-severity"]')
        assert severity in ["Minor", "Moderate", "Major", "Contraindicated"]
        
        # Step 7: Check backend API
        response = api_client.post("/api/v1/plugins/chemistry/ddi/predict", json={
            "drug1": "Warfarin",
            "drug2": "Aspirin",
            "include_transporters": True
        })
        assert response.status_code == 200
        data = response.json()
        assert "interactions" in data
        assert "overall_severity" in data
    
    async def test_medication_list_screening_workflow(self, page: Page, api_client):
        """Test medication list screening workflow"""
        
        # Step 1: Navigate to medication list screening
        await page.goto("http://localhost:3000/chemistry/ddi/medication-list")
        await page.wait_for_load_state("networkidle")
        
        # Step 2: Enter medication list
        medications = ["Warfarin", "Aspirin", "Metformin", "Lisinopril"]
        for i, med in enumerate(medications):
            await page.fill(f'[data-testid="medication-{i}"]', med)
        
        # Step 3: Configure screening options
        await page.check('[data-testid="include-transporters"]')
        await page.select_option('[data-testid="severity-threshold"]', 'moderate')
        
        # Step 4: Run screening
        await page.click('[data-testid="screen-medications"]')
        
        # Step 5: Wait for results
        await page.wait_for_selector('[data-testid="screening-results"]', timeout=20000)
        
        # Step 6: Verify results
        total_interactions = await page.text_content('[data-testid="total-interactions"]')
        assert int(total_interactions) >= 0
        
        # Step 7: Check backend API
        response = api_client.post("/api/v1/plugins/chemistry/ddi/check-medication-list", json={
            "medications": medications,
            "include_transporters": True,
            "severity_threshold": "moderate"
        })
        assert response.status_code == 200
        data = response.json()
        assert "total_interactions" in data
        assert "interactions" in data


class TestMetaboliteWorkflow:
    """E2E tests for metabolite analysis workflow"""
    
    async def test_metabolite_analysis_workflow(self, page: Page, api_client):
        """Test metabolite analysis workflow"""
        
        # Step 1: Navigate to metabolite analysis
        await page.goto("http://localhost:3000/chemistry/metabolites")
        await page.wait_for_load_state("networkidle")
        
        # Step 2: Select parent drug
        await page.fill('[data-testid="parent-drug-input"]', 'Warfarin')
        await page.click('[data-testid="select-parent-drug"]')
        
        # Step 3: Configure simulation parameters
        await page.fill('[data-testid="simulation-time"]', '24')
        await page.fill('[data-testid="time-step"]', '0.1')
        
        # Step 4: Set initial concentrations
        await page.fill('[data-testid="plasma-concentration"]', '5.0')
        await page.fill('[data-testid="liver-concentration"]', '8.0')
        
        # Step 5: Start metabolite simulation
        await page.click('[data-testid="start-metabolite-simulation"]')
        
        # Step 6: Wait for simulation to complete
        await page.wait_for_selector('[data-testid="metabolite-simulation-complete"]', timeout=30000)
        
        # Step 7: Verify results
        toxicity_risk = await page.text_content('[data-testid="toxicity-risk"]')
        assert float(toxicity_risk) >= 0.0 and float(toxicity_risk) <= 1.0
        
        # Step 8: Check backend API
        response = api_client.post("/api/v1/plugins/chemistry/metabolites/simulate", json={
            "parent_drug_id": "Warfarin",
            "parent_concentrations": {
                "plasma": 5.0,
                "liver": 8.0
            },
            "simulation_time": 24.0,
            "time_step": 0.1
        })
        assert response.status_code == 200
        data = response.json()
        assert "metabolite_concentrations" in data
        assert "toxicity_risk" in data


class TestMLTrainingWorkflow:
    """E2E tests for ML model training workflow"""
    
    async def test_ml_model_training_workflow(self, page: Page, api_client):
        """Test ML model training workflow"""
        
        # Step 1: Navigate to ML training
        await page.goto("http://localhost:3000/chemistry/ml-training")
        await page.wait_for_load_state("networkidle")
        
        # Step 2: Configure GNN model
        await page.click('[data-testid="configure-gnn"]')
        await page.fill('[data-testid="gnn-hidden-dim"]', '128')
        await page.fill('[data-testid="gnn-layers"]', '3')
        await page.fill('[data-testid="gnn-learning-rate"]', '0.001')
        await page.fill('[data-testid="gnn-epochs"]', '50')
        
        # Step 3: Configure Transformer model
        await page.click('[data-testid="configure-transformer"]')
        await page.fill('[data-testid="transformer-hidden-dim"]', '256')
        await page.fill('[data-testid="transformer-layers"]', '6')
        await page.fill('[data-testid="transformer-learning-rate"]', '0.0001')
        await page.fill('[data-testid="transformer-epochs"]', '50')
        
        # Step 4: Start training
        await page.click('[data-testid="start-training"]')
        
        # Step 5: Wait for training to complete
        await page.wait_for_selector('[data-testid="training-complete"]', timeout=300000)  # 5 minutes
        
        # Step 6: Verify training results
        final_loss = await page.text_content('[data-testid="final-loss"]')
        assert float(final_loss) >= 0.0
        
        # Step 7: Test model prediction
        await page.fill('[data-testid="prediction-smiles"]', 'CCO')
        await page.click('[data-testid="predict-pk-parameters"]')
        
        # Step 8: Wait for prediction
        await page.wait_for_selector('[data-testid="prediction-results"]', timeout=10000)
        
        # Step 9: Check backend API
        response = api_client.post("/api/v1/plugins/chemistry/ml/predict", json={
            "smiles": "CCO",
            "model_types": ["gnn", "transformer"],
            "include_uncertainty": True
        })
        assert response.status_code == 200
        data = response.json()
        assert "predictions" in data
        assert "model_types_used" in data


class TestPluginDashboardWorkflows:
    """E2E tests for plugin dashboard workflows"""
    
    async def test_psychiatry_dashboard_workflow(self, page: Page, api_client):
        """Test psychiatry dashboard workflow"""
        
        # Step 1: Navigate to psychiatry dashboard
        await page.goto("http://localhost:3000/psychiatry")
        await page.wait_for_load_state("networkidle")
        
        # Step 2: Select a patient
        await page.click('[data-testid="patient-1"]')
        
        # Step 3: Navigate to new assessment
        await page.click('[data-testid="new-assessment-tab"]')
        
        # Step 4: Select assessment type
        await page.select_option('[data-testid="assessment-type"]', 'PHQ-9')
        
        # Step 5: Fill assessment responses
        for i in range(9):
            await page.select_option(f'[data-testid="question-{i}"]', '1')
        
        # Step 6: Add notes
        await page.fill('[data-testid="assessment-notes"]', 'Patient appears stable')
        
        # Step 7: Submit assessment
        await page.click('[data-testid="submit-assessment"]')
        
        # Step 8: Wait for results
        await page.wait_for_selector('[data-testid="assessment-results"]', timeout=10000)
        
        # Step 9: Verify score calculation
        score = await page.text_content('[data-testid="assessment-score"]')
        assert int(score) == 9  # Sum of all responses
        
        # Step 10: Check backend API
        response = api_client.get("/api/v1/plugins/psychiatry/clinical/health")
        assert response.status_code == 200
    
    async def test_internal_medicine_dashboard_workflow(self, page: Page, api_client):
        """Test internal medicine dashboard workflow"""
        
        # Step 1: Navigate to internal medicine dashboard
        await page.goto("http://localhost:3000/internal-medicine")
        await page.wait_for_load_state("networkidle")
        
        # Step 2: Select a patient
        await page.click('[data-testid="patient-1"]')
        
        # Step 3: Navigate to vital signs
        await page.click('[data-testid="vital-signs-tab"]')
        
        # Step 4: Add new vital signs
        await page.fill('[data-testid="systolic-bp"]', '120')
        await page.fill('[data-testid="diastolic-bp"]', '80')
        await page.fill('[data-testid="heart-rate"]', '72')
        await page.fill('[data-testid="temperature"]', '98.6')
        
        # Step 5: Add notes
        await page.fill('[data-testid="vital-notes"]', 'Patient vitals stable')
        
        # Step 6: Submit vital signs
        await page.click('[data-testid="submit-vital-signs"]')
        
        # Step 7: Wait for confirmation
        await page.wait_for_selector('[data-testid="vital-signs-added"]', timeout=10000)
        
        # Step 8: Check backend API
        response = api_client.get("/api/v1/plugins/internal_medicine/clinical/health")
        assert response.status_code == 200
    
    async def test_heliobiology_dashboard_workflow(self, page: Page, api_client):
        """Test heliobiology dashboard workflow"""
        
        # Step 1: Navigate to heliobiology dashboard
        await page.goto("http://localhost:3000/heliobiology")
        await page.wait_for_load_state("networkidle")
        
        # Step 2: Select timeframe
        await page.click('[data-testid="timeframe-24h"]')
        
        # Step 3: Wait for data to load
        await page.wait_for_selector('[data-testid="solar-data-loaded"]', timeout=15000)
        
        # Step 4: Check solar activity level
        activity_level = await page.text_content('[data-testid="solar-activity"]')
        assert activity_level in ["Low", "Moderate", "High", "Extreme"]
        
        # Step 5: Check health correlations
        correlations = await page.query_selector_all('[data-testid="health-correlation"]')
        assert len(correlations) > 0
        
        # Step 6: Check backend API
        response = api_client.get("/api/v1/plugins/heliobiology/solar/health")
        assert response.status_code == 200
    
    async def test_complex_systems_dashboard_workflow(self, page: Page, api_client):
        """Test complex systems dashboard workflow"""
        
        # Step 1: Navigate to complex systems dashboard
        await page.goto("http://localhost:3000/complex-systems")
        await page.wait_for_load_state("networkidle")
        
        # Step 2: Select network type
        await page.click('[data-testid="network-type-biological"]')
        
        # Step 3: Wait for network data to load
        await page.wait_for_selector('[data-testid="network-data-loaded"]', timeout=15000)
        
        # Step 4: Check network metrics
        node_count = await page.text_content('[data-testid="node-count"]')
        assert int(node_count) > 0
        
        # Step 5: Check system dynamics
        stability = await page.text_content('[data-testid="system-stability"]')
        assert float(stability) >= 0.0 and float(stability) <= 100.0
        
        # Step 6: Check backend API
        response = api_client.get("/api/v1/plugins/complex_systems/network/health")
        assert response.status_code == 200


class TestMultiStepWorkflows:
    """E2E tests for multi-step user journeys"""
    
    async def test_complete_drug_development_workflow(self, page: Page, api_client):
        """Test complete drug development workflow"""
        
        # Step 1: Register new compound
        await page.goto("http://localhost:3000/chemistry/compounds")
        await page.click('[data-testid="register-compound"]')
        await page.fill('[data-testid="compound-name"]', 'E2E Test Drug')
        await page.fill('[data-testid="compound-smiles"]', 'CCCCCO')
        await page.click('[data-testid="submit-registration"]')
        await page.wait_for_selector('[data-testid="registration-success"]', timeout=10000)
        
        # Step 2: Run PBPK simulation
        await page.goto("http://localhost:3000/pbpk")
        await page.fill('[data-testid="drug-search"]', 'E2E Test Drug')
        await page.click('[data-testid="drug-select"]')
        await page.fill('[data-testid="dose-input"]', '100')
        await page.click('[data-testid="start-simulation"]')
        await page.wait_for_selector('[data-testid="simulation-complete"]', timeout=30000)
        
        # Step 3: Check for DDI interactions
        await page.goto("http://localhost:3000/chemistry/ddi")
        await page.fill('[data-testid="drug1-input"]', 'E2E Test Drug')
        await page.fill('[data-testid="drug2-input"]', 'Warfarin')
        await page.click('[data-testid="predict-ddi"]')
        await page.wait_for_selector('[data-testid="ddi-results"]', timeout=15000)
        
        # Step 4: Analyze metabolites
        await page.goto("http://localhost:3000/chemistry/metabolites")
        await page.fill('[data-testid="parent-drug-input"]', 'E2E Test Drug')
        await page.click('[data-testid="start-metabolite-simulation"]')
        await page.wait_for_selector('[data-testid="metabolite-simulation-complete"]', timeout=30000)
        
        # Step 5: Train ML models
        await page.goto("http://localhost:3000/chemistry/ml-training")
        await page.click('[data-testid="start-training"]')
        await page.wait_for_selector('[data-testid="training-complete"]', timeout=300000)
        
        # Step 6: Verify complete workflow
        response = api_client.get("/api/v1/plugins/chemistry/compounds/search?query=E2E Test Drug")
        assert response.status_code == 200
        data = response.json()
        assert len(data) > 0


class TestErrorHandlingE2E:
    """E2E tests for error handling"""
    
    async def test_network_error_handling(self, page: Page):
        """Test network error handling"""
        
        # Simulate network error by going to invalid URL
        await page.goto("http://localhost:3000/invalid-page")
        
        # Check error page is displayed
        error_message = await page.text_content('[data-testid="error-message"]')
        assert "Page not found" in error_message or "404" in error_message
    
    async def test_form_validation_errors(self, page: Page):
        """Test form validation errors"""
        
        # Navigate to compound registration
        await page.goto("http://localhost:3000/chemistry/compounds")
        await page.click('[data-testid="register-compound"]')
        
        # Try to submit empty form
        await page.click('[data-testid="submit-registration"]')
        
        # Check validation errors
        error_messages = await page.query_selector_all('[data-testid="validation-error"]')
        assert len(error_messages) > 0
    
    async def test_api_error_handling(self, page: Page):
        """Test API error handling"""
        
        # Navigate to DDI prediction
        await page.goto("http://localhost:3000/chemistry/ddi")
        
        # Enter invalid drug names
        await page.fill('[data-testid="drug1-input"]', 'InvalidDrug123')
        await page.fill('[data-testid="drug2-input"]', 'AnotherInvalidDrug456')
        await page.click('[data-testid="predict-ddi"]')
        
        # Check error handling
        await page.wait_for_selector('[data-testid="error-message"]', timeout=10000)
        error_message = await page.text_content('[data-testid="error-message"]')
        assert "error" in error_message.lower() or "not found" in error_message.lower()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
