import numpy as np
import pytest

import app.plugins.chemistry.services.pbpk.pbpk_datasets as datasets_module
import app.plugins.chemistry.services.pbpk.pbpk_ml_predictor as predictor_module
from app.plugins.chemistry.services.pbpk.pbpk_compartments import CompartmentModel
from app.plugins.chemistry.services.pbpk.pbpk_datasets import (
    PBPKDatasetManager,
    get_pbpk_dataset_manager,
)
from app.plugins.chemistry.services.pbpk.pbpk_ml_predictor import PBPKMLPredictor
from app.plugins.chemistry.services.pbpk.pbpk_microct_adapter import (
    apply_scaffold_recommendations,
    compute_diffusion_clearance_scaling,
    derive_partition_coefficients,
    estimate_permeability,
    update_pbpk_parameters_from_microct,
)
from app.plugins.chemistry.services.pbpk.pbpk_simulator import (
    DoseRegimen,
    PBPKParameters,
    PBPKSimulator,
    get_pbpk_simulator,
)


def test_pbpk_dataset_manager_lookup_and_statistics(tmp_path):
    manager = PBPKDatasetManager(cache_dir=str(tmp_path))

    aspirin = manager.lookup_drug("aspirin")
    assert aspirin is not None
    assert aspirin.drug_name.lower() == "aspirin"

    available = manager.get_available_drugs()
    assert "aspirin" in [drug.lower() for drug in available]

    stats = manager.get_dataset_statistics()
    assert stats["total_drugs"] >= 1

    export_path = tmp_path / "datasets.json"
    manager.export_to_json(str(export_path))
    assert export_path.exists()

    reloaded = PBPKDatasetManager(cache_dir=str(tmp_path / "reload"))
    reloaded.import_from_json(str(export_path))
    assert reloaded.lookup_drug("aspirin") is not None


def test_pbpk_simulator_runs_minimal_model():
    model = CompartmentModel(model_type="minimal_pbpk", body_weight=70.0)
    params = PBPKParameters(
        molecular_weight=180.0,
        logp=1.0,
        clearance_hepatic=15.0,
        clearance_renal=3.0,
        partition_coefficients={"liver": 2.0, "kidney": 1.5},
    )
    simulator = PBPKSimulator(model, params)

    regimen = DoseRegimen(dose=500.0, route="oral", bioavailability=0.7, absorption_rate=1.2)
    time_points = np.linspace(0, 2, 40)
    results = simulator.simulate(regimen, duration=2.0, time_points=time_points)

    assert "plasma_concentration" in results
    pk = results["pk_parameters"]
    assert pk["cmax"] >= 0
    assert pk["auc"] >= 0


def test_pbpk_simulator_iv_infusion_two_compartment():
    model = CompartmentModel(model_type="two_compartment", body_weight=70.0)
    params = PBPKParameters(
        molecular_weight=300.0,
        logp=2.0,
        clearance_hepatic=5.0,
        clearance_renal=2.0,
    )
    simulator = PBPKSimulator(model, params)

    regimen = DoseRegimen(
        dose=100.0,
        route="iv",
        infusion_duration=1.0,
        interval=6.0,
        n_doses=2,
    )
    time_points = np.linspace(0, 12, 60)
    results = simulator.simulate(regimen, duration=12.0, time_points=time_points)

    plasma = np.array(results["plasma_concentration"])
    assert plasma.max() > 0
    assert results["pk_parameters"]["tmax"] <= 12.0


def test_pbpk_simulator_dermal_route_fallback():
    model = CompartmentModel(model_type="minimal_pbpk", body_weight=70.0)
    params = PBPKParameters(
        molecular_weight=250.0,
        logp=3.0,
        clearance_hepatic=4.0,
        clearance_renal=1.0,
    )
    simulator = PBPKSimulator(model, params)

    regimen = DoseRegimen(
        dose=50.0,
        route="dermal",
        bioavailability=0.4,
        interval=8.0,
        n_doses=3,
    )
    time_points = np.linspace(0, 24, 48)
    results = simulator.simulate(regimen, duration=24.0, time_points=time_points)

    plasma = np.array(results["plasma_concentration"])
    assert np.isfinite(plasma).all()
    assert results["pk_parameters"]["auc"] > 0


def test_get_pbpk_dataset_manager_singleton(monkeypatch):
    monkeypatch.setattr(datasets_module, "_pbpk_dataset_manager", None, raising=False)
    first = get_pbpk_dataset_manager()
    second = get_pbpk_dataset_manager()
    assert first is second


def test_pbpk_ml_predictor_basic_parameters():
    if not predictor_module.RDKIT_AVAILABLE:
        pytest.skip("RDKit not available")
    predictor = PBPKMLPredictor()
    params = predictor.predict_parameters("CC(=O)Oc1ccccc1C(=O)O")  # Aspirin
    assert params.molecular_weight > 150
    assert params.logp != 0
    assert params.partition_coefficients
    assert "liver" in params.partition_coefficients


def test_pbpk_microct_adapter_updates_parameters():
    base_params = PBPKParameters(
        molecular_weight=200.0,
        logp=2.0,
        clearance_hepatic=10.0,
        clearance_renal=5.0,
        permeability=1.5,
        partition_coefficients={"liver": 2.0},
    )
    analysis = {
        "porosity": 0.6,
        "mean_tortuosity": 1.4,
        "effective_diffusivity": {"x": 0.2, "y": 0.25, "z": 0.3},
        "summary": {"surface_area_density": 0.015},
    }

    permeability = estimate_permeability(analysis, base_permeability=base_params.permeability)
    assert pytest.approx(permeability) == base_params.permeability * (0.6**2) / 1.4

    partition = derive_partition_coefficients(analysis, base_partition={"liver": 2.0})
    assert "scaffold" in partition
    assert partition["scaffold"] > 0

    scaled_params, metadata = update_pbpk_parameters_from_microct(base_params, analysis)
    assert pytest.approx(metadata["permeability"]) == permeability
    assert scaled_params.permeability == pytest.approx(permeability)
    scaling = compute_diffusion_clearance_scaling(analysis)
    assert scaled_params.clearance_hepatic == pytest.approx(base_params.clearance_hepatic * scaling["hepatic"])
    assert scaled_params.partition_coefficients["scaffold"] == partition["scaffold"]


def test_pbpk_dataset_manager_scaffold_registry(tmp_path, monkeypatch):
    cache_dir = tmp_path / "cache"
    manager = PBPKDatasetManager(cache_dir=str(cache_dir))
    recommendations = {"permeability_scale": 0.2}
    manager.register_scaffold_profile("scaffold-1", recommendations, {"note": "test"})

    reloaded = PBPKDatasetManager(cache_dir=str(cache_dir))
    profile = reloaded.get_scaffold_profile("scaffold-1")
    assert profile["recommendations"]["permeability_scale"] == pytest.approx(0.2)


def test_pbpk_parameters_validation_rejects_negative_values():
    with pytest.raises(ValueError):
        PBPKParameters(
            molecular_weight=-180.0,
            logp=1.0,
        )

    with pytest.raises(ValueError):
        PBPKParameters(
            molecular_weight=180.0,
            logp=1.0,
            clearance_hepatic=-1.0,
        )


def test_pbpk_simulator_mass_conservation_without_clearance():
    model = CompartmentModel(model_type="minimal_pbpk", body_weight=70.0)
    params = PBPKParameters(
        molecular_weight=200.0,
        logp=1.0,
        clearance_hepatic=0.0,
        clearance_renal=0.0,
    )
    simulator = PBPKSimulator(model, params)

    regimen = DoseRegimen(
        dose=100.0,
        route="iv",
        infusion_duration=0.25,
        n_doses=1,
    )
    results = simulator.simulate(regimen, duration=4.0, time_points=np.linspace(0, 4, 80))
    total_amounts = np.zeros(len(results["time"]))
    for name, amount_series in results["amounts"].items():
        total_amounts += np.array(amount_series)
    assert total_amounts[-1] == pytest.approx(regimen.dose, rel=1e-2)


def test_pbpk_simulator_detects_invalid_solution(monkeypatch):
    model = CompartmentModel(model_type="two_compartment", body_weight=70.0)
    params = PBPKParameters(
        molecular_weight=150.0,
        logp=1.0,
        clearance_hepatic=0.0,
        clearance_renal=0.0,
    )

    class FaultySimulator(PBPKSimulator):
        def _ode_system(self, t, y, dose_rate_func):
            return -np.ones_like(y) * 1e6

    simulator = FaultySimulator(model, params)
    regimen = DoseRegimen(dose=10.0, route="iv", infusion_duration=0.1)
    with pytest.raises(ValueError):
        simulator.simulate(regimen, duration=0.5, time_points=np.linspace(0, 0.5, 20))


@pytest.mark.parametrize(
    "drug_name",
    [
        "aspirin",
        "acetaminophen",
    ],
)
def test_pbpk_benchmark_against_literature_ranges(tmp_path, drug_name):
    manager = PBPKDatasetManager(cache_dir=str(tmp_path))
    datapoint = manager.lookup_drug(drug_name)
    assert datapoint is not None

    params = PBPKParameters(
        molecular_weight=datapoint.molecular_weight or 200.0,
        logp=datapoint.logp or 1.0,
        fu_plasma=datapoint.fu_plasma or 0.5,
        clearance_hepatic=datapoint.clearance_hepatic or 0.0,
        clearance_renal=datapoint.clearance_renal or 0.0,
        partition_coefficients={"liver": 2.0, "kidney": 1.5, "rest": 1.0},
    )

    model = CompartmentModel(model_type="minimal_pbpk", body_weight=70.0)
    simulator = PBPKSimulator(model, params)

    regimen = DoseRegimen(
        dose=datapoint.dose or 500.0,
        route=datapoint.route or "oral",
        bioavailability=datapoint.bioavailability or 0.7,
        absorption_rate=1.0,
    )
    results = simulator.simulate(regimen, duration=8.0, time_points=np.linspace(0, 8, 160))
    pk = results["pk_parameters"]

    if datapoint.cmax:
        assert pk["cmax"] > 0
        assert datapoint.cmax / 10 <= pk["cmax"] <= datapoint.cmax * 10
    if datapoint.auc:
        assert pk["auc"] > 0
        assert datapoint.auc / 10 <= pk["auc"] <= datapoint.auc * 10


def test_get_pbpk_simulator_applies_scaffold_profile(tmp_path, monkeypatch):
    cache_dir = tmp_path / "cache"
    manager = PBPKDatasetManager(cache_dir=str(cache_dir))
    manager.register_scaffold_profile(
        "scaffold-123",
        {
            "permeability_scale": 2.5,
            "partition_coefficients": {"scaffold": 3.0},
            "clearance_scaling": {"hepatic": 0.5, "renal": 0.5},
        },
    )

    monkeypatch.setattr(
        "app.plugins.chemistry.services.pbpk.pbpk_simulator.get_pbpk_dataset_manager",
        lambda: manager,
        raising=False,
    )

    base_params = PBPKParameters(
        molecular_weight=200.0,
        logp=2.0,
        clearance_hepatic=10.0,
        clearance_renal=4.0,
        partition_coefficients={"liver": 2.0},
        permeability=1.0,
    )

    simulator = get_pbpk_simulator(parameters=base_params, scaffold_id="scaffold-123")
    applied = simulator.params
    assert applied.permeability == pytest.approx(2.5)
    assert applied.partition_coefficients["scaffold"] == pytest.approx(3.0)
    assert applied.clearance_hepatic == pytest.approx(5.0)
