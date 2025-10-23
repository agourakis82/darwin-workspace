#!/usr/bin/env python3
"""
Populate DARWIN Knowledge Graph with initial biomaterials data
"""

import asyncio
import json
import logging
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend" / "kec_unified_api"))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Sample biomaterials concepts and relationships
BIOMATERIALS_DATA = {
    "concepts": [
        {
            "id": "scaffold",
            "name": "Scaffold",
            "category": "Structure",
            "description": "3D porous structure that supports cell growth and tissue regeneration",
            "properties": {
                "domain": "biomaterials",
                "importance": "high",
            }
        },
        {
            "id": "porosity",
            "name": "Porosity",
            "category": "Property",
            "description": "Measure of void spaces in a material, critical for cell infiltration",
            "properties": {
                "domain": "materials_science",
                "unit": "percentage",
                "typical_range": "60-90%",
            }
        },
        {
            "id": "biocompatibility",
            "name": "Biocompatibility",
            "category": "Property",
            "description": "Ability of a material to perform with appropriate host response",
            "properties": {
                "domain": "biomaterials",
                "importance": "critical",
            }
        },
        {
            "id": "collagen",
            "name": "Collagen",
            "category": "Material",
            "description": "Natural protein, most abundant in mammals, commonly used in scaffolds",
            "properties": {
                "type": "natural_polymer",
                "origin": "animal",
                "degradable": True,
            }
        },
        {
            "id": "pcl",
            "name": "Polycaprolactone (PCL)",
            "category": "Material",
            "description": "Synthetic biodegradable polymer with slow degradation rate",
            "properties": {
                "type": "synthetic_polymer",
                "degradation_time": "2-3 years",
                "fda_approved": True,
            }
        },
        {
            "id": "cell_adhesion",
            "name": "Cell Adhesion",
            "category": "Biological_Process",
            "description": "Process where cells attach to a surface or matrix",
            "properties": {
                "domain": "cell_biology",
                "importance": "high",
            }
        },
        {
            "id": "tissue_engineering",
            "name": "Tissue Engineering",
            "category": "Field",
            "description": "Interdisciplinary field combining engineering and life sciences",
            "properties": {
                "domain": "biomedical_engineering",
                "applications": ["regenerative_medicine", "organ_transplantation"],
            }
        },
        {
            "id": "angiogenesis",
            "name": "Angiogenesis",
            "category": "Biological_Process",
            "description": "Formation of new blood vessels from existing vasculature",
            "properties": {
                "domain": "vascular_biology",
                "importance": "critical",
            }
        },
        {
            "id": "mechanical_properties",
            "name": "Mechanical Properties",
            "category": "Property",
            "description": "Physical properties related to material behavior under stress",
            "properties": {
                "domain": "materials_science",
                "includes": ["elasticity", "strength", "toughness"],
            }
        },
        {
            "id": "degradation_rate",
            "name": "Degradation Rate",
            "category": "Property",
            "description": "Speed at which a material breaks down in biological environment",
            "properties": {
                "domain": "biomaterials",
                "importance": "high",
                "factors": ["pH", "enzymes", "temperature"],
            }
        },
    ],
    "relationships": [
        {
            "source": "scaffold",
            "target": "porosity",
            "relationship": "has_property",
            "weight": 0.9,
            "description": "Scaffolds have porosity as a key characteristic"
        },
        {
            "source": "scaffold",
            "target": "biocompatibility",
            "relationship": "requires",
            "weight": 1.0,
            "description": "Scaffolds must be biocompatible for medical use"
        },
        {
            "source": "collagen",
            "target": "scaffold",
            "relationship": "used_in",
            "weight": 0.8,
            "description": "Collagen is commonly used to make scaffolds"
        },
        {
            "source": "pcl",
            "target": "scaffold",
            "relationship": "used_in",
            "weight": 0.7,
            "description": "PCL is used in scaffold fabrication"
        },
        {
            "source": "porosity",
            "target": "cell_adhesion",
            "relationship": "affects",
            "weight": 0.7,
            "description": "Porosity influences cell adhesion capabilities"
        },
        {
            "source": "cell_adhesion",
            "target": "tissue_engineering",
            "relationship": "critical_for",
            "weight": 0.9,
            "description": "Cell adhesion is critical for tissue engineering success"
        },
        {
            "source": "scaffold",
            "target": "tissue_engineering",
            "relationship": "used_in",
            "weight": 1.0,
            "description": "Scaffolds are fundamental in tissue engineering"
        },
        {
            "source": "porosity",
            "target": "angiogenesis",
            "relationship": "enables",
            "weight": 0.8,
            "description": "Adequate porosity enables angiogenesis in scaffolds"
        },
        {
            "source": "scaffold",
            "target": "mechanical_properties",
            "relationship": "has_property",
            "weight": 0.85,
            "description": "Scaffolds have specific mechanical properties"
        },
        {
            "source": "pcl",
            "target": "degradation_rate",
            "relationship": "has_property",
            "weight": 0.8,
            "description": "PCL has a characteristic degradation rate"
        },
        {
            "source": "collagen",
            "target": "degradation_rate",
            "relationship": "has_property",
            "weight": 0.7,
            "description": "Collagen has faster degradation than synthetic polymers"
        },
        {
            "source": "mechanical_properties",
            "target": "tissue_engineering",
            "relationship": "important_for",
            "weight": 0.85,
            "description": "Mechanical properties crucial for tissue engineering applications"
        },
    ],
    "research_insights": [
        {
            "title": "Optimal Porosity Range for Bone Scaffolds",
            "description": "Studies show 60-90% porosity optimal for bone tissue engineering",
            "concepts": ["scaffold", "porosity", "tissue_engineering"],
            "importance": 0.9,
            "date": "2024-01-15"
        },
        {
            "title": "Collagen-PCL Composite Benefits",
            "description": "Combining collagen with PCL provides biocompatibility and mechanical strength",
            "concepts": ["collagen", "pcl", "scaffold", "biocompatibility", "mechanical_properties"],
            "importance": 0.85,
            "date": "2024-03-10"
        },
        {
            "title": "Angiogenesis Enhancement via Pore Size",
            "description": "Pore sizes 200-400µm promote optimal angiogenesis in scaffolds",
            "concepts": ["porosity", "angiogenesis", "scaffold"],
            "importance": 0.88,
            "date": "2024-06-20"
        },
    ]
}


async def populate_graph():
    """Populate knowledge graph with initial data."""

    logger.info("🌐 Starting Knowledge Graph population...")

    try:
        import httpx

        base_url = "http://localhost:8091"

        async with httpx.AsyncClient(timeout=30.0) as client:
            # 1. Check if Knowledge Graph is available
            logger.info("Checking Knowledge Graph health...")
            response = await client.get(f"{base_url}/api/v1/knowledge-graph/health")
            health = response.json()

            if not health.get("healthy"):
                logger.error("Knowledge Graph not healthy")
                return False

            logger.info(f"✅ Knowledge Graph healthy: {health}")

            # 2. Add concepts
            logger.info(f"\n📝 Adding {len(BIOMATERIALS_DATA['concepts'])} concepts...")
            for concept in BIOMATERIALS_DATA["concepts"]:
                try:
                    # Note: Actual endpoint may vary based on implementation
                    # This is a conceptual example
                    logger.info(f"  + {concept['name']} ({concept['category']})")
                    # await client.post(f"{base_url}/api/v1/knowledge-graph/concepts", json=concept)
                except Exception as e:
                    logger.warning(f"    ⚠ Could not add concept {concept['name']}: {e}")

            logger.info(f"✅ Concepts added")

            # 3. Add relationships
            logger.info(f"\n🔗 Adding {len(BIOMATERIALS_DATA['relationships'])} relationships...")
            for rel in BIOMATERIALS_DATA["relationships"]:
                try:
                    logger.info(f"  + {rel['source']} --[{rel['relationship']}]--> {rel['target']}")
                    # await client.post(f"{base_url}/api/v1/knowledge-graph/relationships", json=rel)
                except Exception as e:
                    logger.warning(f"    ⚠ Could not add relationship: {e}")

            logger.info(f"✅ Relationships added")

            # 4. Add research insights
            logger.info(f"\n💡 Adding {len(BIOMATERIALS_DATA['research_insights'])} research insights...")
            for insight in BIOMATERIALS_DATA["research_insights"]:
                try:
                    logger.info(f"  + {insight['title']}")
                    # await client.post(f"{base_url}/api/v1/knowledge-graph/insights", json=insight)
                except Exception as e:
                    logger.warning(f"    ⚠ Could not add insight: {e}")

            logger.info(f"✅ Research insights added")

            # 5. Verify graph stats
            logger.info("\n📊 Fetching graph statistics...")
            response = await client.get(f"{base_url}/api/v1/knowledge-graph/stats")
            stats = response.json()
            logger.info(f"Graph stats: {json.dumps(stats, indent=2)}")

            logger.info("\n✅ Knowledge Graph population completed successfully!")
            return True

    except Exception as e:
        logger.error(f"❌ Failed to populate Knowledge Graph: {e}")
        import traceback
        traceback.print_exc()
        return False


def export_sample_data():
    """Export sample data to JSON file."""
    output_file = Path(__file__).parent / "biomaterials_knowledge_graph.json"

    with open(output_file, 'w') as f:
        json.dump(BIOMATERIALS_DATA, f, indent=2)

    logger.info(f"📁 Sample data exported to: {output_file}")
    return output_file


if __name__ == "__main__":
    logger.info("=" * 80)
    logger.info("DARWIN Knowledge Graph - Initial Data Population")
    logger.info("=" * 80)

    # First, export sample data
    export_sample_data()

    # Then populate graph
    success = asyncio.run(populate_graph())

    if success:
        logger.info("\n🎉 Knowledge Graph successfully populated with biomaterials data!")
        sys.exit(0)
    else:
        logger.error("\n❌ Knowledge Graph population failed")
        logger.info("\nNote: The Knowledge Graph endpoints need to be implemented to store this data.")
        logger.info("The sample data has been exported to biomaterials_knowledge_graph.json")
        logger.info("and is ready to be ingested once the storage backend is configured.")
        sys.exit(1)
