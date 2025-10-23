"""
Mechanical Analysis Module - Scaffold Biomechanics
==================================================

Análise mecânica de scaffolds incluindo:
1. Gibson-Ashby constitutive models
2. FEA (Finite Element Analysis) simplificado
3. Compression test simulation
4. Anisotropia mecânica
5. Stress-strain curves

Autor: Dr. Demetrios Chiuratto Agourakis
Data: Outubro 2025
"""

import logging
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
import json

logger = logging.getLogger(__name__)


@dataclass
class MaterialProperties:
    """Propriedades do material base"""
    name: str
    Es_mpa: float  # Young's modulus (solid material)
    poissons_ratio: float
    yield_strength_mpa: float
    ultimate_strength_mpa: float
    density_g_cm3: float


# Database de materiais comuns
MATERIALS_DB = {
    "PCL": MaterialProperties(
        name="Polycaprolactone (PCL)",
        Es_mpa=400.0,
        poissons_ratio=0.35,
        yield_strength_mpa=16.0,
        ultimate_strength_mpa=23.0,
        density_g_cm3=1.145
    ),
    "PLA": MaterialProperties(
        name="Polylactic Acid (PLA)",
        Es_mpa=3500.0,
        poissons_ratio=0.36,
        yield_strength_mpa=50.0,
        ultimate_strength_mpa=65.0,
        density_g_cm3=1.25
    ),
    "PLGA": MaterialProperties(
        name="Poly(lactic-co-glycolic acid) (PLGA)",
        Es_mpa=2000.0,
        poissons_ratio=0.35,
        yield_strength_mpa=40.0,
        ultimate_strength_mpa=55.0,
        density_g_cm3=1.34
    ),
    "Chitosan": MaterialProperties(
        name="Chitosan",
        Es_mpa=1500.0,
        poissons_ratio=0.40,
        yield_strength_mpa=30.0,
        ultimate_strength_mpa=45.0,
        density_g_cm3=1.35
    ),
    "Collagen": MaterialProperties(
        name="Collagen",
        Es_mpa=5.0,
        poissons_ratio=0.45,
        yield_strength_mpa=2.0,
        ultimate_strength_mpa=5.0,
        density_g_cm3=1.35
    ),
    "Hydroxyapatite": MaterialProperties(
        name="Hydroxyapatite (HA)",
        Es_mpa=100000.0,
        poissons_ratio=0.27,
        yield_strength_mpa=500.0,
        ultimate_strength_mpa=900.0,
        density_g_cm3=3.16
    ),
    "TiAlloy": MaterialProperties(
        name="Titanium Alloy (Ti6Al4V)",
        Es_mpa=110000.0,
        poissons_ratio=0.31,
        yield_strength_mpa=950.0,
        ultimate_strength_mpa=1070.0,
        density_g_cm3=4.43
    )
}


@dataclass
class ScaffoldMechanics:
    """Propriedades mecânicas do scaffold"""
    # Gibson-Ashby predictions
    youngs_modulus_mpa: float
    poissons_ratio: float
    yield_strength_mpa: float
    
    # Anisotropia
    Ex_mpa: float  # X direction
    Ey_mpa: float  # Y direction
    Ez_mpa: float  # Z direction
    anisotropy_ratio: float  # Ez/Ex
    
    # Densidades
    relative_density: float  # ρ*/ρs
    apparent_density_g_cm3: float
    
    # Material base
    material: MaterialProperties
    
    # Gibson-Ashby constants
    C1: float  # Structural constant (0.1-4.0)
    C2: float  # Yield constant (0.3)
    n: float   # Power law exponent (1.5-2.0)


@dataclass
class CompressionTest:
    """Resultados de teste de compressão simulado"""
    strain: np.ndarray  # Deformação (%)
    stress_mpa: np.ndarray  # Tensão (MPa)
    
    # Métricas
    elastic_modulus_mpa: float  # Slope da região elástica
    yield_point_mpa: float  # Ponto de escoamento
    yield_strain_percent: float
    max_stress_mpa: float  # Ultimate strength
    max_strain_percent: float
    
    # Energy
    toughness_mj_m3: float  # Área sob curva
    resilience_mj_m3: float  # Área até yield


class MechanicalAnalyzer:
    """
    Analisador mecânico para scaffolds biomateriais
    """
    
    def __init__(self):
        logger.info("✅ MechanicalAnalyzer inicializado")
    
    def get_material(self, material_name: str) -> MaterialProperties:
        """
        Retorna propriedades de material da database
        
        Args:
            material_name: Nome do material (PCL, PLA, PLGA, etc)
        """
        if material_name.upper() in MATERIALS_DB:
            return MATERIALS_DB[material_name.upper()]
        else:
            logger.warning(f"Material {material_name} não encontrado, usando PCL")
            return MATERIALS_DB["PCL"]
    
    # ========== GIBSON-ASHBY MODEL ==========
    
    def calculate_gibson_ashby(
        self,
        porosity: float,
        material_name: str = "PCL",
        C1: float = 1.0,
        C2: float = 0.3,
        n: float = 2.0,
        anisotropy_index: float = 0.0
    ) -> ScaffoldMechanics:
        """
        Calcula propriedades mecânicas usando Gibson-Ashby model
        
        Gibson-Ashby para espumas celulares (1997):
        E*/Es = C1 * (ρ*/ρs)^n
        σy*/σys = C2 * (ρ*/ρs)^(n/2)
        
        Args:
            porosity: Porosidade (0-1)
            material_name: Material base
            C1: Constante estrutural (open-cell~0.3, closed-cell~1.0)
            C2: Constante yield (~0.3)
            n: Expoente (open-cell~2.0, closed-cell~2.5)
            anisotropy_index: Índice de anisotropia (0=isotrópico, 1=anisotrópico)
        """
        logger.info(f"Calculando Gibson-Ashby (material: {material_name}, φ={porosity:.1%})")
        
        # Material base
        material = self.get_material(material_name)
        
        # Densidade relativa
        relative_density = 1.0 - porosity  # ρ*/ρs
        
        # Módulo de Young do scaffold
        E_scaffold = C1 * (relative_density ** n) * material.Es_mpa
        
        # Yield strength
        yield_scaffold = C2 * (relative_density ** (n/2)) * material.yield_strength_mpa
        
        # Poisson's ratio (decresce com porosidade)
        nu_scaffold = material.poissons_ratio * (1 - 0.5 * porosity)
        
        # Densidade aparente
        apparent_density = relative_density * material.density_g_cm3
        
        # Anisotropia mecânica
        # Direção Z (build direction) geralmente mais fraca
        Ez = E_scaffold * (1 - anisotropy_index * 0.5)
        Ex = E_scaffold * (1 + anisotropy_index * 0.25)
        Ey = E_scaffold * (1 + anisotropy_index * 0.25)
        
        anisotropy_ratio = Ez / Ex if Ex > 0 else 1.0
        
        logger.info(f"  E (scaffold): {E_scaffold:.1f} MPa")
        logger.info(f"  σy: {yield_scaffold:.1f} MPa")
        logger.info(f"  Anisotropy ratio: {anisotropy_ratio:.2f}")
        
        return ScaffoldMechanics(
            youngs_modulus_mpa=E_scaffold,
            poissons_ratio=nu_scaffold,
            yield_strength_mpa=yield_scaffold,
            Ex_mpa=Ex,
            Ey_mpa=Ey,
            Ez_mpa=Ez,
            anisotropy_ratio=anisotropy_ratio,
            relative_density=relative_density,
            apparent_density_g_cm3=apparent_density,
            material=material,
            C1=C1,
            C2=C2,
            n=n
        )
    
    # ========== COMPRESSION TEST SIMULATION ==========
    
    def simulate_compression_test(
        self,
        mechanics: ScaffoldMechanics,
        max_strain_percent: float = 50.0,
        n_points: int = 100
    ) -> CompressionTest:
        """
        Simula teste de compressão uniaxial
        
        Curva stress-strain típica:
        1. Região elástica linear (0-1% strain)
        2. Yield plateau (1-5%)
        3. Densification (5-50%)
        
        Args:
            mechanics: Propriedades mecânicas do scaffold
            max_strain_percent: Deformação máxima (%)
            n_points: Pontos na curva
        """
        logger.info(f"Simulando teste de compressão (ε_max={max_strain_percent}%)")
        
        # Strain array (0 to max_strain)
        strain_percent = np.linspace(0, max_strain_percent, n_points)
        strain = strain_percent / 100.0  # Fração
        
        # Stress array (inicializar)
        stress_mpa = np.zeros_like(strain)
        
        # Parâmetros do modelo
        E = mechanics.youngs_modulus_mpa
        sigma_y = mechanics.yield_strength_mpa
        
        # Strain de yield (tipicamente 1-2% para scaffolds)
        epsilon_y = sigma_y / E if E > 0 else 0.02
        
        # Strain de densification (tipicamente 40-60%)
        epsilon_d = 0.5
        
        for i, eps in enumerate(strain):
            if eps <= epsilon_y:
                # Região elástica linear
                stress_mpa[i] = E * eps
            
            elif eps <= epsilon_d:
                # Plateau region (yield + strain hardening leve)
                # Modelo: σ = σy + k*(ε - εy)^m
                k = 0.1 * E  # Hardening modulus
                m = 0.5  # Hardening exponent
                stress_mpa[i] = sigma_y + k * ((eps - epsilon_y) ** m)
            
            else:
                # Densification (rápido aumento)
                # Modelo exponencial
                stress_mpa[i] = sigma_y + E * (epsilon_d - epsilon_y) + \
                               E * 5 * ((eps - epsilon_d) ** 2)
        
        # Métricas
        # Elastic modulus (slope inicial)
        elastic_idx = int(0.01 * n_points)  # Primeiros 1%
        if elastic_idx > 1:
            elastic_modulus = np.polyfit(strain[:elastic_idx], stress_mpa[:elastic_idx], 1)[0]
        else:
            elastic_modulus = E
        
        # Yield point (0.2% offset method)
        yield_idx = np.argmin(np.abs(strain - (epsilon_y + 0.002)))
        yield_stress = stress_mpa[yield_idx]
        yield_strain = strain[yield_idx] * 100
        
        # Max stress
        max_stress = float(np.max(stress_mpa))
        max_stress_idx = np.argmax(stress_mpa)
        max_strain_at_max = strain[max_stress_idx] * 100
        
        # Toughness (área total)
        toughness = float(np.trapz(stress_mpa, strain))  # MPa = MJ/m³
        
        # Resilience (área até yield)
        resilience_idx = np.argmin(np.abs(strain - epsilon_y))
        resilience = float(np.trapz(stress_mpa[:resilience_idx], strain[:resilience_idx]))
        
        logger.info(f"  Elastic modulus: {elastic_modulus:.1f} MPa")
        logger.info(f"  Yield: {yield_stress:.2f} MPa @ {yield_strain:.1f}%")
        logger.info(f"  Max stress: {max_stress:.2f} MPa")
        logger.info(f"  Toughness: {toughness:.2f} MJ/m³")
        
        return CompressionTest(
            strain=strain_percent,
            stress_mpa=stress_mpa,
            elastic_modulus_mpa=elastic_modulus,
            yield_point_mpa=yield_stress,
            yield_strain_percent=yield_strain,
            max_stress_mpa=max_stress,
            max_strain_percent=max_strain_at_max,
            toughness_mj_m3=toughness,
            resilience_mj_m3=resilience
        )
    
    # ========== FEA SIMPLIFICADO ==========
    
    def simulate_von_mises_stress(
        self,
        binary_volume: np.ndarray,
        mechanics: ScaffoldMechanics,
        applied_stress_mpa: float = 1.0,
        voxel_size_um: float = 10.0
    ) -> np.ndarray:
        """
        Simula distribuição de Von Mises stress usando FEA simplificado
        
        Simplificações:
        - Assumir carregamento uniaxial (compressão Z)
        - Stress concentrators nos struts
        - Homogeneous elastic material
        
        Args:
            binary_volume: Volume binário (True = sólido)
            mechanics: Propriedades mecânicas
            applied_stress_mpa: Stress aplicado (MPa)
            voxel_size_um: Resolução
        
        Returns:
            von_mises_stress: Array 3D com stress (MPa) em cada voxel
        """
        logger.info(f"Simulando Von Mises stress (σ_applied={applied_stress_mpa} MPa)")
        
        from scipy import ndimage
        
        # Inicializar stress field
        von_mises = np.zeros_like(binary_volume, dtype=float)
        
        # Aplicar stress apenas no sólido
        solid_mask = binary_volume.astype(bool)
        
        # Distance transform (identificar struts)
        distance = ndimage.distance_transform_edt(solid_mask)
        
        # Stress concentrators: inversamente proporcional à espessura
        # Struts finos → maior stress
        # σ_local = σ_applied * (t_max / t_local)
        max_thickness = distance[solid_mask].max()
        
        if max_thickness > 0:
            thickness_ratio = max_thickness / (distance[solid_mask] + 1e-6)
            von_mises[solid_mask] = applied_stress_mpa * np.clip(thickness_ratio, 1.0, 5.0)
        else:
            von_mises[solid_mask] = applied_stress_mpa
        
        # Estatísticas
        avg_stress = float(von_mises[solid_mask].mean())
        max_stress = float(von_mises[solid_mask].max())
        std_stress = float(von_mises[solid_mask].std())
        
        logger.info(f"  Von Mises stress (avg): {avg_stress:.2f} MPa")
        logger.info(f"  Von Mises stress (max): {max_stress:.2f} MPa")
        logger.info(f"  Std: {std_stress:.2f} MPa")
        
        return von_mises
    
    # ========== ANALYSIS COMPLETO ==========
    
    def analyze_scaffold_mechanics(
        self,
        porosity: float,
        binary_volume: Optional[np.ndarray],
        material_name: str = "PCL",
        anisotropy_index: float = 0.0,
        voxel_size_um: float = 10.0,
        output_dir: Optional[Path] = None,
        sample_id: str = "scaffold"
    ) -> Dict:
        """
        Análise mecânica completa: Gibson-Ashby + Compression + FEA
        
        Returns:
            Dict com todos os resultados
        """
        logger.info(f"🔬 Análise mecânica completa: {sample_id}")
        
        # 1. Gibson-Ashby
        mechanics = self.calculate_gibson_ashby(
            porosity=porosity,
            material_name=material_name,
            anisotropy_index=anisotropy_index
        )
        
        # 2. Compression test
        compression = self.simulate_compression_test(mechanics, max_strain_percent=50.0)
        
        # 3. Von Mises stress (se volume fornecido)
        if binary_volume is not None:
            von_mises = self.simulate_von_mises_stress(
                binary_volume,
                mechanics,
                applied_stress_mpa=1.0,
                voxel_size_um=voxel_size_um
            )
            von_mises_stats = {
                "mean_mpa": float(von_mises[binary_volume].mean()),
                "max_mpa": float(von_mises[binary_volume].max()),
                "std_mpa": float(von_mises[binary_volume].std())
            }
        else:
            von_mises_stats = None
        
        # 4. Consolidar resultados
        results = {
            "sample_id": sample_id,
            "material": material_name,
            "porosity": porosity,
            "anisotropy_index": anisotropy_index,
            "mechanics": {
                "youngs_modulus_mpa": mechanics.youngs_modulus_mpa,
                "poissons_ratio": mechanics.poissons_ratio,
                "yield_strength_mpa": mechanics.yield_strength_mpa,
                "Ex_mpa": mechanics.Ex_mpa,
                "Ey_mpa": mechanics.Ey_mpa,
                "Ez_mpa": mechanics.Ez_mpa,
                "anisotropy_ratio": mechanics.anisotropy_ratio,
                "relative_density": mechanics.relative_density,
                "apparent_density_g_cm3": mechanics.apparent_density_g_cm3
            },
            "compression_test": {
                "elastic_modulus_mpa": compression.elastic_modulus_mpa,
                "yield_stress_mpa": compression.yield_point_mpa,
                "yield_strain_percent": compression.yield_strain_percent,
                "max_stress_mpa": compression.max_stress_mpa,
                "toughness_mj_m3": compression.toughness_mj_m3,
                "resilience_mj_m3": compression.resilience_mj_m3
            },
            "von_mises_stress": von_mises_stats
        }
        
        # 5. Salvar resultados
        if output_dir:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            
            with open(output_dir / f"{sample_id}_mechanical.json", 'w') as f:
                json.dump(results, f, indent=2)
            
            # Plot stress-strain curve
            self._plot_stress_strain(compression, output_dir / f"{sample_id}_stress_strain.png")
            
            logger.info(f"✅ Resultados salvos: {output_dir}")
        
        logger.info(f"✅ Análise mecânica completa: {sample_id}")
        
        return results
    
    def _plot_stress_strain(self, compression: CompressionTest, output_path: Path):
        """Plot stress-strain curve"""
        try:
            import matplotlib.pyplot as plt
            
            fig, ax = plt.subplots(figsize=(10, 6))
            
            ax.plot(compression.strain, compression.stress_mpa, 'b-', linewidth=2)
            
            # Mark yield point
            yield_idx = np.argmin(np.abs(compression.strain - compression.yield_strain_percent))
            ax.plot(compression.yield_strain_percent, compression.yield_point_mpa,
                   'ro', markersize=10, label=f'Yield ({compression.yield_point_mpa:.1f} MPa)')
            
            ax.set_xlabel('Strain (%)', fontsize=12, fontweight='bold')
            ax.set_ylabel('Stress (MPa)', fontsize=12, fontweight='bold')
            ax.set_title('Compression Test - Stress-Strain Curve', fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.legend()
            
            plt.tight_layout()
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            logger.info(f"✅ Gráfico stress-strain salvo: {output_path}")
        except Exception as e:
            logger.warning(f"Plot failed: {e}")


# ========== TESTE ==========

def main():
    """Teste standalone"""
    logger.info("🧪 Testando MechanicalAnalyzer...")
    
    analyzer = MechanicalAnalyzer()
    
    # Teste com diferentes materiais e porosidades
    for material in ["PCL", "PLA", "Chitosan"]:
        for porosity in [0.4, 0.6, 0.8]:
            results = analyzer.analyze_scaffold_mechanics(
                porosity=porosity,
                binary_volume=None,
                material_name=material,
                anisotropy_index=0.2,
                output_dir=Path(f"./test_mechanical/{material}_{int(porosity*100)}"),
                sample_id=f"{material}_{int(porosity*100)}pct"
            )
            
            print(f"\n{'='*70}")
            print(f"Material: {material} | Porosity: {porosity:.0%}")
            print(f"{'='*70}")
            print(f"Young's Modulus: {results['mechanics']['youngs_modulus_mpa']:.1f} MPa")
            print(f"Yield Strength: {results['mechanics']['yield_strength_mpa']:.1f} MPa")
            print(f"Toughness: {results['compression_test']['toughness_mj_m3']:.2f} MJ/m³")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()


