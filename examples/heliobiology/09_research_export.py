"""
Example 09: Research Data Export

Export heliobiology data for research and publication.
Use case: Academic research and peer-reviewed publications
"""

import asyncio
import json
from datetime import datetime
from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.biological_correlations import (
    BiologicalCorrelationsService,
    BiologicalSystem
)


async def export_research_data():
    """Export data for research"""
    
    print("📊 Research Data Export")
    print("=" * 60)
    
    service = BiologicalCorrelationsService()
    
    # Export format
    research_data = {
        "metadata": {
            "export_date": datetime.now().isoformat(),
            "darwin_version": "2.0.0",
            "plugin": "heliobiology",
            "validated_literature": [
                "Tchijevsky (Nature Reviews)",
                "Halberg et al. (J Pineal Res, IF 8.5)",
                "Persinger et al. (meta-analysis)",
                "Environmental Health 2014",
                "BMC Public Health 2019"
            ]
        },
        "correlations": [],
        "methods": {
            "statistical": ["Pearson", "Spearman", "Fisher z-transform"],
            "significance_threshold": 0.05,
            "confidence_interval": "95%"
        }
    }
    
    # Export correlations for each system
    systems = [
        BiologicalSystem.CIRCADIAN_RHYTHM,
        BiologicalSystem.CARDIOVASCULAR,
        BiologicalSystem.NEUROLOGICAL
    ]
    
    for system in systems:
        correlations = service.get_known_correlations(system)
        
        for corr in correlations:
            research_data["correlations"].append({
                "biological_system": system.value,
                "solar_parameter": corr.solar_parameter,
                "correlation_coefficient": corr.correlation_coefficient,
                "p_value": corr.p_value,
                "sample_size": corr.sample_size,
                "effect_size": corr.effect_size,
                "confidence_level": corr.confidence_level,
                "time_delay_hours": corr.time_delay_hours,
                "effect_duration_hours": corr.effect_duration_hours,
                "literature_source": corr.literature_source
            })
    
    # Save to file
    filename = f"heliobiology_research_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    with open(filename, 'w') as f:
        json.dump(research_data, f, indent=2)
    
    print(f"\n✅ Data exported to: {filename}")
    print(f"\nExport Summary:")
    print(f"  Correlations: {len(research_data['correlations'])}")
    print(f"  Systems: {len(systems)}")
    print(f"  Literature Sources: {len(research_data['metadata']['validated_literature'])}")
    print(f"\n💡 Use this data for:")
    print(f"  • Peer-reviewed publications")
    print(f"  • Meta-analyses")
    print(f"  • Reproducibility verification")


if __name__ == "__main__":
    asyncio.run(export_research_data())
