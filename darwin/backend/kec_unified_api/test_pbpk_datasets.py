"""
Test PBPK Datasets Integration

Tests loading and querying of public PK datasets
"""

import sys
sys.path.insert(0, '/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api')

from app.plugins.chemistry.services.pbpk.pbpk_datasets import (
    get_pbpk_dataset_manager, PKDataPoint
)

def test_dataset_loading():
    """Test loading of curated datasets"""

    print("=" * 70)
    print("📚 PBPK DATASETS TEST")
    print("=" * 70)

    # Get dataset manager
    manager = get_pbpk_dataset_manager()

    # Get statistics
    stats = manager.get_dataset_statistics()

    print(f"\n📊 Dataset Statistics:")
    print(f"   - Total drugs: {stats['total_drugs']}")
    print(f"   - Literature curated: {stats['literature_curated']}")
    print(f"   - DrugBank entries: {stats['drugbank_entries']}")
    print(f"   - HTTK entries: {stats['httk_entries']}")
    print(f"\n   Completeness:")
    print(f"   - Clearance data: {stats['completeness']['clearance']}")
    print(f"   - Vd data: {stats['completeness']['vd']}")
    print(f"   - fu data: {stats['completeness']['fu']}")

    # List available drugs
    drugs = manager.get_available_drugs()
    print(f"\n💊 Available drugs ({len(drugs)}):")
    for i, drug in enumerate(drugs[:10], 1):
        print(f"   {i}. {drug.title()}")
    if len(drugs) > 10:
        print(f"   ... and {len(drugs) - 10} more")

    print("\n" + "=" * 70)


def test_drug_lookup():
    """Test drug lookup and parameter retrieval"""

    print("\n📖 DRUG LOOKUP TEST")
    print("=" * 70)

    manager = get_pbpk_dataset_manager()

    # Test drugs
    test_drugs = ["aspirin", "caffeine", "ibuprofen", "warfarin", "theophylline"]

    for drug_name in test_drugs:
        print(f"\n🔍 Looking up: {drug_name.title()}")

        drug_data = manager.lookup_drug(drug_name)

        if drug_data:
            print(f"   ✅ Found!")
            print(f"   - SMILES: {drug_data.smiles}")
            print(f"   - MW: {drug_data.molecular_weight:.1f} g/mol")
            print(f"   - LogP: {drug_data.logp:.2f}")
            print(f"   - Clearance: {drug_data.clearance:.1f} L/h")
            print(f"   - Vd: {drug_data.vd:.1f} L")
            print(f"   - fu: {drug_data.fu_plasma:.3f}")
            print(f"   - Half-life: {drug_data.half_life:.1f} hours")
            print(f"   - Bioavailability: {drug_data.bioavailability*100:.0f}%")
            print(f"   - Reference: {drug_data.reference}")
            print(f"   - Confidence: {drug_data.confidence:.2f}")
        else:
            print(f"   ❌ Not found in database")

    print("\n" + "=" * 70)


def test_pk_comparison():
    """Compare predicted vs literature PK parameters"""

    print("\n📊 PK PARAMETER COMPARISON")
    print("=" * 70)

    from app.plugins.chemistry.services.pbpk.pbpk_ml_predictor import get_pbpk_ml_predictor
    from app.plugins.chemistry.services.pbpk.pbpk_simulator import PBPKSimulator, DoseRegimen
    from app.plugins.chemistry.services.pbpk.pbpk_compartments import CompartmentModel

    manager = get_pbpk_dataset_manager()
    ml_predictor = get_pbpk_ml_predictor()

    # Test with caffeine
    drug_name = "caffeine"
    print(f"\n☕ Testing: {drug_name.title()}")

    # Get literature data
    lit_data = manager.lookup_drug(drug_name)
    if not lit_data:
        print(f"   ❌ No literature data available")
        return

    print(f"\n   📚 Literature Values:")
    print(f"   - Clearance: {lit_data.clearance:.2f} L/h")
    print(f"   - Vd: {lit_data.vd:.1f} L")
    print(f"   - fu: {lit_data.fu_plasma:.3f}")
    print(f"   - Half-life: {lit_data.half_life:.1f} h")

    # Predict using ML
    predicted_params = ml_predictor.predict_parameters(lit_data.smiles)

    print(f"\n   🤖 ML Predicted Values:")
    print(f"   - Clearance: {predicted_params.clearance_hepatic + predicted_params.clearance_renal:.2f} L/h")
    print(f"   - fu: {predicted_params.fu_plasma:.3f}")

    # Calculate Vd using predictions
    predicted_vd = ml_predictor.predict_volume_of_distribution(lit_data.smiles, body_weight=70.0)
    print(f"   - Vd: {predicted_vd:.1f} L")

    # Run simulation
    print(f"\n   🔬 Running PBPK Simulation...")
    model = CompartmentModel("full_pbpk", body_weight=70.0)
    simulator = PBPKSimulator(model, predicted_params)

    dose_regimen = DoseRegimen(
        dose=lit_data.dose,
        route=lit_data.route,
        bioavailability=lit_data.bioavailability
    )

    result = simulator.simulate(dose_regimen, duration=24.0)
    pk_sim = result["pk_parameters"]

    print(f"\n   💻 Simulated PK Parameters:")
    print(f"   - Cmax: {pk_sim['cmax']:.3f} mg/L")
    print(f"   - Tmax: {pk_sim['tmax']:.2f} h")
    print(f"   - Half-life: {pk_sim['half_life']:.1f} h")
    print(f"   - Clearance: {pk_sim['clearance']:.2f} L/h")

    print(f"\n   📏 Comparison:")
    if lit_data.cmax:
        error_cmax = abs(pk_sim['cmax'] - lit_data.cmax) / lit_data.cmax * 100
        print(f"   - Cmax error: {error_cmax:.1f}%")

    if lit_data.half_life:
        error_hl = abs(pk_sim['half_life'] - lit_data.half_life) / lit_data.half_life * 100
        print(f"   - Half-life error: {error_hl:.1f}%")

    if lit_data.clearance:
        error_cl = abs(pk_sim['clearance'] - lit_data.clearance) / lit_data.clearance * 100
        print(f"   - Clearance error: {error_cl:.1f}%")

    print("\n" + "=" * 70)


def test_export_import():
    """Test dataset export/import"""

    print("\n💾 EXPORT/IMPORT TEST")
    print("=" * 70)

    manager = get_pbpk_dataset_manager()

    # Export
    export_path = "/tmp/pbpk_datasets_export.json"
    print(f"\n   Exporting to: {export_path}")
    manager.export_to_json(export_path)
    print(f"   ✅ Export complete")

    # Import
    print(f"\n   Importing from: {export_path}")
    manager.import_from_json(export_path)
    print(f"   ✅ Import complete")

    # Verify
    drugs = manager.get_available_drugs()
    print(f"\n   Verified: {len(drugs)} drugs available")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    try:
        test_dataset_loading()
        test_drug_lookup()
        test_pk_comparison()
        test_export_import()

        print("\n\n🎉 ALL DATASET TESTS PASSED!")

    except Exception as e:
        print(f"\n\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
