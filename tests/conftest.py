"""
Global pytest configuration and shared fixtures for DARWIN testing suite.
"""

import pytest
import asyncio
import numpy as np
import networkx as nx
from pathlib import Path
from typing import Dict, List, Any
from unittest.mock import Mock, AsyncMock, MagicMock
import tempfile
import shutil

# ============================================================================
# Session Fixtures
# ============================================================================

@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
def test_data_dir():
    """Path to test data directory."""
    return Path(__file__).parent / "data"


@pytest.fixture(scope="session")
def temp_dir():
    """Create a temporary directory for the session."""
    temp_path = tempfile.mkdtemp(prefix="darwin_test_")
    yield Path(temp_path)
    shutil.rmtree(temp_path, ignore_errors=True)


# ============================================================================
# Network/Graph Fixtures
# ============================================================================

@pytest.fixture
def simple_graph():
    """Create a simple test graph."""
    G = nx.Graph()
    G.add_edges_from([(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)])
    return G


@pytest.fixture
def pore_network_graph():
    """Create a synthetic pore network graph for testing."""
    G = nx.random_geometric_graph(50, 0.3, seed=42)
    
    # Add pore properties
    for node in G.nodes():
        G.nodes[node]['volume'] = np.random.uniform(100, 1000)
        G.nodes[node]['diameter'] = np.random.uniform(50, 200)
        G.nodes[node]['position'] = np.random.rand(3) * 100
    
    # Add throat properties
    for u, v in G.edges():
        G.edges[u, v]['diameter'] = np.random.uniform(20, 100)
        G.edges[u, v]['length'] = np.random.uniform(10, 50)
    
    return G


@pytest.fixture
def scaffold_image_3d():
    """Create a synthetic 3D scaffold image (binary voxel data)."""
    # Create a simple gyroid-like structure
    size = (50, 50, 50)
    x, y, z = np.meshgrid(
        np.linspace(0, 2*np.pi, size[0]),
        np.linspace(0, 2*np.pi, size[1]),
        np.linspace(0, 2*np.pi, size[2]),
        indexing='ij'
    )
    
    # Gyroid equation: sin(x)cos(y) + sin(y)cos(z) + sin(z)cos(x) = 0
    gyroid = np.sin(x)*np.cos(y) + np.sin(y)*np.cos(z) + np.sin(z)*np.cos(x)
    
    # Threshold to create binary image (pores = 1, solid = 0)
    scaffold = (gyroid > 0).astype(np.uint8)
    
    return scaffold


# ============================================================================
# Molecular/Chemistry Fixtures
# ============================================================================

@pytest.fixture
def sample_smiles():
    """Sample SMILES strings for testing."""
    return {
        'aspirin': 'CC(=O)Oc1ccccc1C(=O)O',
        'caffeine': 'CN1C=NC2=C1C(=O)N(C(=O)N2C)C',
        'ibuprofen': 'CC(C)Cc1ccc(cc1)C(C)C(=O)O',
        'morphine': 'CN1CC[C@]23[C@@H]4[C@H]1CC5=C2C(=C(C=C5)O)O[C@H]3[C@H](C=C4)O',
        'simple': 'CCO'  # ethanol
    }


@pytest.fixture
def sample_molecular_properties():
    """Sample molecular properties for testing."""
    return {
        'molecular_weight': 180.16,
        'logP': 1.23,
        'hbd': 2,  # H-bond donors
        'hba': 3,  # H-bond acceptors
        'tpsa': 37.3,  # Topological polar surface area
        'rotatable_bonds': 3
    }


# ============================================================================
# PBPK/Pharmacology Fixtures
# ============================================================================

@pytest.fixture
def sample_drug_parameters():
    """Sample drug parameters for PBPK modeling."""
    return {
        'molecular_weight': 250.0,
        'logP': 2.5,
        'pKa': 7.4,
        'fu': 0.1,  # Fraction unbound
        'BP': 1.0,  # Blood-to-plasma ratio
        'CLint': 100.0,  # Intrinsic clearance (μL/min/million cells)
        'Peff': 5.0,  # Effective permeability (10^-4 cm/s)
    }


@pytest.fixture
def pbpk_compartments():
    """Standard PBPK compartment names."""
    return [
        'lung', 'heart', 'brain', 'muscle', 'skin', 'adipose',
        'bone', 'liver', 'kidney', 'gut', 'spleen', 'pancreas',
        'arterial', 'venous'
    ]


# ============================================================================
# Medical/Clinical Fixtures
# ============================================================================

@pytest.fixture
def sample_phq9_responses():
    """Sample PHQ-9 questionnaire responses."""
    return {
        'scores': [1, 2, 1, 2, 0, 1, 1, 0, 0],  # Sum = 8 (mild depression)
        'interpretation': 'mild'
    }


@pytest.fixture
def sample_lab_results():
    """Sample laboratory test results."""
    return {
        'glucose': {'value': 95, 'unit': 'mg/dL', 'normal_range': (70, 100)},
        'hemoglobin': {'value': 14.5, 'unit': 'g/dL', 'normal_range': (13.5, 17.5)},
        'creatinine': {'value': 1.0, 'unit': 'mg/dL', 'normal_range': (0.7, 1.3)},
        'alt': {'value': 25, 'unit': 'U/L', 'normal_range': (7, 56)},
    }


# ============================================================================
# Scientific Data Fixtures
# ============================================================================

@pytest.fixture
def sample_dataset_normal():
    """Sample normally distributed dataset."""
    np.random.seed(42)
    return np.random.normal(loc=100, scale=15, size=100)


@pytest.fixture
def sample_dataset_pairs():
    """Sample paired datasets for comparison."""
    np.random.seed(42)
    control = np.random.normal(loc=100, scale=15, size=50)
    treatment = np.random.normal(loc=110, scale=15, size=50)
    return {'control': control, 'treatment': treatment}


@pytest.fixture
def sample_correlation_data():
    """Sample data with known correlation."""
    np.random.seed(42)
    x = np.linspace(0, 10, 100)
    y = 2 * x + 5 + np.random.normal(0, 2, 100)
    return {'x': x, 'y': y, 'expected_r': 0.95}


# ============================================================================
# API/Backend Fixtures
# ============================================================================

@pytest.fixture
def mock_chromadb_collection():
    """Mock ChromaDB collection."""
    collection = Mock()
    collection.add = Mock(return_value=None)
    collection.query = Mock(return_value={
        'ids': [['mem_001', 'mem_002']],
        'documents': [['Test doc 1', 'Test doc 2']],
        'metadatas': [[{'title': 'Test 1'}, {'title': 'Test 2'}]],
        'distances': [[0.1, 0.2]]
    })
    collection.get = Mock(return_value={
        'ids': ['mem_001'],
        'documents': ['Test doc 1'],
        'metadatas': [{'title': 'Test 1'}]
    })
    return collection


@pytest.fixture
def mock_fastapi_client():
    """Mock FastAPI test client."""
    from fastapi.testclient import TestClient
    from darwin.backend.kec_unified_api.app.minimal_main import app
    return TestClient(app)


@pytest.fixture
def auth_headers():
    """Authentication headers for API tests."""
    return {
        "Authorization": "Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE",
        "Content-Type": "application/json"
    }


# ============================================================================
# File/IO Fixtures
# ============================================================================

@pytest.fixture
def sample_csv_file(temp_dir):
    """Create a sample CSV file."""
    csv_path = temp_dir / "test_data.csv"
    data = "name,value,category\nA,10,X\nB,20,Y\nC,15,X\n"
    csv_path.write_text(data)
    return csv_path


@pytest.fixture
def sample_json_file(temp_dir):
    """Create a sample JSON file."""
    import json
    json_path = temp_dir / "test_data.json"
    data = {"key1": "value1", "key2": [1, 2, 3], "key3": {"nested": True}}
    json_path.write_text(json.dumps(data))
    return json_path


# ============================================================================
# Mock External APIs
# ============================================================================

@pytest.fixture
def mock_pubchem_api():
    """Mock PubChem API responses."""
    mock = Mock()
    mock.get_compound = Mock(return_value={
        'cid': 2244,
        'molecular_formula': 'C9H8O4',
        'molecular_weight': 180.16,
        'iupac_name': '2-acetoxybenzoic acid'
    })
    return mock


@pytest.fixture
def mock_huggingface_api():
    """Mock HuggingFace API responses."""
    mock = Mock()
    mock.inference = AsyncMock(return_value={
        'generated_text': 'This is a test response.'
    })
    mock.embeddings = AsyncMock(return_value=np.random.rand(768).tolist())
    return mock


# ============================================================================
# Performance/Benchmarking Fixtures
# ============================================================================

@pytest.fixture
def performance_timer():
    """Timer for performance testing."""
    import time
    
    class Timer:
        def __init__(self):
            self.start_time = None
            self.end_time = None
        
        def start(self):
            self.start_time = time.perf_counter()
        
        def stop(self):
            self.end_time = time.perf_counter()
            return self.elapsed()
        
        def elapsed(self):
            if self.start_time and self.end_time:
                return self.end_time - self.start_time
            return None
    
    return Timer()


# ============================================================================
# Pytest Hooks
# ============================================================================

def pytest_configure(config):
    """Configure pytest with custom settings."""
    # Ensure test data directory exists
    test_data = Path(__file__).parent / "data"
    test_data.mkdir(exist_ok=True)
    
    # Ensure logs directory exists
    logs_dir = Path(__file__).parent / "logs"
    logs_dir.mkdir(exist_ok=True)


def pytest_collection_modifyitems(config, items):
    """Modify test items during collection."""
    for item in items:
        # Add 'unit' marker to test files in unit directories
        if "unit" in str(item.fspath):
            item.add_marker(pytest.mark.unit)
        
        # Add 'integration' marker to test files in integration directories
        if "integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        
        # Add 'e2e' marker to test files in e2e directories
        if "e2e" in str(item.fspath):
            item.add_marker(pytest.mark.e2e)
        
        # Add plugin-specific markers based on file path
        plugins = [
            'biomaterials', 'chemistry', 'pbpk', 'psychiatry',
            'internal_medicine', 'meta_discovery', 'q1_scholar',
            'discovery', 'heliobiology', 'complex_systems',
            'physics', 'philosophy', 'huggingface', 'quantum',
            'neuroscience'
        ]
        
        for plugin in plugins:
            if plugin in str(item.fspath):
                item.add_marker(getattr(pytest.mark, plugin))




