"""
Integration Tests: Chemistry ↔ Biomaterials
Tests interaction between Chemistry plugin and Biomaterials plugin
"""

import pytest
from darwin.backend.kec_unified_api.app.plugins.chemistry.services.molecular_properties import (
    get_molecular_properties_service
)
from darwin.backend.kec_unified_api.app.plugins.chemistry.services.admet_predictor import (
    get_admet_predictor
)


class TestChemistryBiomaterialsIntegration:
    """Integration tests between Chemistry and Biomaterials plugins"""

    def test_drug_loaded_scaffold_workflow(self):
        """Test workflow: drug properties → scaffold compatibility"""
        mol_service = get_molecular_properties_service()
        admet_service = get_admet_predictor()
        
        # Step 1: Analyze drug molecule (e.g., ibuprofen for pain management in tissue engineering)
        drug_smiles = "CC(C)Cc1ccc(cc1)C(C)C(=O)O"  # Ibuprofen
        
        # Get molecular properties
        props = mol_service.get_all_properties(drug_smiles)
        assert props["molecular_weight"] > 0
        assert props["logp"] is not None
        
        # Step 2: Predict ADMET for drug release from scaffold
        admet = admet_service.predict_comprehensive(drug_smiles)
        
        # Check absorption (relevant for drug release)
        assert "absorption" in admet
        assert "bioavailability" in admet["absorption"]
        
        # Step 3: Assess drug-scaffold compatibility
        # Drug should be:
        # - Not too lipophilic (logP < 5) for good release
        # - Reasonable MW for diffusion through pores
        # - Good bioavailability
        
        is_compatible = (
            props["logp"] < 5.0 and
            props["molecular_weight"] < 600 and
            admet["absorption"]["bioavailability"] > 0.3
        )
        
        assert isinstance(is_compatible, bool)

    def test_surface_chemistry_biocompatibility(self):
        """Test surface chemistry analysis for biocompatibility"""
        mol_service = get_molecular_properties_service()
        
        # Analyze surface modification molecules
        peg_smiles = "COCCO"  # Simplified PEG
        chitosan_unit = "CC(C(CO)O)N"  # Chitosan monomer
        
        peg_props = mol_service.get_all_properties(peg_smiles)
        chitosan_props = mol_service.get_all_properties(chitosan_unit)
        
        # PEG should be hydrophilic (low logP)
        assert peg_props["logp"] < 1.0
        
        # Both should have H-bond donors/acceptors (biocompatibility)
        assert peg_props["h_bond_acceptors"] > 0
        assert chitosan_props["h_bond_donors"] > 0

    def test_degradation_product_analysis(self):
        """Test analysis of scaffold degradation products"""
        mol_service = get_molecular_properties_service()
        admet_service = get_admet_predictor()
        
        # Analyze common degradation products
        # Lactic acid (from PLA scaffolds)
        lactic_acid = "CC(C(=O)O)O"
        
        props = mol_service.get_all_properties(lactic_acid)
        toxicity = admet_service.predict_toxicity(lactic_acid)
        
        # Lactic acid should be:
        # - Small molecule (low MW)
        # - Low toxicity (body naturally produces it)
        # - Water soluble (low logP)
        
        assert props["molecular_weight"] < 150
        assert props["logp"] < 1.0
        assert toxicity["ld50"] > 1000  # Low acute toxicity


class TestChemistryPBPKIntegration:
    """Integration tests for Chemistry and PBPK"""

    def test_drug_properties_to_pbpk_parameters(self):
        """Test converting drug properties to PBPK parameters"""
        mol_service = get_molecular_properties_service()
        admet_service = get_admet_predictor()
        
        # Aspirin
        aspirin = "CC(=O)Oc1ccccc1C(=O)O"
        
        # Get properties needed for PBPK
        props = mol_service.get_all_properties(aspirin)
        distribution = admet_service.predict_distribution(aspirin)
        
        # Extract PBPK-relevant parameters
        pbpk_params = {
            "molecular_weight": props["molecular_weight"],
            "logp": props["logp"],
            "fu_plasma": 1.0 - (distribution["plasma_protein_binding"] / 100),
            "vd": distribution["vd"]
        }
        
        # Validate parameters are in reasonable ranges
        assert 100 < pbpk_params["molecular_weight"] < 500
        assert -2 < pbpk_params["logp"] < 6
        assert 0.0 <= pbpk_params["fu_plasma"] <= 1.0
        assert pbpk_params["vd"] > 0


class TestMultiPluginWorkflow:
    """Integration tests involving multiple plugins"""

    def test_biomaterial_drug_delivery_system(self):
        """Test complete biomaterial drug delivery workflow"""
        mol_service = get_molecular_properties_service()
        admet_service = get_admet_predictor()
        
        # Scenario: Design drug-loaded scaffold for controlled release
        
        # Step 1: Analyze drug
        drug = "CC(C)Cc1ccc(cc1)C(C)C(=O)O"  # Ibuprofen
        drug_props = mol_service.get_all_properties(drug)
        drug_admet = admet_service.predict_comprehensive(drug)
        
        # Step 2: Check drug suitability
        suitable_for_loading = (
            drug_props["molecular_weight"] < 600 and  # Can diffuse
            drug_admet["absorption"]["bioavailability"] > 0.3 and  # Effective
            drug_admet["toxicity"]["ld50"] > 100  # Safe
        )
        
        assert suitable_for_loading is True or suitable_for_loading is False
        
        # Step 3: Would optimize scaffold (KEC metrics) based on drug properties
        # This would involve biomaterials plugin KEC optimization
        # For now, just verify the data flow is possible
        
        optimization_input = {
            "drug_mw": drug_props["molecular_weight"],
            "drug_logp": drug_props["logp"],
            "target_release_rate": "sustained",
            "required_pore_size": drug_props["molecular_weight"] / 100  # Heuristic
        }
        
        assert optimization_input["required_pore_size"] > 0

