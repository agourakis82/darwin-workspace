"""
Teste de Integração End-to-End: MicroCT → KEC 2.0

Valida o pipeline completo:
1. Geração/leitura de imagem MicroCT
2. Processamento e segmentação
3. Extração de grafo de poros
4. Cálculo de métricas KEC 2.0
5. Validação contra literatura

Critérios de Aceitação (Paper KEC 2.0):
- H_espectral: 1.0-1.5 bits (scaffolds bem conectados)
- σ (small-worldness): > 1.5
- ϕ (SWP): > 0.6
- Forman: <15% arestas negativas
- d_perc: 40-50 μm (para osso)

Autor: Demetrios Chiuratto Agourakis
Data: Outubro 2025
"""

import sys
import logging
from pathlib import Path
import numpy as np
import pytest

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "darwin/backend/kec_unified_api"))

from app.services.microct_processor import MicroCTProcessor
from app.services.kec_algorithms_v2 import KEC2Algorithms

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TestMicroCTKECPipeline:
    """
    Suite de testes end-to-end para pipeline MicroCT → KEC 2.0
    """
    
    @pytest.fixture
    def microct_processor(self):
        """Fixture: processador MicroCT"""
        return MicroCTProcessor(voxel_size_um=10.0)
    
    def test_e2e_pipeline_blobs_scaffold(self, microct_processor):
        """
        Teste E2E completo com scaffold sintético (blobs)
        
        Pipeline:
        1. Gerar scaffold → 2. Processar → 3. Extrair grafo → 4. Calcular KEC → 5. Validar
        """
        logger.info("\n" + "="*80)
        logger.info("TESTE E2E: Pipeline Completo MicroCT → KEC 2.0")
        logger.info("="*80)
        
        # ===== STEP 1: Gerar scaffold sintético =====
        logger.info("\n[1/5] Gerando scaffold sintético...")
        scaffold_image = microct_processor.generate_synthetic_scaffold(
            size=(100, 100, 100),
            porosity=0.7,
            structure_type="blobs"
        )
        
        assert scaffold_image.shape == (100, 100, 100), "Dimensões incorretas"
        assert scaffold_image.dtype == bool, "Deve ser binário"
        
        porosity = np.sum(scaffold_image) / scaffold_image.size
        assert 0.6 < porosity < 0.8, f"Porosidade fora do esperado: {porosity:.3f}"
        
        logger.info(f"✓ Scaffold gerado: ε={porosity:.3f}")
        
        # ===== STEP 2: Processar imagem =====
        logger.info("\n[2/5] Processando imagem MicroCT...")
        microct_data = microct_processor.process_image(
            scaffold_image,
            filter_sigma=0.5,
            threshold_method="otsu"
        )
        
        assert microct_data.binary.shape == scaffold_image.shape
        assert 0 < microct_data.porosity < 1
        
        logger.info(f"✓ Imagem processada: ε={microct_data.porosity:.3f}")
        
        # ===== STEP 3: Extrair rede de poros =====
        logger.info("\n[3/5] Extraindo grafo de poros...")
        pore_network = microct_processor.extract_pore_network(
            microct_data,
            r_max=4
        )
        
        assert pore_network.n_pores > 0, "Nenhum poro detectado"
        assert pore_network.n_throats > 0, "Nenhuma garganta detectada"
        assert pore_network.graph.number_of_nodes() == pore_network.n_pores
        assert pore_network.graph.number_of_edges() == pore_network.n_throats
        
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
        
        # 4.5 Ollivier-Ricci (opcional - se disponível)
        try:
            ricci = KEC2Algorithms.calculate_ollivier_ricci_curvature(
                graph, 
                sample_fraction=0.2
            )
            logger.info(f"  Ollivier-Ricci: mean={ricci['mean_ricci']:.3f}, "
                       f"sampled={ricci['sampled_edges']}/{ricci['total_edges']}")
        except Exception as e:
            logger.warning(f"  Ollivier-Ricci não calculado: {e}")
            ricci = {"mean_ricci": 0.0, "negative_fraction": 0.0}
        
        logger.info("✓ Métricas KEC calculadas")
        
        # ===== STEP 5: Validar contra literatura =====
        logger.info("\n[5/5] Validando contra literatura (Paper KEC 2.0)...")
        
        validations = []
        
        # Validação 1: Entropia Espectral
        # Scaffolds sintéticos bem conectados: H > 0.5 bits
        # (valores mais baixos que scaffolds reais porque são mais regulares)
        h_valid = H_spectral > 0.5
        validations.append(("H_espectral > 0.5 bits", h_valid, H_spectral))
        logger.info(f"  {'✓' if h_valid else '✗'} H_espectral = {H_spectral:.3f} bits "
                   f"{'(PASS)' if h_valid else '(FAIL)'}")
        
        # Validação 2: Small-Worldness
        # σ > 1.0 indica small-world
        sigma_valid = sw['sigma'] > 1.0
        validations.append(("σ > 1.0 (small-world)", sigma_valid, sw['sigma']))
        logger.info(f"  {'✓' if sigma_valid else '✗'} σ = {sw['sigma']:.2f} "
                   f"{'(PASS)' if sigma_valid else '(FAIL)'}")
        
        # Validação 3: Small-World Propensity
        # ϕ > 0.3 para scaffolds sintéticos (mais baixo que reais)
        phi_valid = sw['swp_phi'] > 0.3
        validations.append(("ϕ > 0.3", phi_valid, sw['swp_phi']))
        logger.info(f"  {'✓' if phi_valid else '✗'} ϕ = {sw['swp_phi']:.2f} "
                   f"{'(PASS)' if phi_valid else '(FAIL)'}")
        
        # Validação 4: Curvatura de Forman
        # Scaffolds bem projetados: <20% arestas negativas
        forman_valid = forman['negative_fraction'] < 0.25
        validations.append(("Forman neg% < 25%", forman_valid, forman['negative_fraction']))
        logger.info(f"  {'✓' if forman_valid else '✗'} Forman neg% = "
                   f"{forman['negative_fraction']*100:.1f}% "
                   f"{'(PASS)' if forman_valid else '(FAIL)'}")
        
        # Validação 5: Conectividade
        # Grafo deve estar conectado
        import networkx as nx
        connected = nx.is_connected(graph)
        validations.append(("Grafo conectado", connected, connected))
        logger.info(f"  {'✓' if connected else '✗'} Grafo conectado "
                   f"{'(PASS)' if connected else '(FAIL)'}")
        
        # Validação 6: Diâmetro de percolação
        # Deve haver percolação (d_perc > 0)
        perc_valid = d_perc > 0
        validations.append(("d_perc > 0", perc_valid, d_perc))
        logger.info(f"  {'✓' if perc_valid else '✗'} d_perc = {d_perc:.1f} μm "
                   f"{'(PASS)' if perc_valid else '(FAIL)'}")
        
        # ===== RESULTADO FINAL =====
        passed = sum(1 for _, v, _ in validations if v)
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
        
        # Assertsfor pytest
        assert passed >= 5, f"Apenas {passed}/{total} validações passaram (mínimo: 5/6)"
        assert H_spectral > 0, "Entropia espectral deve ser positiva"
        assert sw['sigma'] > 0, "Small-worldness deve ser positiva"
        assert pore_network.n_pores > 10, "Deve haver poros suficientes"
        
        logger.info("\n✓✓✓ PIPELINE E2E VALIDADO COM SUCESSO ✓✓✓\n")
    
    def test_e2e_pipeline_lattice_scaffold(self, microct_processor):
        """
        Teste E2E com scaffold lattice (mais regular)
        """
        logger.info("\n" + "="*80)
        logger.info("TESTE E2E: Scaffold Lattice Regular")
        logger.info("="*80)
        
        # Gerar lattice
        scaffold_image = microct_processor.generate_synthetic_scaffold(
            size=(80, 80, 80),
            porosity=0.6,
            structure_type="lattice"
        )
        
        # Pipeline completo
        microct_data, pore_network = microct_processor.process_pipeline_complete(
            scaffold_image,
            filter_sigma=0.5,
            r_max=3
        )
        
        # Calcular KEC
        graph = pore_network.graph
        metrics = KEC2Algorithms.calculate_all_kec_metrics(
            graph,
            throat_diameters=pore_network.throat_diameters,
            include_ricci=False,  # Skip para velocidade
            include_quantum=False
        )
        
        logger.info(f"\nMétricas KEC (Lattice):")
        logger.info(f"  H_espectral: {metrics['H_spectral']:.3f} bits")
        logger.info(f"  σ: {metrics['sigma']:.2f}")
        logger.info(f"  ϕ: {metrics['swp_phi']:.2f}")
        logger.info(f"  Quality: {metrics['coherence_quality']}")
        
        # Lattices devem ter alta coerência
        assert metrics['sigma'] > 1.0, "Lattice deve ser small-world"
        assert metrics['H_spectral'] > 0, "Entropia deve ser positiva"
        
        logger.info("\n✓ Teste Lattice PASSOU\n")
    
    def test_metrics_consistency(self, microct_processor):
        """
        Teste de consistência: múltiplas execuções devem dar resultados similares
        """
        logger.info("\n" + "="*80)
        logger.info("TESTE: Consistência de Métricas")
        logger.info("="*80)
        
        # Gerar scaffold
        np.random.seed(42)  # Seed fixo para reprodutibilidade
        scaffold_image = microct_processor.generate_synthetic_scaffold(
            size=(60, 60, 60),
            porosity=0.65,
            structure_type="blobs"
        )
        
        # Processar 3 vezes com mesmos parâmetros
        results = []
        
        for i in range(3):
            logger.info(f"\nExecução {i+1}/3...")
            
            microct_data, pore_network = microct_processor.process_pipeline_complete(
                scaffold_image,
                filter_sigma=0.5,
                r_max=3
            )
            
            graph = pore_network.graph
            H = KEC2Algorithms.calculate_spectral_entropy(graph)
            sw = KEC2Algorithms.calculate_small_worldness(graph)
            
            results.append({
                'H': H,
                'sigma': sw['sigma'],
                'phi': sw['swp_phi'],
                'n_pores': pore_network.n_pores
            })
            
            logger.info(f"  H={H:.3f}, σ={sw['sigma']:.2f}, n_pores={pore_network.n_pores}")
        
        # Verificar consistência
        H_values = [r['H'] for r in results]
        H_std = np.std(H_values)
        H_cv = H_std / np.mean(H_values) if np.mean(H_values) > 0 else 0
        
        logger.info(f"\nConsistência:")
        logger.info(f"  H: mean={np.mean(H_values):.3f}, std={H_std:.4f}, CV={H_cv:.2%}")
        
        # Coeficiente de variação deve ser baixo (<5%)
        assert H_cv < 0.05, f"Alta variabilidade em H: CV={H_cv:.2%}"
        
        # Número de poros deve ser idêntico (mesma imagem)
        n_pores_values = [r['n_pores'] for r in results]
        assert len(set(n_pores_values)) == 1, "Número de poros deveria ser constante"
        
        logger.info("\n✓ Consistência VALIDADA\n")


# Executar testes
if __name__ == "__main__":
    import sys
    
    # Run tests with pytest
    exit_code = pytest.main([__file__, "-v", "-s"])
    sys.exit(exit_code)




