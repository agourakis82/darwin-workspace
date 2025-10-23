"""
Biocompatibility & Degradation Analysis Module
==============================================

Scoring e análise de biocompatibilidade segundo ISO 10993
e métricas de degradação in vitro/in vivo.

Módulos:
1. ISO 10993 scoring (citotoxicidade, irritação, sensibilização)
2. Cell viability prediction
3. Degradation kinetics (massa, mecânica, morfologia)
4. In vivo response scoring (inflamação, integração tecidual)

Autor: Dr. Demetrios Chiuratto Agourakis
Data: Outubro 2025
"""

import logging
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import json

logger = logging.getLogger(__name__)


class ISO10993Level(Enum):
    """Níveis de resposta ISO 10993"""
    NONE = 0  # No response
    SLIGHT = 1  # Slight irritation
    MILD = 2  # Mild irritation
    MODERATE = 3  # Moderate irritation
    SEVERE = 4  # Severe irritation/toxicity


class BiodegradationRate(Enum):
    """Taxa de biodegradação"""
    NON_DEGRADABLE = "non_degradable"  # < 5% mass loss/year
    SLOW = "slow"  # 5-20%/year
    MODERATE = "moderate"  # 20-50%/year
    FAST = "fast"  # 50-90%/year
    VERY_FAST = "very_fast"  # > 90%/year


@dataclass
class CytotoxicityTest:
    """Resultados de teste de citotoxicidade (ISO 10993-5)"""
    cell_line: str  # L929, 3T3, MC3T3, etc
    viability_percent: float  # 0-100%
    ic50_ug_ml: Optional[float]  # Concentração inibitória 50%
    test_method: str  # MTT, WST, LDH, etc
    exposure_time_hours: float
    
    # Scoring ISO 10993
    iso_level: ISO10993Level
    biocompatible: bool  # True if viability > 70%


@dataclass
class DegradationProfile:
    """Perfil de degradação in vitro/in vivo"""
    time_points_days: List[float]
    mass_loss_percent: List[float]
    mechanical_retention_percent: List[float]  # E/E0 * 100
    degradation_rate: BiodegradationRate
    half_life_days: float  # t50
    k_degradation: float  # day^-1
    r_squared: float
    ph_changes: Optional[List[float]] = None


@dataclass
class InVivoResponse:
    """Resposta in vivo (ISO 10993-6, -10, -11)"""
    time_point_weeks: int
    
    # Inflammation scoring (0-4)
    polymorphonuclear_cells: int  # 0-4
    lymphocytes: int  # 0-3
    macrophages: int  # 0-3
    giant_cells: int  # 0-3
    necrosis: int  # 0-3
    
    # Tissue integration
    fibrous_capsule_thickness_um: float
    vascularization_score: int  # 0-3 (0=none, 3=extensive)
    bone_ingrowth_percent: Optional[float]  # For bone scaffolds
    
    # Overall scores
    inflammation_score: int  # Sum of above (0-16)
    biocompatibility_grade: str  # "excellent", "good", "fair", "poor"


@dataclass
class BiocompatibilityReport:
    """Relatório completo de biocompatibilidade"""
    sample_id: str
    material: str
    
    # Testes
    cytotoxicity: Optional[CytotoxicityTest]
    degradation: Optional[DegradationProfile]
    in_vivo: Optional[List[InVivoResponse]]
    
    # Overall assessment
    overall_score: float  # 0-100
    regulatory_approval: str  # "approved", "conditional", "rejected"
    recommendation: str


class BiocompatibilityScorer:
    """
    Scorer de biocompatibilidade e degradação
    """
    
    def __init__(self):
        logger.info("✅ BiocompatibilityScorer inicializado")
    
    # ========== CITOTOXICIDADE ==========
    
    def assess_cytotoxicity(
        self,
        cell_viability_percent: float,
        cell_line: str = "L929",
        test_method: str = "MTT",
        exposure_hours: float = 24.0,
        ic50_ug_ml: Optional[float] = None
    ) -> CytotoxicityTest:
        """
        Avalia citotoxicidade segundo ISO 10993-5
        
        Critérios ISO 10993-5:
        - Viability > 70%: Non-cytotoxic (Grade 0)
        - 50-70%: Slight cytotoxicity (Grade 1)
        - 30-50%: Moderate cytotoxicity (Grade 2)
        - <30%: Severe cytotoxicity (Grade 3-4)
        
        Args:
            cell_viability_percent: Viabilidade celular (%)
            cell_line: Linhagem celular
            test_method: Método (MTT, WST-1, LDH, Alamar Blue)
            exposure_hours: Tempo de exposição
            ic50_ug_ml: IC50 (opcional)
        """
        logger.info(f"Avaliando citotoxicidade (viability={cell_viability_percent:.1f}%)")
        
        # ISO 10993 grading
        if cell_viability_percent >= 70:
            iso_level = ISO10993Level.NONE
            biocompatible = True
        elif cell_viability_percent >= 50:
            iso_level = ISO10993Level.SLIGHT
            biocompatible = False
        elif cell_viability_percent >= 30:
            iso_level = ISO10993Level.MODERATE
            biocompatible = False
        else:
            iso_level = ISO10993Level.SEVERE
            biocompatible = False
        
        logger.info(f"  ISO Level: {iso_level.name} - Biocompatible: {biocompatible}")
        
        return CytotoxicityTest(
            cell_line=cell_line,
            viability_percent=cell_viability_percent,
            ic50_ug_ml=ic50_ug_ml,
            test_method=test_method,
            exposure_time_hours=exposure_hours,
            iso_level=iso_level,
            biocompatible=biocompatible
        )
    
    def predict_cell_viability(
        self,
        porosity: float,
        pore_size_um: float,
        surface_area_mm2: float,
        material: str = "PCL"
    ) -> float:
        """
        Prediz viabilidade celular baseado em propriedades do scaffold
        
        Correlações empíricas:
        - Porosidade: 60-90% → viability ↑
        - Pore size: 100-500 μm → viability ↑
        - Surface area: ↑ → viability ↑
        
        Returns:
            cell_viability_percent: 0-100%
        """
        logger.info(f"Predizendo viabilidade celular (φ={porosity:.1%}, pore={pore_size_um:.0f}μm)")
        
        # Base viability (material-dependent)
        material_viability = {
            "PCL": 85.0,
            "PLA": 80.0,
            "PLGA": 82.0,
            "Chitosan": 88.0,
            "Collagen": 95.0,
            "Hydroxyapatite": 90.0
        }
        base_viability = material_viability.get(material, 80.0)
        
        # Porosity factor (optimal 70-80%)
        porosity_optimal = 0.75
        porosity_penalty = 15 * abs(porosity - porosity_optimal)
        
        # Pore size factor (optimal 200-400 μm)
        if 100 <= pore_size_um <= 500:
            pore_size_bonus = 5
        elif pore_size_um < 100:
            pore_size_bonus = -10  # Too small
        else:
            pore_size_bonus = -5  # Too large
        
        # Surface area factor (normalized)
        surface_area_factor = min(surface_area_mm2 / 100, 5)  # Max +5%
        
        # Total viability
        viability = base_viability - porosity_penalty + pore_size_bonus + surface_area_factor
        viability = np.clip(viability, 0, 100)
        
        logger.info(f"  Predicted viability: {viability:.1f}%")
        
        return float(viability)
    
    # ========== DEGRADAÇÃO ==========
    
    def analyze_degradation(
        self,
        time_days: List[float],
        mass_loss_percent: List[float],
        mechanical_retention: Optional[List[float]] = None
    ) -> DegradationProfile:
        """
        Analisa cinética de degradação
        
        Modelo de degradação (first-order):
        m(t) = m0 * exp(-k*t)
        
        Args:
            time_days: Time points (dias)
            mass_loss_percent: Perda de massa (%)
            mechanical_retention: Retenção mecânica (%) - opcional
        """
        logger.info(f"Analisando degradação ({len(time_days)} time points)")
        
        time_arr = np.array(time_days)
        mass_loss_arr = np.array(mass_loss_percent)
        
        # Fit first-order kinetics
        # ln(m/m0) = -k*t → ln(1 - mass_loss/100) = -k*t
        mass_remaining = 1 - mass_loss_arr / 100
        mass_remaining = np.clip(mass_remaining, 0.01, 1.0)  # Avoid log(0)
        
        ln_mass = np.log(mass_remaining)
        
        # Linear fit
        coeffs = np.polyfit(time_arr, ln_mass, 1)
        k_degradation = -coeffs[0]  # day^-1
        
        # R²
        ln_mass_pred = np.polyval(coeffs, time_arr)
        ss_res = np.sum((ln_mass - ln_mass_pred) ** 2)
        ss_tot = np.sum((ln_mass - np.mean(ln_mass)) ** 2)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
        
        # Half-life (t50)
        half_life_days = np.log(2) / k_degradation if k_degradation > 0 else float('inf')
        
        # Classify degradation rate
        mass_loss_1year = mass_loss_arr[-1] if time_arr[-1] >= 365 else \
                         100 * (1 - np.exp(-k_degradation * 365))
        
        if mass_loss_1year < 5:
            deg_rate = BiodegradationRate.NON_DEGRADABLE
        elif mass_loss_1year < 20:
            deg_rate = BiodegradationRate.SLOW
        elif mass_loss_1year < 50:
            deg_rate = BiodegradationRate.MODERATE
        elif mass_loss_1year < 90:
            deg_rate = BiodegradationRate.FAST
        else:
            deg_rate = BiodegradationRate.VERY_FAST
        
        logger.info(f"  k = {k_degradation:.4f} day^-1")
        logger.info(f"  t½ = {half_life_days:.1f} days")
        logger.info(f"  Rate: {deg_rate.value}")
        
        # Mechanical retention (default = mass retention)
        if mechanical_retention is None:
            mechanical_retention = [100 - ml for ml in mass_loss_percent]
        
        return DegradationProfile(
            time_points_days=time_days,
            mass_loss_percent=mass_loss_percent,
            mechanical_retention_percent=mechanical_retention,
            ph_changes=None,
            degradation_rate=deg_rate,
            half_life_days=half_life_days,
            k_degradation=k_degradation,
            r_squared=r_squared
        )
    
    # ========== IN VIVO RESPONSE ==========
    
    def score_in_vivo_response(
        self,
        time_weeks: int,
        pmn_cells: int,  # Polymorphonuclear (0-4)
        lymphocytes: int,  # 0-3
        macrophages: int,  # 0-3
        giant_cells: int,  # 0-3
        necrosis: int,  # 0-3
        capsule_thickness_um: float,
        vascularization: int,  # 0-3
        bone_ingrowth: Optional[float] = None
    ) -> InVivoResponse:
        """
        Score resposta in vivo segundo ISO 10993-6
        
        Inflammation scoring system:
        0 = None
        1 = Minimal
        2 = Slight
        3 = Moderate
        4 = Marked (only for PMN cells)
        
        Args:
            time_weeks: Time point (semanas)
            pmn_cells: Polymorphonuclear cells (0-4)
            lymphocytes, macrophages, giant_cells, necrosis: (0-3)
            capsule_thickness_um: Espessura da cápsula fibrosa
            vascularization: Vascularização (0-3)
            bone_ingrowth: Crescimento ósseo (%) - opcional
        """
        logger.info(f"Scoring in vivo response (t={time_weeks} weeks)")
        
        # Total inflammation score (0-16)
        inflammation_score = pmn_cells + lymphocytes + macrophages + giant_cells + necrosis
        
        # Biocompatibility grading
        if inflammation_score <= 2:
            grade = "excellent"
        elif inflammation_score <= 4:
            grade = "good"
        elif inflammation_score <= 8:
            grade = "fair"
        else:
            grade = "poor"
        
        logger.info(f"  Inflammation score: {inflammation_score}/16")
        logger.info(f"  Grade: {grade}")
        
        return InVivoResponse(
            time_point_weeks=time_weeks,
            polymorphonuclear_cells=pmn_cells,
            lymphocytes=lymphocytes,
            macrophages=macrophages,
            giant_cells=giant_cells,
            necrosis=necrosis,
            fibrous_capsule_thickness_um=capsule_thickness_um,
            vascularization_score=vascularization,
            bone_ingrowth_percent=bone_ingrowth,
            inflammation_score=inflammation_score,
            biocompatibility_grade=grade
        )
    
    # ========== RELATÓRIO COMPLETO ==========
    
    def generate_biocompatibility_report(
        self,
        sample_id: str,
        material: str,
        cytotoxicity: Optional[CytotoxicityTest],
        degradation: Optional[DegradationProfile],
        in_vivo: Optional[List[InVivoResponse]]
    ) -> BiocompatibilityReport:
        """
        Gera relatório consolidado de biocompatibilidade
        
        Overall score (0-100):
        - Cytotoxicity: 40%
        - Degradation: 30%
        - In vivo: 30%
        """
        logger.info(f"Gerando relatório de biocompatibilidade: {sample_id}")
        
        overall_score = 0.0
        components = []
        
        # 1. Cytotoxicity (40 points)
        if cytotoxicity:
            cyto_score = cytotoxicity.viability_percent * 0.4
            overall_score += cyto_score
            components.append(f"Cytotoxicity: {cyto_score:.1f}/40")
        
        # 2. Degradation (30 points)
        if degradation:
            # Score based on appropriate degradation rate
            # Moderate rate is optimal (score=30)
            if degradation.degradation_rate == BiodegradationRate.MODERATE:
                deg_score = 30.0
            elif degradation.degradation_rate == BiodegradationRate.SLOW:
                deg_score = 25.0
            elif degradation.degradation_rate == BiodegradationRate.FAST:
                deg_score = 20.0
            else:
                deg_score = 15.0
            
            overall_score += deg_score
            components.append(f"Degradation: {deg_score:.1f}/30")
        
        # 3. In vivo (30 points)
        if in_vivo:
            # Average inflammation score (invert: lower is better)
            avg_inflammation = np.mean([iv.inflammation_score for iv in in_vivo])
            # Map 0-16 to 30-0
            vivo_score = 30 * (1 - avg_inflammation / 16)
            overall_score += vivo_score
            components.append(f"In vivo: {vivo_score:.1f}/30")
        
        # Regulatory approval
        if overall_score >= 80:
            approval = "approved"
            recommendation = "Excellent biocompatibility. Recommended for clinical use."
        elif overall_score >= 60:
            approval = "conditional"
            recommendation = "Good biocompatibility. Further testing recommended."
        else:
            approval = "rejected"
            recommendation = "Poor biocompatibility. Material optimization required."
        
        logger.info(f"  Overall score: {overall_score:.1f}/100")
        logger.info(f"  Approval: {approval}")
        
        return BiocompatibilityReport(
            sample_id=sample_id,
            material=material,
            cytotoxicity=cytotoxicity,
            degradation=degradation,
            in_vivo=in_vivo,
            overall_score=overall_score,
            regulatory_approval=approval,
            recommendation=recommendation
        )
    
    def export_report(self, report: BiocompatibilityReport, output_dir: Path):
        """Export report to JSON"""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Convert enums to strings for JSON
        report_dict = asdict(report)
        
        if report.cytotoxicity:
            report_dict['cytotoxicity']['iso_level'] = report.cytotoxicity.iso_level.name
        
        if report.degradation:
            report_dict['degradation']['degradation_rate'] = report.degradation.degradation_rate.value
        
        output_file = output_dir / f"{report.sample_id}_biocompatibility.json"
        with open(output_file, 'w') as f:
            json.dump(report_dict, f, indent=2)
        
        logger.info(f"✅ Relatório salvo: {output_file}")


# ========== TESTE ==========

def main():
    """Teste standalone"""
    logger.info("🧪 Testando BiocompatibilityScorer...")
    
    scorer = BiocompatibilityScorer()
    
    # 1. Cytotoxicity
    cyto = scorer.assess_cytotoxicity(cell_viability_percent=82.5)
    
    # 2. Degradation
    time_days = [0, 7, 14, 28, 56, 84, 112]
    mass_loss = [0, 2, 5, 12, 25, 38, 50]
    deg = scorer.analyze_degradation(time_days, mass_loss)
    
    # 3. In vivo
    in_vivo_list = [
        scorer.score_in_vivo_response(
            time_weeks=4,
            pmn_cells=1,
            lymphocytes=1,
            macrophages=2,
            giant_cells=1,
            necrosis=0,
            capsule_thickness_um=50.0,
            vascularization=2,
            bone_ingrowth=15.0
        ),
        scorer.score_in_vivo_response(
            time_weeks=12,
            pmn_cells=0,
            lymphocytes=1,
            macrophages=1,
            giant_cells=0,
            necrosis=0,
            capsule_thickness_um=30.0,
            vascularization=3,
            bone_ingrowth=45.0
        )
    ]
    
    # 4. Relatório
    report = scorer.generate_biocompatibility_report(
        sample_id="PCL_scaffold_001",
        material="PCL",
        cytotoxicity=cyto,
        degradation=deg,
        in_vivo=in_vivo_list
    )
    
    scorer.export_report(report, Path("./test_biocompatibility"))
    
    print("\n" + "="*70)
    print("📊 BIOCOMPATIBILITY REPORT")
    print("="*70)
    print(f"Sample: {report.sample_id}")
    print(f"Material: {report.material}")
    print(f"\nCytotoxicity: {report.cytotoxicity.viability_percent:.1f}% viability")
    print(f"Degradation: t½ = {report.degradation.half_life_days:.1f} days")
    print(f"In vivo: {report.in_vivo[0].inflammation_score}/16 inflammation (4 weeks)")
    print(f"\nOverall Score: {report.overall_score:.1f}/100")
    print(f"Approval: {report.regulatory_approval.upper()}")
    print(f"Recommendation: {report.recommendation}")
    print("="*70)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()

