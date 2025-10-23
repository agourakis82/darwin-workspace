"""
Unit Tests for Molecular Properties Service
Tests RDKit-based molecular property calculations
"""

import pytest
from darwin.backend.kec_unified_api.app.plugins.chemistry.services.molecular_properties import (
    MolecularPropertiesService,
    get_molecular_properties_service
)


class TestMolecularPropertiesService:
    """Test suite for MolecularPropertiesService"""

    @pytest.fixture
    def service(self):
        """Fixture to provide molecular properties service instance"""
        return MolecularPropertiesService()

    @pytest.fixture
    def test_molecules(self):
        """Fixture providing test molecules"""
        return {
            "aspirin": "CC(=O)Oc1ccccc1C(=O)O",
            "caffeine": "CN1C=NC2=C1C(=O)N(C(=O)N2C)C",
            "ethanol": "CCO",
            "benzene": "c1ccccc1",
            "ibuprofen": "CC(C)Cc1ccc(cc1)C(C)C(=O)O"
        }

    # =====================================================
    # Basic Property Calculations
    # =====================================================

    def test_calculate_molecular_weight(self, service, test_molecules):
        """Test molecular weight calculation"""
        # Aspirin MW ≈ 180.16
        mw = service.calculate_molecular_weight(test_molecules["aspirin"])
        assert 179 < mw < 181

        # Caffeine MW ≈ 194.19
        mw_caffeine = service.calculate_molecular_weight(test_molecules["caffeine"])
        assert 193 < mw_caffeine < 195

        # Ethanol MW ≈ 46.07
        mw_ethanol = service.calculate_molecular_weight(test_molecules["ethanol"])
        assert 45 < mw_ethanol < 47

    def test_calculate_exact_mass(self, service, test_molecules):
        """Test exact molecular mass calculation"""
        exact_mass = service.calculate_exact_mass(test_molecules["aspirin"])
        assert 179 < exact_mass < 181
        assert isinstance(exact_mass, float)

    def test_calculate_logp(self, service, test_molecules):
        """Test logP (lipophilicity) calculation"""
        # Aspirin logP ≈ 1.2
        logp = service.calculate_logp(test_molecules["aspirin"])
        assert 0.5 < logp < 2.0

        # Ethanol logP ≈ -0.3
        logp_ethanol = service.calculate_logp(test_molecules["ethanol"])
        assert -1.0 < logp_ethanol < 0.5

    def test_calculate_tpsa(self, service, test_molecules):
        """Test TPSA (Topological Polar Surface Area) calculation"""
        # Aspirin TPSA ≈ 63.6 Ų
        tpsa = service.calculate_tpsa(test_molecules["aspirin"])
        assert 60 < tpsa < 70

        # Benzene TPSA = 0 (no polar atoms)
        tpsa_benzene = service.calculate_tpsa(test_molecules["benzene"])
        assert tpsa_benzene == 0.0

    def test_count_hbd(self, service, test_molecules):
        """Test hydrogen bond donor counting"""
        # Aspirin has 1 HBD (carboxylic acid)
        hbd = service.count_hbd(test_molecules["aspirin"])
        assert hbd == 1

        # Ethanol has 1 HBD
        hbd_ethanol = service.count_hbd(test_molecules["ethanol"])
        assert hbd_ethanol == 1

        # Benzene has 0 HBD
        hbd_benzene = service.count_hbd(test_molecules["benzene"])
        assert hbd_benzene == 0

    def test_count_hba(self, service, test_molecules):
        """Test hydrogen bond acceptor counting"""
        # Aspirin has 3 HBA (RDKit Lipinski definition)
        hba = service.count_hba(test_molecules["aspirin"])
        assert hba == 3

        # Caffeine has 6 HBA
        hba_caffeine = service.count_hba(test_molecules["caffeine"])
        assert hba_caffeine == 6

    def test_count_rotatable_bonds(self, service, test_molecules):
        """Test rotatable bond counting"""
        # Aspirin has 2 rotatable bonds (RDKit definition)
        rotatable = service.count_rotatable_bonds(test_molecules["aspirin"])
        assert rotatable == 2

        # Benzene has 0 rotatable bonds
        rotatable_benzene = service.count_rotatable_bonds(test_molecules["benzene"])
        assert rotatable_benzene == 0

    def test_count_aromatic_rings(self, service, test_molecules):
        """Test aromatic ring counting"""
        # Aspirin has 1 aromatic ring
        aromatic = service.count_aromatic_rings(test_molecules["aspirin"])
        assert aromatic == 1

        # Caffeine has 2 aromatic rings
        aromatic_caffeine = service.count_aromatic_rings(test_molecules["caffeine"])
        assert aromatic_caffeine == 2

    # =====================================================
    # Drug-Likeness Rules
    # =====================================================

    def test_check_lipinski(self, service, test_molecules):
        """Test Lipinski Rule of Five"""
        # Aspirin should pass Lipinski
        passes = service.check_lipinski(test_molecules["aspirin"])
        assert passes is True

        # Caffeine should pass Lipinski
        passes_caffeine = service.check_lipinski(test_molecules["caffeine"])
        assert passes_caffeine is True

    def test_count_lipinski_violations(self, service, test_molecules):
        """Test Lipinski violation counting"""
        # Aspirin should have 0 violations
        violations = service.count_lipinski_violations(test_molecules["aspirin"])
        assert violations == 0

        # Create a large molecule that violates
        large_molecule = "C" * 100  # Very large chain
        violations_large = service.count_lipinski_violations(large_molecule)
        assert violations_large > 0

    def test_calculate_qed(self, service, test_molecules):
        """Test QED (drug-likeness) calculation"""
        # QED should be between 0 and 1
        qed = service.calculate_qed(test_molecules["aspirin"])
        assert 0.0 <= qed <= 1.0

        # Drug-like molecules should have higher QED
        qed_aspirin = service.calculate_qed(test_molecules["aspirin"])
        qed_caffeine = service.calculate_qed(test_molecules["caffeine"])
        assert qed_aspirin > 0.4
        assert qed_caffeine > 0.4

    # =====================================================
    # Additional Properties
    # =====================================================

    def test_calculate_molar_refractivity(self, service, test_molecules):
        """Test molar refractivity calculation"""
        mr = service.calculate_molar_refractivity(test_molecules["aspirin"])
        assert mr > 0
        assert isinstance(mr, float)

    def test_count_rings(self, service, test_molecules):
        """Test total ring counting"""
        # Aspirin has 1 ring
        rings = service.count_rings(test_molecules["aspirin"])
        assert rings == 1

        # Caffeine has 2 fused rings
        rings_caffeine = service.count_rings(test_molecules["caffeine"])
        assert rings_caffeine == 2

    def test_calculate_formal_charge(self, service, test_molecules):
        """Test formal charge calculation"""
        # Neutral molecules should have charge 0
        charge = service.calculate_formal_charge(test_molecules["aspirin"])
        assert charge == 0

    def test_count_heavy_atoms(self, service, test_molecules):
        """Test heavy atom counting"""
        # Benzene has 6 heavy atoms (6 carbons)
        heavy = service.count_heavy_atoms(test_molecules["benzene"])
        assert heavy == 6

        # Ethanol has 3 heavy atoms (2C + 1O)
        heavy_ethanol = service.count_heavy_atoms(test_molecules["ethanol"])
        assert heavy_ethanol == 3

    def test_calculate_fraction_csp3(self, service, test_molecules):
        """Test sp3 carbon fraction calculation"""
        # Benzene has no sp3 carbons (all aromatic)
        fsp3 = service.calculate_fraction_csp3(test_molecules["benzene"])
        assert fsp3 == 0.0

        # Ethanol has all sp3 carbons
        fsp3_ethanol = service.calculate_fraction_csp3(test_molecules["ethanol"])
        assert fsp3_ethanol == 1.0

    def test_calculate_sas(self, service, test_molecules):
        """Test Synthetic Accessibility Score"""
        # SAS should be between 1 (easy) and 10 (difficult)
        sas = service.calculate_sas(test_molecules["aspirin"])
        assert 1.0 <= sas <= 10.0

        # Simple molecules should have lower SAS
        sas_ethanol = service.calculate_sas(test_molecules["ethanol"])
        assert sas_ethanol < 5.0

    # =====================================================
    # Comprehensive Properties
    # =====================================================

    def test_get_all_properties(self, service, test_molecules):
        """Test getting all properties at once"""
        props = service.get_all_properties(test_molecules["aspirin"])

        # Check all expected keys are present
        expected_keys = [
            "molecular_weight", "exact_mass", "heavy_atom_count",
            "formal_charge", "logp", "molar_refractivity",
            "h_bond_donors", "h_bond_acceptors", "tpsa",
            "rotatable_bonds", "aromatic_rings", "saturated_rings",
            "total_rings", "fraction_csp3", "qed",
            "lipinski_violations", "synthetic_accessibility"
        ]

        for key in expected_keys:
            assert key in props
            assert isinstance(props[key], (int, float))

    # =====================================================
    # Coordinate Generation
    # =====================================================

    def test_generate_2d_coordinates(self, service, test_molecules):
        """Test 2D coordinate generation"""
        coords_2d = service.generate_2d_coordinates(test_molecules["benzene"])

        # Benzene has 6 atoms
        assert len(coords_2d) == 6

        # Each coordinate should be (x, y)
        for coord in coords_2d:
            assert len(coord) == 2
            assert isinstance(coord[0], float)
            assert isinstance(coord[1], float)

    def test_generate_3d_coordinates(self, service, test_molecules):
        """Test 3D coordinate generation"""
        coords_3d = service.generate_3d_coordinates(test_molecules["ethanol"], optimize=True)

        # Each coordinate should be (x, y, z)
        for coord in coords_3d:
            assert len(coord) == 3
            assert isinstance(coord[0], float)
            assert isinstance(coord[1], float)
            assert isinstance(coord[2], float)

    # =====================================================
    # Error Handling
    # =====================================================

    def test_invalid_smiles(self, service):
        """Test handling of invalid SMILES"""
        with pytest.raises(ValueError, match="Invalid SMILES"):
            service.calculate_molecular_weight("INVALID_SMILES_123")

    def test_empty_smiles(self, service):
        """Test handling of empty SMILES"""
        # Empty SMILES is valid in RDKit (represents empty molecule)
        # MW of empty molecule is 0
        mw = service.calculate_molecular_weight("")
        assert mw == 0.0

    # =====================================================
    # Singleton Pattern
    # =====================================================

    def test_singleton_instance(self):
        """Test that get_molecular_properties_service returns singleton"""
        service1 = get_molecular_properties_service()
        service2 = get_molecular_properties_service()
        assert service1 is service2

    # =====================================================
    # RDKit Availability
    # =====================================================

    def test_rdkit_availability(self, service):
        """Test that RDKit is available"""
        assert service.rdkit_available is True


# =====================================================
# Integration Tests
# =====================================================

class TestMolecularPropertiesIntegration:
    """Integration tests for molecular properties"""

    def test_drug_molecule_analysis(self):
        """Test complete analysis of a drug molecule"""
        service = get_molecular_properties_service()

        # Analyze ibuprofen
        ibuprofen = "CC(C)Cc1ccc(cc1)C(C)C(=O)O"
        props = service.get_all_properties(ibuprofen)

        # Check drug-like properties
        assert props["molecular_weight"] < 500
        assert props["logp"] < 5
        assert props["h_bond_donors"] <= 5
        assert props["h_bond_acceptors"] <= 10
        assert props["lipinski_violations"] <= 1

    def test_multiple_molecules_batch(self):
        """Test analyzing multiple molecules"""
        service = get_molecular_properties_service()

        molecules = [
            "CCO",  # Ethanol
            "c1ccccc1",  # Benzene
            "CC(=O)O"  # Acetic acid
        ]

        results = []
        for smiles in molecules:
            props = service.get_all_properties(smiles)
            results.append(props)

        assert len(results) == 3
        for result in results:
            assert "molecular_weight" in result
            assert "logp" in result
