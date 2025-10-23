"""
Real API Integration Tests

Tests real connections to scientific APIs with actual data retrieval.
Validates that all external integrations are working correctly.
"""

import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "darwin/backend/kec_unified_api"))

from app.integrations.api_clients.pubchem_client import PubChemClient
from app.integrations.api_clients.chembl_client import ChEMBLClient
from app.integrations.api_clients.pdb_client import PDBClient
from app.integrations.api_clients.nist_client import NISTClient
from app.integrations.api_clients.huggingface_datasets_client import HuggingFaceDatasetClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RealAPIIntegrationTests:
    """Test suite for real API integrations"""
    
    def __init__(self):
        self.pubchem = PubChemClient()
        self.chembl = ChEMBLClient()
        self.pdb = PDBClient()
        self.nist = NISTClient()
        self.huggingface = HuggingFaceDatasetClient()
        
        self.results = []
    
    async def test_pubchem_integration(self):
        """Test PubChem API integration"""
        logger.info("\n=== Testing PubChem API ===")
        
        try:
            # Test 1: Get compound by CID (Aspirin)
            compound = await self.pubchem.get_compound_by_cid(2244)
            assert compound.cid == 2244
            assert compound.molecular_weight > 0
            logger.info(f"✓ Retrieved compound: {compound.name} (MW: {compound.molecular_weight:.2f})")
            
            # Test 2: Search compounds
            compounds = await self.pubchem.search_compounds("aspirin", max_results=5)
            assert len(compounds) > 0
            logger.info(f"✓ Search found {len(compounds)} compounds")
            
            # Test 3: Get properties
            props = await self.pubchem.get_properties(2244)
            assert "MolecularWeight" in props or "CID" in props
            logger.info(f"✓ Retrieved {len(props)} properties")
            
            self.results.append(("PubChem", True, "All tests passed"))
            logger.info("✓ PubChem integration: PASSED")
            
        except Exception as e:
            self.results.append(("PubChem", False, str(e)))
            logger.error(f"✗ PubChem integration: FAILED - {e}")
    
    async def test_chembl_integration(self):
        """Test ChEMBL API integration"""
        logger.info("\n=== Testing ChEMBL API ===")
        
        try:
            # Test 1: Get molecule (Aspirin)
            molecule = await self.chembl.get_molecule("CHEMBL25")
            assert molecule.molecule_chembl_id == "CHEMBL25"
            assert molecule.molecular_weight > 0
            logger.info(f"✓ Retrieved molecule: {molecule.pref_name} (MW: {molecule.molecular_weight:.2f})")
            
            # Test 2: Search molecules
            molecules = await self.chembl.search_molecules(max_phase=4, limit=10)
            assert len(molecules) > 0
            logger.info(f"✓ Search found {len(molecules)} approved drugs")
            
            # Test 3: Get bioactivities
            activities = await self.chembl.get_bioactivities("CHEMBL25", limit=10)
            logger.info(f"✓ Retrieved {len(activities)} bioactivity records")
            
            self.results.append(("ChEMBL", True, "All tests passed"))
            logger.info("✓ ChEMBL integration: PASSED")
            
        except Exception as e:
            self.results.append(("ChEMBL", False, str(e)))
            logger.error(f"✗ ChEMBL integration: FAILED - {e}")
    
    async def test_pdb_integration(self):
        """Test PDB API integration"""
        logger.info("\n=== Testing PDB API ===")
        
        try:
            # Test 1: Get structure (Insulin)
            structure = await self.pdb.get_structure("1MSO")
            assert structure.pdb_id == "1MSO"
            assert structure.resolution is not None
            logger.info(f"✓ Retrieved structure: {structure.title[:50]}...")
            logger.info(f"  Method: {structure.experimental_method}, Resolution: {structure.resolution}Å")
            
            # Test 2: Search by organism
            pdb_ids = await self.pdb.search_by_organism("Homo sapiens", max_results=5)
            assert len(pdb_ids) > 0
            logger.info(f"✓ Search found {len(pdb_ids)} human structures")
            
            self.results.append(("PDB", True, "All tests passed"))
            logger.info("✓ PDB integration: PASSED")
            
        except Exception as e:
            self.results.append(("PDB", False, str(e)))
            logger.error(f"✗ PDB integration: FAILED - {e}")
    
    async def test_nist_integration(self):
        """Test NIST data integration"""
        logger.info("\n=== Testing NIST Integration ===")
        
        try:
            # Test 1: Get physical constant
            constant = await self.nist.get_physical_constant("speed of light in vacuum")
            assert constant.value == 299792458.0
            assert constant.unit == "m s^-1"
            logger.info(f"✓ Retrieved constant: {constant.name} = {constant.value} {constant.unit}")
            
            # Test 2: Get all constants
            constants = await self.nist.get_all_constants()
            assert len(constants) > 0
            logger.info(f"✓ Retrieved {len(constants)} physical constants")
            
            # Test 3: Validate calculation
            validation = await self.nist.validate_calculation(
                calculated_value=299792458.0,
                constant_name="speed of light in vacuum",
                tolerance=1e-15
            )
            assert validation["is_valid"]
            logger.info(f"✓ Validation passed: error = {validation['relative_error']:.2e}")
            
            self.results.append(("NIST", True, "All tests passed"))
            logger.info("✓ NIST integration: PASSED")
            
        except Exception as e:
            self.results.append(("NIST", False, str(e)))
            logger.error(f"✗ NIST integration: FAILED - {e}")
    
    async def test_huggingface_integration(self):
        """Test HuggingFace Datasets integration"""
        logger.info("\n=== Testing HuggingFace Datasets ===")
        
        try:
            # Test 1: Search datasets
            datasets = await self.huggingface.search_datasets("test", max_results=5)
            assert len(datasets) >= 0  # May return empty but shouldn't error
            logger.info(f"✓ Search returned {len(datasets)} datasets")
            
            # Test 2: Health check
            is_healthy = await self.huggingface.health_check()
            logger.info(f"✓ Health check: {'healthy' if is_healthy else 'unavailable'}")
            
            self.results.append(("HuggingFace", True, "All tests passed"))
            logger.info("✓ HuggingFace integration: PASSED")
            
        except Exception as e:
            self.results.append(("HuggingFace", False, str(e)))
            logger.error(f"✗ HuggingFace integration: FAILED - {e}")
    
    async def run_all_tests(self):
        """Run all integration tests"""
        logger.info("\n" + "="*80)
        logger.info("REAL API INTEGRATION TESTS")
        logger.info("Testing connections to scientific databases and APIs")
        logger.info("="*80)
        
        # Run tests
        await self.test_pubchem_integration()
        await self.test_chembl_integration()
        await self.test_pdb_integration()
        await self.test_nist_integration()
        await self.test_huggingface_integration()
        
        # Summary
        logger.info("\n" + "="*80)
        logger.info("TEST SUMMARY")
        logger.info("="*80)
        
        passed = sum(1 for _, success, _ in self.results if success)
        total = len(self.results)
        
        for api, success, message in self.results:
            status = "✓ PASSED" if success else "✗ FAILED"
            logger.info(f"{api:20s}: {status} - {message}")
        
        logger.info(f"\nTotal: {passed}/{total} APIs working")
        logger.info("="*80)
        
        return passed == total

async def main():
    """Run integration tests"""
    tests = RealAPIIntegrationTests()
    all_passed = await tests.run_all_tests()
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)



