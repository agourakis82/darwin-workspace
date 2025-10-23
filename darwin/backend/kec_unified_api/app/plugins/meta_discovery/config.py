"""
Meta-Discovery Configuration
Cross-plugin autonomous research system
"""

from pathlib import Path

# F: Drive base directory for meta-discovery
F_DRIVE_BASE = Path("/mnt/f/ml-models/meta-discovery")

# Discovery directories
HYPOTHESES_DIR = F_DRIVE_BASE / "hypotheses"
EXPERIMENTS_DIR = F_DRIVE_BASE / "experiments"
DISCOVERIES_DIR = F_DRIVE_BASE / "discoveries"
SYNTHESIS_DIR = F_DRIVE_BASE / "synthesis"
KNOWLEDGE_GRAPH_DIR = F_DRIVE_BASE / "knowledge_graph"
CROSS_DOMAIN_DIR = F_DRIVE_BASE / "cross_domain"

# Ensure all directories exist
for directory in [
    HYPOTHESES_DIR,
    EXPERIMENTS_DIR,
    DISCOVERIES_DIR,
    SYNTHESIS_DIR,
    KNOWLEDGE_GRAPH_DIR,
    CROSS_DOMAIN_DIR
]:
    directory.mkdir(parents=True, exist_ok=True)

# Available plugins for cross-domain discovery
AVAILABLE_PLUGINS = [
    "biomaterials",
    "huggingface",
    "heliobiology",
    "psychiatry",
    "complex_systems",
    "internal_medicine",
    "philosophy"
]

# Cross-domain connection types
CONNECTION_TYPES = [
    "causal",           # X causes Y
    "correlational",    # X correlates with Y
    "mechanistic",      # X explains mechanism of Y
    "analogical",       # X is analogous to Y
    "emergent",         # X + Y → emergent property Z
    "synergistic",      # X + Y > X + Y (synergy)
    "contradictory",    # X contradicts Y (important!)
    "complementary"     # X complements Y
]

# Discovery confidence levels
CONFIDENCE_LEVELS = {
    "speculative": 0.3,
    "hypothesis": 0.5,
    "supported": 0.7,
    "validated": 0.9,
    "established": 0.95
}

# Novelty scoring criteria
NOVELTY_CRITERIA = [
    "unprecedented_connection",     # Never connected before
    "cross_domain_insight",         # Insights from domain A → domain B
    "emergent_pattern",             # Pattern emerges from multiple domains
    "contradicts_assumption",       # Challenges existing belief
    "unifies_theories",            # Connects previously separate theories
    "practical_application",        # Immediate practical use
    "paradigm_shift"               # Potential to change field
]

# Autonomous research modes
RESEARCH_MODES = {
    "exploratory": {
        "description": "Explore connections without specific target",
        "creativity": 0.8,
        "rigor": 0.5
    },
    "hypothesis_driven": {
        "description": "Test specific hypothesis across domains",
        "creativity": 0.5,
        "rigor": 0.9
    },
    "serendipity": {
        "description": "Look for unexpected connections",
        "creativity": 0.95,
        "rigor": 0.3
    },
    "validation": {
        "description": "Validate existing discoveries rigorously",
        "creativity": 0.2,
        "rigor": 0.95
    }
}

# Example cross-domain hypotheses (seed the system)
SEED_HYPOTHESES = [
    {
        "hypothesis": "Geomagnetic storms correlate with changes in scaffold biomechanics via cellular stress responses",
        "domains": ["heliobiology", "biomaterials", "complex_systems"],
        "testable": True,
        "novelty": 0.95
    },
    {
        "hypothesis": "Network topology of neuroimaging data predicts response to scaffold-based neural tissue engineering",
        "domains": ["psychiatry", "biomaterials", "complex_systems"],
        "testable": True,
        "novelty": 0.88
    },
    {
        "hypothesis": "Philosophical frameworks of causation can improve diagnostic reasoning in internal medicine",
        "domains": ["philosophy", "internal_medicine"],
        "testable": True,
        "novelty": 0.72
    },
    {
        "hypothesis": "Mental health symptom networks exhibit same topology as geomagnetic disturbance patterns",
        "domains": ["heliobiology", "psychiatry", "complex_systems"],
        "testable": True,
        "novelty": 0.91
    }
]


def get_storage_info() -> dict:
    """Get F: drive storage statistics"""
    import shutil

    stats = shutil.disk_usage("/mnt/f")

    return {
        "total_gb": stats.total / (1024**3),
        "used_gb": stats.used / (1024**3),
        "free_gb": stats.free / (1024**3),
        "percent_used": (stats.used / stats.total) * 100
    }
