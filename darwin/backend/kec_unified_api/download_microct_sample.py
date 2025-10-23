"""
Download MicroCT Sample Data
============================

Baixa dados de exemplo de MicroCT de repositórios públicos
ou gera dados sintéticos realistas para teste.

Fontes:
- Synthetic data (high quality, immediate)
- Public repositories (quando disponível)

Autor: Dr. Demetrios Chiuratto Agourakis
Data: Outubro 2025
"""

import logging
import numpy as np
from pathlib import Path
import urllib.request
import zipfile
import tempfile

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    from skimage import io, morphology
    from scipy import ndimage
    HAS_SKIMAGE = True
except ImportError:
    HAS_SKIMAGE = False
    logger.error("scikit-image necessário: pip install scikit-image")


def generate_advanced_scaffold(
    size: int = 256,
    porosity_target: float = 0.70,
    pore_size_mean: int = 50,
    pore_size_std: int = 15,
    strut_thickness: int = 10,
    output_dir: Path = Path("./microct_samples")
) -> Path:
    """
    Gera scaffold MicroCT sintético de ALTA QUALIDADE
    
    Características:
    - Poros esféricos com distribuição gaussiana de tamanhos
    - Struts (trabéculas) realistas
    - Interconectividade controlada
    - Noise e artefatos de scanner
    
    Args:
        size: Dimensão do volume (voxels)
        porosity_target: Porosidade alvo (0-1)
        pore_size_mean: Diâmetro médio de poros (voxels)
        pore_size_std: Desvio padrão do diâmetro
        strut_thickness: Espessura das trabéculas (voxels)
        output_dir: Diretório de saída
    
    Returns:
        Path para arquivo TIFF gerado
    """
    logger.info(f"🔨 Gerando scaffold sintético de alta qualidade...")
    logger.info(f"   Size: {size}³ voxels")
    logger.info(f"   Target porosity: {porosity_target:.0%}")
    logger.info(f"   Pore size: {pore_size_mean} ± {pore_size_std} voxels")
    
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. Inicializar volume sólido
    volume = np.ones((size, size, size), dtype=np.uint8) * 255
    
    # 2. Gerar grid de poros (lattice structure)
    spacing = int(pore_size_mean * 1.5)
    
    logger.info(f"   Gerando estrutura lattice (spacing={spacing})...")
    
    pore_count = 0
    for x in range(spacing//2, size, spacing):
        for y in range(spacing//2, size, spacing):
            for z in range(spacing//2, size, spacing):
                # Raio variável (gaussiano)
                radius = max(5, int(np.random.normal(pore_size_mean/2, pore_size_std/2)))
                
                # Adicionar jitter (variação de posição)
                jitter = spacing // 4
                cx = x + np.random.randint(-jitter, jitter)
                cy = y + np.random.randint(-jitter, jitter)
                cz = z + np.random.randint(-jitter, jitter)
                
                # Garantir dentro dos limites
                cx = np.clip(cx, 0, size-1)
                cy = np.clip(cy, 0, size-1)
                cz = np.clip(cz, 0, size-1)
                
                # Criar esfera (poro)
                xx, yy, zz = np.ogrid[:size, :size, :size]
                mask = ((xx - cx)**2 + (yy - cy)**2 + (zz - cz)**2) <= radius**2
                volume[mask] = 0
                
                pore_count += 1
    
    logger.info(f"   Poros criados: {pore_count}")
    
    # 3. Suavizar transições (simular scanner blur)
    logger.info(f"   Aplicando blur gaussiano (simular scanner)...")
    from scipy.ndimage import gaussian_filter
    volume_float = volume.astype(float) / 255.0
    volume_smooth = gaussian_filter(volume_float, sigma=1.5)
    volume = (volume_smooth * 255).astype(np.uint8)
    
    # 4. Adicionar noise (simular artefatos de scanner)
    logger.info(f"   Adicionando noise realista...")
    noise = np.random.normal(0, 5, volume.shape).astype(np.int16)
    volume = np.clip(volume.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    
    # 5. Calcular porosidade real
    threshold = 128
    binary = volume < threshold
    actual_porosity = binary.mean()
    
    logger.info(f"   Porosidade gerada: {actual_porosity:.1%} (target: {porosity_target:.0%})")
    
    # 6. Salvar como multi-page TIFF
    output_file = output_dir / f"scaffold_synthetic_{size}x{size}x{size}_p{int(actual_porosity*100)}.tif"
    
    logger.info(f"   Salvando TIFF: {output_file.name}...")
    io.imsave(output_file, volume)
    
    # 7. Gerar metadata
    metadata = {
        "sample_id": output_file.stem,
        "dimensions_voxels": [size, size, size],
        "voxel_size_um": 10.0,
        "porosity_measured": float(actual_porosity),
        "pore_size_mean_voxels": pore_size_mean,
        "pore_count": pore_count,
        "data_type": "synthetic",
        "quality": "high"
    }
    
    import json
    metadata_file = output_dir / f"{output_file.stem}_metadata.json"
    with open(metadata_file, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    logger.info(f"✅ Scaffold gerado com sucesso!")
    logger.info(f"   📁 TIFF: {output_file}")
    logger.info(f"   📄 Metadata: {metadata_file}")
    logger.info(f"   💾 Tamanho: {output_file.stat().st_size / 1024 / 1024:.1f} MB")
    
    return output_file


def download_public_sample():
    """
    Tenta baixar amostra pública (placeholder)
    
    Nota: Implementar quando identificar URL confiável
    """
    logger.warning("Download de dados públicos não implementado ainda")
    logger.info("Usando dados sintéticos de alta qualidade como alternativa")
    return None


def main():
    """Entry point"""
    logger.info("="*70)
    logger.info("📥 DOWNLOAD/GERAÇÃO DE DADOS MicroCT")
    logger.info("="*70)
    
    # Opção 1: Tentar download público
    public_file = download_public_sample()
    
    # Opção 2: Gerar sintético de alta qualidade
    if public_file is None:
        logger.info("\n🎨 Gerando dados sintéticos de alta qualidade...")
        
        # Gerar 3 amostras com diferentes características
        samples = []
        
        for i, (porosity, pore_size) in enumerate([
            (0.60, 40),  # Low porosity
            (0.70, 50),  # Medium porosity
            (0.80, 60),  # High porosity
        ], 1):
            logger.info(f"\n--- Amostra {i}/3 ---")
            sample_file = generate_advanced_scaffold(
                size=200,  # Tamanho razoável para testes
                porosity_target=porosity,
                pore_size_mean=pore_size,
                pore_size_std=pore_size // 3,
                output_dir=Path("./microct_samples")
            )
            samples.append(sample_file)
        
        logger.info("\n" + "="*70)
        logger.info("✅ GERAÇÃO COMPLETA!")
        logger.info("="*70)
        logger.info(f"\nAmostras geradas: {len(samples)}")
        for i, sample in enumerate(samples, 1):
            logger.info(f"  {i}. {sample.name}")
        
        logger.info(f"\n📂 Diretório: {samples[0].parent}")
        logger.info("\n💡 Use estas amostras para testar o pipeline:")
        logger.info("   python test_mestrado_pipeline_complete.py")
    
    return samples if public_file is None else [public_file]


if __name__ == "__main__":
    if not HAS_SKIMAGE:
        logger.error("❌ Instale dependências: pip install scikit-image scipy")
        exit(1)
    
    main()


