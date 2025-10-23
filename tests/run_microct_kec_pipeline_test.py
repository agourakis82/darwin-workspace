"""
Standalone test runner para pipeline MicroCT → KEC 2.0
(Sem pytest devido a conflito com langsmith)
"""

import sys
import logging
from pathlib import Path
import numpy as np

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "darwin/backend/kec_unified_api"))

from app.services.microct_processor import MicroCTProcessor
from app.services.kec_algorithms_v2 import KEC2Algorithms
import networkx as nx

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)


def run_e2e_test():
    """Teste E2E completo: MicroCT → Grafo → KEC → Validação"""
    
    logger.info("\n" + "="*80)
    logger.info("TESTE E2E: Pipeline Completo MicroCT → KEC 2.0")
    logger.info("="*80)
    
    # ===== STEP 1: Gerar scaffold sint ético =====
    logger.info("\n[1/5] Gerando scaffold sintético...")
    processor = MicroCTProcessor(voxel_size_um=10.0)
    
    np.random.seed(42)
    scaffold_image = processor.generate_synthetic_scaffold(
        size=(60, 60, 60),  # Menor para velocidade (ainda representativo)
        porosity=0.7,
        structure_type="blobs"
    )
    
    porosity = np.sum(scaffold_image) / scaffold_image.size
    logger.info(f"✓ Scaffold gerado: ε={porosity:.3f}")
    
    # ===== STEP 2: Processar imagem =====
    logger.info("\n[2/5] Processando imagem MicroCT...")
    microct_data = processor.process_image(
        scaffold_image,
        filter_sigma=0.5,
        threshold_method="otsu"
    )
    
    logger.info(f"✓ Imagem processada: ε={microct_data.porosity:.3f}")
    
    # ===== STEP 3: Extrair rede de poros =====
    logger.info("\n[3/5] Extraindo grafo de poros...")
    pore_network = processor.extract_pore_network(microct_data, r_max=4)
    
    logger.info(f"✓ Grafo extraído: {pore_network.n_pores} poros, "
               f"{pore_network.n_throats} gargantas, ⟨k⟩={pore_network.connectivity:.2f}")
    
    # ===== STEP 4: Calcular métricas KEC 2.0 =====
    logger.info("\n[4/5] Calculando métricas KEC 2.0...")
    
    graph = pore_network.graph
    
    # 4.1 Entropia Espectral
    H_spectral = KEC2Algorithms.calculate_spectral_entropy(graph)
    logger.info(f"  H_espectral = {H_spectral:.3f} bits")
    
    # 4.2 Curvatura de Forman
    forman = KEC2Algorithms.calculate_forman_curvature(graph)
    logger.info(f"  Forman: mean={forman['mean_forman']:.2f}, "
               f"neg%={forman['negative_fraction']*100:.1f}%")
    
    # 4.3 Small-Worldness
    sw = KEC2Algorithms.calculate_small_worldness(graph)
    logger.info(f"  Small-worldness: σ={sw['sigma']:.2f}, ϕ={sw['swp_phi']:.2f}")
    logger.info(f"  Coherence quality: {sw['coherence_quality']}")
    
    # 4.4 Diâmetro de Percolação
    d_perc = KEC2Algorithms.calculate_percolation_diameter(
        graph, 
        pore_network.throat_diameters
    )
    logger.info(f"  d_perc = {d_perc:.1f} μm")
    
    # 4.5 Ollivier-Ricci (opcional)
    try:
        ricci = KEC2Algorithms.calculate_ollivier_ricci_curvature(graph, sample_fraction=0.2)
        logger.info(f"  Ollivier-Ricci: mean={ricci['mean_ricci']:.3f}")
    except Exception as e:
        logger.warning(f"  Ollivier-Ricci não calculado: {e}")
        ricci = {"mean_ricci": 0.0}
    
    logger.info("✓ Métricas KEC calculadas")
    
    # ===== STEP 5: Validar contra literatura =====
    logger.info("\n[5/5] Validando contra literatura (Paper KEC 2.0)...")
    
    validations = []
    
    # Validação 1: Entropia Espectral
    h_valid = H_spectral > 0.5
    validations.append(("H_espectral > 0.5 bits", h_valid))
    logger.info(f"  {'✓' if h_valid else '✗'} H_espectral = {H_spectral:.3f} bits "
               f"{'(PASS)' if h_valid else '(FAIL)'}")
    
    # Validação 2: Small-Worldness
    sigma_valid = sw['sigma'] > 1.0
    validations.append(("σ > 1.0 (small-world)", sigma_valid))
    logger.info(f"  {'✓' if sigma_valid else '✗'} σ = {sw['sigma']:.2f} "
               f"{'(PASS)' if sigma_valid else '(FAIL)'}")
    
    # Validação 3: Small-World Propensity
    phi_valid = sw['swp_phi'] > 0.3
    validations.append(("ϕ > 0.3", phi_valid))
    logger.info(f"  {'✓' if phi_valid else '✗'} ϕ = {sw['swp_phi']:.2f} "
               f"{'(PASS)' if phi_valid else '(FAIL)'}")
    
    # Validação 4: Curvatura de Forman
    forman_valid = forman['negative_fraction'] < 0.25
    validations.append(("Forman neg% < 25%", forman_valid))
    logger.info(f"  {'✓' if forman_valid else '✗'} Forman neg% = "
               f"{forman['negative_fraction']*100:.1f}% "
               f"{'(PASS)' if forman_valid else '(FAIL)'}")
    
    # Validação 5: Conectividade
    connected = nx.is_connected(graph)
    validations.append(("Grafo conectado", connected))
    logger.info(f"  {'✓' if connected else '✗'} Grafo conectado "
               f"{'(PASS)' if connected else '(FAIL)'}")
    
    # Validação 6: Diâmetro de percolação
    perc_valid = d_perc > 0
    validations.append(("d_perc > 0", perc_valid))
    logger.info(f"  {'✓' if perc_valid else '✗'} d_perc = {d_perc:.1f} μm "
               f"{'(PASS)' if perc_valid else '(FAIL)'}")
    
    # ===== RESULTADO FINAL =====
    passed = sum(1 for _, v in validations if v)
    total = len(validations)
    pass_rate = (passed / total) * 100
    
    logger.info("\n" + "="*80)
    logger.info(f"RESULTADO: {passed}/{total} validações passaram ({pass_rate:.1f}%)")
    logger.info("="*80)
    
    # Sumário das métricas
    logger.info("\nSUMÁRIO DAS MÉTRICAS KEC 2.0:")
    logger.info(f"  H_espectral: {H_spectral:.3f} bits")
    logger.info(f"  σ (small-worldness): {sw['sigma']:.2f}")
    logger.info(f"  ϕ (SWP): {sw['swp_phi']:.2f}")
    logger.info(f"  Forman mean: {forman['mean_forman']:.2f}")
    logger.info(f"  Forman neg%: {forman['negative_fraction']*100:.1f}%")
    logger.info(f"  d_perc: {d_perc:.1f} μm")
    logger.info(f"  Conectividade: ⟨k⟩={pore_network.connectivity:.2f}")
    logger.info(f"  Clustering: {sw['clustering']:.3f}")
    logger.info(f"  Path length: {sw['path_length']:.2f}")
    
    if passed >= 5:
        logger.info("\n✓✓✓ PIPELINE E2E VALIDADO COM SUCESSO ✓✓✓\n")
        return 0
    else:
        logger.error(f"\n✗✗✗ PIPELINE FALHOU: apenas {passed}/{total} validações passaram ✗✗✗\n")
        return 1


if __name__ == "__main__":
    exit_code = run_e2e_test()
    sys.exit(exit_code)

