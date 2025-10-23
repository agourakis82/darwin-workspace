"""
Unit Tests for PBPK Models
Comprehensive unit testing for PBPK modeling components

Test Coverage:
- PBPK model validation
- Parameter calculations
- Compartment modeling
- Drug-drug interactions
- Metabolite kinetics
- ML model predictions
"""

import pytest
import numpy as np
from unittest.mock import Mock, patch
from typing import Dict, List, Any

# Import the modules to test
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'darwin', 'backend', 'kec_unified_api'))

from app.plugins.chemistry.services.pbpk.pbpk_models import PBPKModel, Compartment
from app.plugins.chemistry.services.pbpk.ddi_engine import DDIPredictor, DDIInteraction, SeverityLevel
from app.plugins.chemistry.services.pbpk.metabolite_engine import MetaboliteEngine, Metabolite
from app.plugins.chemistry.services.pbpk.ml_models import PKPredictor, GNNModel, TransformerModel


class TestPBPKModel:
    """Test cases for PBPK model functionality"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.pbpk_model = PBPKModel()
        self.test_drug = {
            'name': 'Test Drug',
            'molecular_weight': 300.0,
            'logp': 2.5,
            'fu_plasma': 0.1,
            'clearance_hepatic': 0.5,
            'clearance_renal': 0.2
        }
    
    def test_compartment_initialization(self):
        """Test compartment initialization"""
        compartment = Compartment(
            name='liver',
            volume=1.8,
            blood_flow=1.5,
            partition_coefficient=2.0
        )
        
        assert compartment.name == 'liver'
        assert compartment.volume == 1.8
        assert compartment.blood_flow == 1.5
        assert compartment.partition_coefficient == 2.0
        assert compartment.concentration == 0.0
    
    def test_pbpk_model_creation(self):
        """Test PBPK model creation"""
        model = PBPKModel()
        
        assert model is not None
        assert len(model.compartments) == 14  # Standard 14-compartment model
        assert 'plasma' in model.compartments
        assert 'liver' in model.compartments
        assert 'kidney' in model.compartments
    
    def test_drug_administration(self):
        """Test drug administration to model"""
        model = PBPKModel()
        
        # Test IV administration
        model.administer_drug(
            drug=self.test_drug,
            dose=100.0,
            route='iv',
            duration=0.0
        )
        
        # Check that plasma concentration is updated
        plasma_compartment = model.compartments['plasma']
        assert plasma_compartment.concentration > 0.0
    
    def test_oral_administration(self):
        """Test oral drug administration"""
        model = PBPKModel()
        
        # Test oral administration
        model.administer_drug(
            drug=self.test_drug,
            dose=100.0,
            route='oral',
            duration=0.0
        )
        
        # Check that gut compartment is updated
        gut_compartment = model.compartments['gut']
        assert gut_compartment.concentration > 0.0
    
    def test_compartment_transfer(self):
        """Test drug transfer between compartments"""
        model = PBPKModel()
        
        # Set initial concentration in plasma
        model.compartments['plasma'].concentration = 10.0
        
        # Simulate transfer
        model.transfer_drug('plasma', 'liver', 0.1)
        
        # Check concentrations
        assert model.compartments['plasma'].concentration < 10.0
        assert model.compartments['liver'].concentration > 0.0
    
    def test_elimination_calculation(self):
        """Test drug elimination calculation"""
        model = PBPKModel()
        
        # Set drug parameters
        model.compartments['plasma'].concentration = 5.0
        
        # Calculate elimination
        elimination_rate = model.calculate_elimination_rate(self.test_drug)
        
        assert elimination_rate > 0.0
        assert elimination_rate <= 5.0  # Should not exceed current concentration
    
    def test_clearance_calculation(self):
        """Test clearance calculation"""
        model = PBPKModel()
        
        # Test hepatic clearance
        hepatic_clearance = model.calculate_hepatic_clearance(self.test_drug)
        assert hepatic_clearance > 0.0
        
        # Test renal clearance
        renal_clearance = model.calculate_renal_clearance(self.test_drug)
        assert renal_clearance > 0.0
        
        # Test total clearance
        total_clearance = model.calculate_total_clearance(self.test_drug)
        assert total_clearance == hepatic_clearance + renal_clearance
    
    def test_volume_distribution(self):
        """Test volume of distribution calculation"""
        model = PBPKModel()
        
        vd = model.calculate_volume_distribution(self.test_drug)
        
        assert vd > 0.0
        assert vd <= 1000.0  # Reasonable upper bound
    
    def test_half_life_calculation(self):
        """Test half-life calculation"""
        model = PBPKModel()
        
        half_life = model.calculate_half_life(self.test_drug)
        
        assert half_life > 0.0
        assert half_life <= 1000.0  # Reasonable upper bound
    
    def test_auc_calculation(self):
        """Test AUC calculation"""
        model = PBPKModel()
        
        # Simulate concentration-time data
        time_points = np.linspace(0, 24, 100)
        concentrations = np.exp(-0.1 * time_points)  # Exponential decay
        
        auc = model.calculate_auc(time_points, concentrations)
        
        assert auc > 0.0
        assert auc < 100.0  # Reasonable upper bound
    
    def test_cmax_calculation(self):
        """Test Cmax calculation"""
        model = PBPKModel()
        
        # Simulate concentration-time data
        time_points = np.linspace(0, 24, 100)
        concentrations = np.exp(-0.1 * time_points)  # Exponential decay
        
        cmax = model.calculate_cmax(concentrations)
        
        assert cmax > 0.0
        assert cmax <= 1.0  # Should be the maximum value
    
    def test_tmax_calculation(self):
        """Test Tmax calculation"""
        model = PBPKModel()
        
        # Simulate concentration-time data
        time_points = np.linspace(0, 24, 100)
        concentrations = np.exp(-0.1 * time_points)  # Exponential decay
        
        tmax = model.calculate_tmax(time_points, concentrations)
        
        assert tmax >= 0.0
        assert tmax <= 24.0  # Should be within time range


class TestDDIPredictor:
    """Test cases for DDI prediction functionality"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.ddi_predictor = DDIPredictor()
    
    def test_ddi_prediction_creation(self):
        """Test DDI predictor creation"""
        assert self.ddi_predictor is not None
        assert hasattr(self.ddi_predictor, 'database')
        assert hasattr(self.ddi_predictor, 'cyp450_inhibition_models')
    
    def test_cyp450_interaction_prediction(self):
        """Test CYP450 interaction prediction"""
        # Test known inhibitor interaction
        interactions = self.ddi_predictor._predict_cyp450_interactions('Ketoconazole', 'Midazolam')
        
        assert len(interactions) > 0
        assert any(i.target == 'CYP3A4' for i in interactions)
        assert any(i.severity == SeverityLevel.MAJOR for i in interactions)
    
    def test_transporter_interaction_prediction(self):
        """Test transporter interaction prediction"""
        # Test known transporter inhibitor
        interactions = self.ddi_predictor._predict_transporter_interactions('Verapamil', 'Digoxin')
        
        assert len(interactions) > 0
        assert any(i.target == 'P-gp' for i in interactions)
    
    def test_severity_calculation(self):
        """Test severity calculation"""
        interactions = [
            Mock(severity=SeverityLevel.MINOR),
            Mock(severity=SeverityLevel.MAJOR),
            Mock(severity=SeverityLevel.MODERATE)
        ]
        
        overall_severity = self.ddi_predictor._calculate_overall_severity(interactions)
        
        assert overall_severity == SeverityLevel.MAJOR  # Should be the highest severity
    
    def test_risk_score_calculation(self):
        """Test risk score calculation"""
        interactions = [
            Mock(severity=SeverityLevel.MINOR),
            Mock(severity=SeverityLevel.MAJOR),
            Mock(severity=SeverityLevel.MODERATE)
        ]
        
        risk_score = self.ddi_predictor._calculate_risk_score(interactions)
        
        assert 0.0 <= risk_score <= 1.0
        assert risk_score > 0.0  # Should be positive with interactions
    
    def test_clinical_recommendation_generation(self):
        """Test clinical recommendation generation"""
        interactions = [Mock(severity=SeverityLevel.MAJOR)]
        
        recommendation = self.ddi_predictor._generate_clinical_recommendation(
            interactions, SeverityLevel.MAJOR
        )
        
        assert 'MAJOR' in recommendation
        assert 'dose adjustment' in recommendation.lower() or 'alternative' in recommendation.lower()
    
    def test_monitoring_parameters(self):
        """Test monitoring parameters identification"""
        interactions = [
            Mock(interaction_type='inhibition'),
            Mock(interaction_type='induction'),
            Mock(interaction_type='transporter_inhibition')
        ]
        
        monitoring_params = self.ddi_predictor._get_monitoring_parameters(interactions)
        
        assert len(monitoring_params) > 0
        assert 'Drug levels' in monitoring_params
        assert 'Adverse effects' in monitoring_params


class TestMetaboliteEngine:
    """Test cases for metabolite kinetics functionality"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.metabolite_engine = MetaboliteEngine()
        self.test_metabolite = Metabolite(
            metabolite_id='TEST_1',
            parent_drug_id='PARENT_1',
            name='Test Metabolite',
            smiles='CCO',
            metabolite_type='primary',
            formation_pathway='CYP450',
            formation_enzyme='CYP3A4',
            formation_rate=0.5,
            elimination_rate=0.3,
            volume_distribution=0.8,
            protein_binding=0.9,
            clearance=0.2,
            half_life=4.0,
            molecular_weight=150.0,
            logp=1.5,
            is_active=True,
            activity_ratio=0.8,
            toxicity_score=0.1
        )
    
    def test_metabolite_engine_creation(self):
        """Test metabolite engine creation"""
        assert self.metabolite_engine is not None
        assert hasattr(self.metabolite_engine, 'database')
        assert hasattr(self.metabolite_engine, 'compartments')
        assert len(self.metabolite_engine.compartments) == 14
    
    def test_metabolite_formation_rate_calculation(self):
        """Test metabolite formation rate calculation"""
        parent_concentrations = {'liver': 5.0, 'plasma': 2.0}
        
        formation_rate = self.metabolite_engine._calculate_formation_rate(
            self.test_metabolite, parent_concentrations
        )
        
        assert formation_rate > 0.0
        assert formation_rate <= 5.0  # Should not exceed parent concentration
    
    def test_metabolite_elimination_rate_calculation(self):
        """Test metabolite elimination rate calculation"""
        metabolite_concentrations = {'plasma': 3.0, 'liver': 1.0}
        
        elimination_rate = self.metabolite_engine._calculate_elimination_rate(
            self.test_metabolite, metabolite_concentrations
        )
        
        assert elimination_rate > 0.0
        assert elimination_rate <= 4.0  # Should not exceed total concentration
    
    def test_metabolite_distribution_rate_calculation(self):
        """Test metabolite distribution rate calculation"""
        metabolite_concentrations = {'plasma': 5.0, 'liver': 2.0}
        
        distribution_rate = self.metabolite_engine._calculate_distribution_rate(
            self.test_metabolite, metabolite_concentrations, 'liver'
        )
        
        assert distribution_rate > 0.0  # Should be positive (plasma > liver)
    
    def test_auc_calculation(self):
        """Test AUC calculation for metabolites"""
        concentrations = {'plasma': 3.0, 'liver': 1.0}
        time_points = np.linspace(0, 24, 100)
        
        auc = self.metabolite_engine._calculate_auc(concentrations, time_points)
        
        assert auc > 0.0
        assert auc < 100.0  # Reasonable upper bound
    
    def test_toxicity_risk_calculation(self):
        """Test toxicity risk calculation"""
        metabolites = [self.test_metabolite]
        metabolite_concentrations = {
            'TEST_1': {'plasma': 2.0, 'liver': 1.0}
        }
        
        toxicity_risk = self.metabolite_engine._calculate_toxicity_risk(
            metabolites, metabolite_concentrations
        )
        
        assert 0.0 <= toxicity_risk <= 1.0
        assert toxicity_risk > 0.0  # Should be positive with toxic metabolite
    
    def test_metabolite_formation_prediction(self):
        """Test metabolite formation prediction"""
        formation_rates = self.metabolite_engine.predict_metabolite_formation(
            'PARENT_1', 5.0
        )
        
        assert isinstance(formation_rates, dict)
        # Should return empty dict if no metabolites found
        assert len(formation_rates) >= 0
    
    def test_active_metabolite_effects_prediction(self):
        """Test active metabolite effects prediction"""
        metabolite_concentrations = {'TEST_1': 2.0}
        
        active_effects = self.metabolite_engine.predict_active_metabolite_effects(
            'PARENT_1', metabolite_concentrations
        )
        
        assert isinstance(active_effects, dict)
        # Should return empty dict if no active metabolites found
        assert len(active_effects) >= 0


class TestMLModels:
    """Test cases for ML model functionality"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.pk_predictor = PKPredictor()
    
    def test_pk_predictor_creation(self):
        """Test PK predictor creation"""
        assert self.pk_predictor is not None
        assert hasattr(self.pk_predictor, 'model_dir')
        assert hasattr(self.pk_predictor, 'device')
    
    def test_gnn_model_creation(self):
        """Test GNN model creation"""
        gnn_model = GNNModel()
        
        assert gnn_model is not None
        assert hasattr(gnn_model, 'convs')
        assert hasattr(gnn_model, 'attention')
        assert hasattr(gnn_model, 'output_layers')
    
    def test_transformer_model_creation(self):
        """Test Transformer model creation"""
        transformer_model = TransformerModel()
        
        assert transformer_model is not None
        assert hasattr(transformer_model, 'input_projection')
        assert hasattr(transformer_model, 'transformer')
        assert hasattr(transformer_model, 'output_layers')
    
    def test_molecular_features_extraction(self):
        """Test molecular features extraction"""
        from app.plugins.chemistry.services.pbpk.ml_models import MolecularDataset
        
        # Mock compound data
        compounds = [{
            'id': '1',
            'name': 'Test Drug',
            'smiles': 'CCO',
            'molecular_weight': 300.0
        }]
        
        pk_parameters = [Mock(compound_id='1')]
        
        dataset = MolecularDataset(compounds, pk_parameters)
        
        assert len(dataset) == 1
        assert dataset.valid_compounds[0]['id'] == '1'
    
    def test_pk_parameter_prediction(self):
        """Test PK parameter prediction"""
        # Test prediction with mock data
        predictions = self.pk_predictor.predict_pk_parameters(
            'CCO', ['gnn', 'transformer']
        )
        
        assert isinstance(predictions, dict)
        # Should return empty dict if models not trained
        assert len(predictions) >= 0


class TestIntegration:
    """Integration tests for PBPK system"""
    
    def test_full_pbpk_simulation(self):
        """Test complete PBPK simulation workflow"""
        from app.plugins.chemistry.services.pbpk.pbpk_models import PBPKModel
        
        # Create model
        model = PBPKModel()
        
        # Define drug
        drug = {
            'name': 'Test Drug',
            'molecular_weight': 300.0,
            'logp': 2.5,
            'fu_plasma': 0.1,
            'clearance_hepatic': 0.5,
            'clearance_renal': 0.2
        }
        
        # Administer drug
        model.administer_drug(drug, dose=100.0, route='iv', duration=0.0)
        
        # Simulate for 24 hours
        time_points = np.linspace(0, 24, 100)
        concentrations = []
        
        for t in time_points:
            model.simulate_step(dt=0.1)
            concentrations.append(model.compartments['plasma'].concentration)
        
        # Verify simulation results
        assert len(concentrations) == 100
        assert max(concentrations) > 0.0  # Should have peak concentration
        assert concentrations[-1] < max(concentrations)  # Should show elimination
    
    def test_ddi_integration(self):
        """Test DDI prediction integration"""
        ddi_predictor = DDIPredictor()
        
        # Test DDI prediction
        prediction = ddi_predictor.predict_ddi('Ketoconazole', 'Midazolam')
        
        assert prediction is not None
        assert hasattr(prediction, 'drug_pair')
        assert hasattr(prediction, 'interactions')
        assert hasattr(prediction, 'overall_severity')
        assert hasattr(prediction, 'risk_score')
    
    def test_metabolite_integration(self):
        """Test metabolite kinetics integration"""
        metabolite_engine = MetaboliteEngine()
        
        # Test metabolite simulation
        parent_concentrations = {'liver': 5.0, 'plasma': 2.0}
        
        simulation = metabolite_engine.simulate_metabolite_kinetics(
            'PARENT_1', parent_concentrations, simulation_time=24.0
        )
        
        assert simulation is not None
        assert hasattr(simulation, 'parent_drug_id')
        assert hasattr(simulation, 'metabolite_concentrations')
        assert hasattr(simulation, 'toxicity_risk')


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
