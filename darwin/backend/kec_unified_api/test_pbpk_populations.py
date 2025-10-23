"""
Test PBPK Virtual Populations

Tests Monte Carlo population simulations with inter-individual variability
"""

import sys
sys.path.insert(0, '/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api')

from app.plugins.chemistry.services.pbpk.pbpk_populations import get_virtual_population
from app.plugins.chemistry.services.pbpk.pbpk_ml_predictor import get_pbpk_ml_predictor
from app.plugins.chemistry.services.pbpk.pbpk_simulator import DoseRegimen

def test_population_generation():
    """Test generation of virtual subjects"""

    print("=" * 70)
    print("👥 VIRTUAL POPULATION GENERATION TEST")
    print("=" * 70)

    # Test different population types
    populations = [
        ("adult_healthy", 100),
        ("elderly", 50),
        ("pediatric", 50),
        ("renal_impairment", 30),
        ("hepatic_impairment", 30)
    ]

    for pop_type, n_subjects in populations:
        print(f"\n🔬 Generating: {pop_type} (N={n_subjects})")

        # Generate population
        population = get_virtual_population(pop_type, n_subjects)
        subjects = population.generate_subjects()

        # Get statistics
        stats = population.get_population_statistics()

        print(f"\n   📊 Population Statistics:")
        print(f"   - N: {stats['n_subjects']}")
        print(f"   - Sex: {stats['sex_distribution']['male']}M / {stats['sex_distribution']['female']}F ({stats['sex_distribution']['male_percent']:.0f}% male)")
        print(f"   - Age: {stats['age']['mean']:.1f} ± {stats['age']['sd']:.1f} years ({stats['age']['min']:.0f}-{stats['age']['max']:.0f})")
        print(f"   - Weight: {stats['weight']['mean']:.1f} ± {stats['weight']['sd']:.1f} kg ({stats['weight']['min']:.0f}-{stats['weight']['max']:.0f})")
        print(f"   - Height: {stats['height']['mean']:.0f} ± {stats['height']['sd']:.0f} cm")
        print(f"   - BMI: {stats['bmi']['mean']:.1f} ± {stats['bmi']['sd']:.1f}")

        # Sample individual
        sample_subject = subjects[0]
        print(f"\n   👤 Sample Individual:")
        print(f"   - Age: {sample_subject.age:.1f} years, {sample_subject.sex}")
        print(f"   - Weight: {sample_subject.weight:.1f} kg, Height: {sample_subject.height:.0f} cm")
        print(f"   - BMI: {sample_subject.bmi:.1f}, BSA: {sample_subject.bsa:.2f} m²")
        print(f"   - Genetics: {sample_subject.genetics}")

    print("\n" + "=" * 70)


def test_population_simulation():
    """Test population PK simulation"""

    print("\n💊 POPULATION PK SIMULATION TEST")
    print("=" * 70)

    # Use aspirin as test drug
    aspirin_smiles = "CC(=O)Oc1ccccc1C(=O)O"

    print(f"\n   Drug: Aspirin")
    print(f"   SMILES: {aspirin_smiles}")

    # Predict parameters
    ml_predictor = get_pbpk_ml_predictor()
    parameters = ml_predictor.predict_parameters(aspirin_smiles)

    # Dose regimen
    dose_regimen = DoseRegimen(
        dose=500,  # mg
        route="oral",
        bioavailability=0.7,
        absorption_rate=1.5
    )

    print(f"   Dose: {dose_regimen.dose} mg {dose_regimen.route}")

    # Generate healthy adult population
    print(f"\n   🔬 Simulating population (N=100)...")
    population = get_virtual_population("adult_healthy", n_subjects=100)

    # Run population simulation
    results = population.run_population_simulation(
        base_parameters=parameters,
        dose_regimen=dose_regimen,
        duration=24.0
    )

    print(f"\n   ✅ Simulation Complete!")
    print(f"\n   📈 Population PK Parameters:")

    for param_name in ["cmax", "tmax", "auc", "clearance", "half_life"]:
        stats = results["pk_statistics"][param_name]
        print(f"\n   {param_name.upper()}:")
        print(f"      Mean ± SD: {stats['mean']:.3f} ± {stats['sd']:.3f}")
        print(f"      CV: {stats['cv']*100:.1f}%")
        print(f"      Median: {stats['median']:.3f}")
        print(f"      Range: {stats['min']:.3f} - {stats['max']:.3f}")
        print(f"      90% CI: {stats['p5']:.3f} - {stats['p95']:.3f}")

    print("\n" + "=" * 70)


def test_special_populations():
    """Compare special populations"""

    print("\n🔬 SPECIAL POPULATIONS COMPARISON")
    print("=" * 70)

    # Use caffeine as test drug
    caffeine_smiles = "CN1C=NC2=C1C(=O)N(C(=O)N2C)C"

    print(f"\n   Drug: Caffeine 200mg oral")

    # Predict parameters
    ml_predictor = get_pbpk_ml_predictor()
    parameters = ml_predictor.predict_parameters(caffeine_smiles)

    dose_regimen = DoseRegimen(
        dose=200,
        route="oral",
        bioavailability=0.99,
        absorption_rate=2.0
    )

    # Test different populations
    pop_types = ["adult_healthy", "elderly", "pediatric", "hepatic_impairment"]

    print(f"\n   Comparing populations:")

    comparison_results = {}

    for pop_type in pop_types:
        print(f"\n   📊 {pop_type.replace('_', ' ').title()}...")

        # Generate and simulate
        population = get_virtual_population(pop_type, n_subjects=50)
        results = population.run_population_simulation(
            base_parameters=parameters,
            dose_regimen=dose_regimen,
            duration=24.0
        )

        comparison_results[pop_type] = results["pk_statistics"]

    # Display comparison table
    print(f"\n\n   📋 Population Comparison Table:")
    print(f"   {'Population':<25} {'Cmax (mg/L)':<15} {'AUC (mg*h/L)':<15} {'t½ (hours)':<15}")
    print(f"   {'-'*70}")

    for pop_type, stats in comparison_results.items():
        cmax = stats["cmax"]["mean"]
        auc = stats["auc"]["mean"]
        t_half = stats["half_life"]["mean"]

        print(f"   {pop_type.replace('_', ' ').title():<25} {cmax:<15.2f} {auc:<15.1f} {t_half:<15.2f}")

    # Calculate fold-changes relative to healthy adults
    baseline = comparison_results["adult_healthy"]

    print(f"\n\n   📊 Fold-Change vs Healthy Adults:")
    print(f"   {'Population':<25} {'Cmax':<10} {'AUC':<10} {'t½':<10}")
    print(f"   {'-'*55}")

    for pop_type, stats in comparison_results.items():
        if pop_type == "adult_healthy":
            continue

        cmax_fold = stats["cmax"]["mean"] / baseline["cmax"]["mean"]
        auc_fold = stats["auc"]["mean"] / baseline["auc"]["mean"]
        hl_fold = stats["half_life"]["mean"] / baseline["half_life"]["mean"]

        print(f"   {pop_type.replace('_', ' ').title():<25} {cmax_fold:<10.2f}x {auc_fold:<10.2f}x {hl_fold:<10.2f}x")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    try:
        test_population_generation()
        test_population_simulation()
        test_special_populations()

        print("\n\n🎉 ALL POPULATION TESTS PASSED!")

    except Exception as e:
        print(f"\n\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
