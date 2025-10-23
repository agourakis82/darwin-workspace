"""
Teste End-to-End Completo - Pipeline Mestrado
=============================================

Testa pipeline completo com dados sintéticos realistas:
1. Geração de scaffold MicroCT realista
2. Pipeline MicroCT (segmentação, morfometria)
3. Reconstrução 3D
4. Análise mecânica
5. Biocompatibilidade
6. Validação de todos os outputs

Autor: Dr. Demetrios Chiuratto Agourakis
Data: Outubro 2025
"""

import logging
import numpy as np
from pathlib import Path
import json
import time
from typing import Dict, Any

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import pipeline modules
from app.plugins.biomaterials.services.mestrado_microct_pipeline import MicroCTPipeline
from app.plugins.biomaterials.services.reconstruction_3d import Reconstruction3D
from app.plugins.biomaterials.services.mechanical_analyzer import MechanicalAnalyzer
from app.plugins.biomaterials.services.biocompatibility_scorer import BiocompatibilityScorer

try:
    from skimage import io
    HAS_SKIMAGE = True
except ImportError:
    HAS_SKIMAGE = False
    logger.warning("scikit-image não disponível")


def generate_realistic_scaffold(
    size: int = 200,
    porosity: float = 0.65,
    pore_size: int = 40,
    output_path: Path = None
) -> np.ndarray:
    """
    Gera scaffold 3D realista com poros esféricos
    
    Args:
        size: Tamanho do volume (voxels)
        porosity: Porosidade target (0-1)
        pore_size: Diâmetro médio dos poros (voxels)
        output_path: Caminho para salvar TIFF (opcional)
    
    Returns:
        volume_3d: Array 3D (True = sólido, False = poro)
    """
    logger.info(f"Gerando scaffold realista ({size}³ voxels, φ={porosity:.0%})...")
    
    # Inicializar volume sólido
    volume = np.ones((size, size, size), dtype=bool)
    
    # Parâmetros de geração
    n_pores_target = int((size ** 3) * porosity / (4/3 * np.pi * (pore_size/2)**3))
    
    # Adicionar poros esféricos aleatórios
    np.random.seed(42)
    
    for i in range(n_pores_target):
        # Centro do poro
        cx = np.random.randint(0, size)
        cy = np.random.randint(0, size)
        cz = np.random.randint(0, size)
        
        # Raio variável (gaussiano)
        radius = max(5, int(np.random.normal(pore_size/2, pore_size/6)))
        
        # Criar esfera
        x, y, z = np.ogrid[:size, :size, :size]
        mask = ((x - cx)**2 + (y - cy)**2 + (z - cz)**2) <= radius**2
        volume[mask] = False
    
    actual_porosity = 1 - volume.mean()
    logger.info(f"  Porosidade gerada: {actual_porosity:.1%}")
    logger.info(f"  Volume shape: {volume.shape}")
    
    # Salvar como TIFF (se solicitado)
    if output_path and HAS_SKIMAGE:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Converter para uint8 (0=poro, 255=sólido)
        volume_uint8 = (volume * 255).astype(np.uint8)
        io.imsave(output_path, volume_uint8)
        logger.info(f"  TIFF salvo: {output_path}")
    
    return volume


def test_pipeline_complete():
    """
    Teste end-to-end completo do pipeline
    """
    start_time = time.time()
    
    logger.info("="*70)
    logger.info("🚀 TESTE END-TO-END COMPLETO - PIPELINE MESTRADO")
    logger.info("="*70)
    
    # Output directory
    output_dir = Path("./test_mestrado_complete")
    output_dir.mkdir(exist_ok=True)
    
    results = {
        "test_id": "mestrado_pipeline_e2e_001",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "tests": {}
    }
    
    # ========== TESTE 1: GERAÇÃO DE SCAFFOLD ==========
    logger.info("\n📐 TESTE 1: Geração de Scaffold Realista")
    logger.info("-" * 70)
    
    try:
        tiff_path = output_dir / "scaffold_synthetic.tif"
        volume = generate_realistic_scaffold(
            size=150,  # Menor para velocidade
            porosity=0.65,
            pore_size=30,
            output_path=tiff_path
        )
        
        results["tests"]["scaffold_generation"] = {
            "status": "PASSED",
            "shape": list(volume.shape),
            "porosity": float(1 - volume.mean()),
            "file": str(tiff_path)
        }
        
        logger.info("✅ TESTE 1 PASSOU")
        
    except Exception as e:
        logger.error(f"❌ TESTE 1 FALHOU: {e}", exc_info=True)
        results["tests"]["scaffold_generation"] = {"status": "FAILED", "error": str(e)}
        return results
    
    # ========== TESTE 2: PIPELINE MicroCT ==========
    logger.info("\n🔬 TESTE 2: Pipeline MicroCT (Segmentação + Morfometria)")
    logger.info("-" * 70)
    
    try:
        pipeline = MicroCTPipeline(voxel_size_um=10.0)
        
        microct_results = pipeline.process_sample(
            file_path=tiff_path,
            sample_id="test_scaffold_e2e",
            material_name="PCL",
            preprocess_method="median",
            segment_method="otsu",
            output_dir=output_dir
        )
        
        # Validações
        morphometry = microct_results['morphometry']
        assert 0 < morphometry['porosity'] < 1, "Porosity out of range"
        assert morphometry['n_pores'] > 0, "No pores detected"
        assert morphometry['mean_pore_diameter_um'] > 0, "Invalid pore diameter"
        
        results["tests"]["microct_pipeline"] = {
            "status": "PASSED",
            "porosity": morphometry['porosity'],
            "n_pores": morphometry['n_pores'],
            "mean_pore_diameter_um": morphometry['mean_pore_diameter_um'],
            "interconnectivity": morphometry['interconnectivity']
        }
        
        logger.info(f"  Porosidade: {morphometry['porosity']:.1%}")
        logger.info(f"  Poros detectados: {morphometry['n_pores']}")
        logger.info(f"  Diâmetro médio: {morphometry['mean_pore_diameter_um']:.1f} μm")
        logger.info("✅ TESTE 2 PASSOU")
        
    except Exception as e:
        logger.error(f"❌ TESTE 2 FALHOU: {e}", exc_info=True)
        results["tests"]["microct_pipeline"] = {"status": "FAILED", "error": str(e)}
        return results
    
    # ========== TESTE 3: RECONSTRUÇÃO 3D ==========
    logger.info("\n📊 TESTE 3: Reconstrução 3D")
    logger.info("-" * 70)
    
    try:
        reconstructor = Reconstruction3D(voxel_size_um=10.0)
        
        # Get binary volume from pipeline
        # (Re-load or use cached result)
        image_3d = io.imread(str(tiff_path))
        binary = image_3d > 128  # Threshold
        
        mesh = reconstructor.generate_mesh(binary, level=0.5, step_size=2)
        
        # Export
        reconstructor.export_stl(mesh, output_dir / "scaffold_e2e.stl")
        reconstructor.export_obj(mesh, output_dir / "scaffold_e2e.obj")
        
        # Validações
        assert mesh.n_vertices > 100, "Too few vertices"
        assert mesh.n_faces > 100, "Too few faces"
        assert mesh.surface_area_mm2 > 0, "Invalid surface area"
        
        results["tests"]["reconstruction_3d"] = {
            "status": "PASSED",
            "n_vertices": mesh.n_vertices,
            "n_faces": mesh.n_faces,
            "surface_area_mm2": mesh.surface_area_mm2,
            "stl_file": str(output_dir / "scaffold_e2e.stl"),
            "obj_file": str(output_dir / "scaffold_e2e.obj")
        }
        
        logger.info(f"  Vertices: {mesh.n_vertices:,}")
        logger.info(f"  Faces: {mesh.n_faces:,}")
        logger.info(f"  Área superficial: {mesh.surface_area_mm2:.2f} mm²")
        logger.info("✅ TESTE 3 PASSOU")
        
    except Exception as e:
        logger.error(f"❌ TESTE 3 FALHOU: {e}", exc_info=True)
        results["tests"]["reconstruction_3d"] = {"status": "FAILED", "error": str(e)}
    
    # ========== TESTE 4: ANÁLISE MECÂNICA ==========
    logger.info("\n⚙️  TESTE 4: Análise Mecânica")
    logger.info("-" * 70)
    
    try:
        analyzer = MechanicalAnalyzer()
        
        mechanical_results = analyzer.analyze_scaffold_mechanics(
            porosity=morphometry['porosity'],
            binary_volume=binary,
            material_name="PCL",
            anisotropy_index=morphometry['anisotropy_index'],
            voxel_size_um=10.0,
            output_dir=output_dir,
            sample_id="scaffold_e2e"
        )
        
        # Validações
        assert mechanical_results['mechanics']['youngs_modulus_mpa'] > 0, "Invalid Young's modulus"
        assert 0 < mechanical_results['mechanics']['poissons_ratio'] < 0.5, "Invalid Poisson's ratio"
        
        results["tests"]["mechanical_analysis"] = {
            "status": "PASSED",
            "youngs_modulus_mpa": mechanical_results['mechanics']['youngs_modulus_mpa'],
            "yield_strength_mpa": mechanical_results['mechanics']['yield_strength_mpa'],
            "anisotropy_ratio": mechanical_results['mechanics']['anisotropy_ratio']
        }
        
        logger.info(f"  Young's modulus: {mechanical_results['mechanics']['youngs_modulus_mpa']:.1f} MPa")
        logger.info(f"  Yield strength: {mechanical_results['mechanics']['yield_strength_mpa']:.1f} MPa")
        logger.info("✅ TESTE 4 PASSOU")
        
    except Exception as e:
        logger.error(f"❌ TESTE 4 FALHOU: {e}", exc_info=True)
        results["tests"]["mechanical_analysis"] = {"status": "FAILED", "error": str(e)}
    
    # ========== TESTE 5: BIOCOMPATIBILIDADE ==========
    logger.info("\n🧬 TESTE 5: Biocompatibilidade")
    logger.info("-" * 70)
    
    try:
        scorer = BiocompatibilityScorer()
        
        # Predizer viabilidade celular
        viability = scorer.predict_cell_viability(
            porosity=morphometry['porosity'],
            pore_size_um=morphometry['mean_pore_diameter_um'],
            surface_area_mm2=morphometry['surface_area_mm2'],
            material="PCL"
        )
        
        # Assess cytotoxicity
        cytotoxicity = scorer.assess_cytotoxicity(
            cell_viability_percent=viability,
            cell_line="L929"
        )
        
        # Simulate degradation
        time_days = [0, 7, 14, 28, 56, 84, 112]
        mass_loss = [0, 2, 5, 10, 20, 32, 45]
        degradation = scorer.analyze_degradation(time_days, mass_loss)
        
        # Overall report
        report = scorer.generate_biocompatibility_report(
            sample_id="scaffold_e2e",
            material="PCL",
            cytotoxicity=cytotoxicity,
            degradation=degradation,
            in_vivo=None
        )
        
        scorer.export_report(report, output_dir)
        
        # Validações
        assert 0 <= report.overall_score <= 100, "Invalid overall score"
        assert report.regulatory_approval in ["approved", "conditional", "rejected"], "Invalid approval status"
        
        results["tests"]["biocompatibility"] = {
            "status": "PASSED",
            "cell_viability_percent": viability,
            "biocompatible": cytotoxicity.biocompatible,
            "overall_score": report.overall_score,
            "regulatory_approval": report.regulatory_approval
        }
        
        logger.info(f"  Viabilidade celular: {viability:.1f}%")
        logger.info(f"  Biocompatível: {cytotoxicity.biocompatible}")
        logger.info(f"  Score geral: {report.overall_score:.1f}/100")
        logger.info(f"  Aprovação: {report.regulatory_approval}")
        logger.info("✅ TESTE 5 PASSOU")
        
    except Exception as e:
        logger.error(f"❌ TESTE 5 FALHOU: {e}", exc_info=True)
        results["tests"]["biocompatibility"] = {"status": "FAILED", "error": str(e)}
    
    # ========== SUMÁRIO FINAL ==========
    elapsed_time = time.time() - start_time
    results["elapsed_time_seconds"] = elapsed_time
    
    passed = sum(1 for t in results["tests"].values() if t.get("status") == "PASSED")
    total = len(results["tests"])
    success_rate = (passed / total * 100) if total > 0 else 0
    
    results["summary"] = {
        "total_tests": total,
        "passed": passed,
        "failed": total - passed,
        "success_rate_percent": success_rate
    }
    
    # Salvar resultados (converter numpy types para Python native)
    def convert_numpy(obj):
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, dict):
            return {k: convert_numpy(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert_numpy(i) for i in obj]
        return obj
    
    results_file = output_dir / "test_results_complete.json"
    with open(results_file, 'w') as f:
        json.dump(convert_numpy(results), f, indent=2)
    
    # Print sumário
    logger.info("\n" + "="*70)
    logger.info("📊 SUMÁRIO FINAL - TESTE END-TO-END")
    logger.info("="*70)
    logger.info(f"Tempo total: {elapsed_time:.1f}s")
    logger.info(f"Testes executados: {total}")
    logger.info(f"Testes aprovados: {passed}")
    logger.info(f"Testes falhados: {total - passed}")
    logger.info(f"Taxa de sucesso: {success_rate:.1f}%")
    logger.info("")
    
    for test_name, test_result in results["tests"].items():
        status = test_result.get("status", "UNKNOWN")
        icon = "✅" if status == "PASSED" else "❌"
        logger.info(f"  {icon} {test_name.replace('_', ' ').title()}: {status}")
    
    logger.info("")
    logger.info(f"📁 Resultados salvos em: {output_dir}")
    logger.info(f"📄 Relatório JSON: {results_file}")
    logger.info("="*70)
    
    if success_rate == 100:
        logger.info("🎉 TODOS OS TESTES PASSARAM! Pipeline 100% funcional!")
    elif success_rate >= 80:
        logger.info("✅ Pipeline majoritariamente funcional com alguns warnings")
    else:
        logger.info("⚠️  Pipeline necessita correções")
    
    return results


def main():
    """Entry point"""
    try:
        results = test_pipeline_complete()
        
        # Exit code
        success_rate = results["summary"]["success_rate_percent"]
        exit_code = 0 if success_rate == 100 else 1
        
        return exit_code
        
    except Exception as e:
        logger.error(f"ERRO CRÍTICO: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    exit(main())

