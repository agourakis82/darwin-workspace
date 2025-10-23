"""Biomaterial Properties Models

Pydantic models for biomaterials catalog, including validated materials
from public datasets and custom user-defined materials.

Includes materials from Dr. Moema de Alencar Hausen's research (PUCRS).
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Tuple

from pydantic import BaseModel, Field, field_validator


class MaterialType(str, Enum):
    """Types of biomaterials"""
    POLYMER = "polymer"
    CERAMIC = "ceramic"
    METAL = "metal"
    COMPOSITE = "composite"
    NATURAL = "natural"
    HYDROGEL = "hydrogel"


class DegradationType(str, Enum):
    """Degradation mechanisms"""
    HYDROLYTIC = "hydrolytic"
    ENZYMATIC = "enzymatic"
    OXIDATIVE = "oxidative"
    MECHANICAL = "mechanical"
    NON_DEGRADABLE = "non_degradable"


class BiomaterialProperties(BaseModel):
    """Complete biomaterial properties for scaffold analysis and tissue engineering"""
    
    # ==================== IDENTIFICATION ====================
    material_id: str = Field(..., description="Unique identifier")
    name: str = Field(..., description="Material name")
    material_type: MaterialType = Field(..., description="Material classification")
    is_custom: bool = Field(False, description="User-defined material")
    
    # ==================== CHEMICAL COMPOSITION ====================
    chemical_formula: Optional[str] = Field(None, description="Chemical formula")
    molecular_weight: Optional[float] = Field(None, description="Molecular weight (g/mol)")
    composition: Optional[Dict[str, float]] = Field(
        None, 
        description="Composition (e.g., {'PLA': 50, 'PGA': 50} for PLGA 50:50)"
    )
    
    # ==================== PHYSICAL PROPERTIES ====================
    density: Optional[float] = Field(None, ge=0, description="Density (g/cm³)")
    melting_point: Optional[float] = Field(None, description="Melting point (°C)")
    glass_transition: Optional[float] = Field(None, description="Glass transition temp (°C)")
    crystallinity: Optional[float] = Field(None, ge=0, le=100, description="Crystallinity (%)")
    
    # ==================== MECHANICAL PROPERTIES ====================
    youngs_modulus: Optional[float] = Field(None, ge=0, description="Young's modulus (MPa)")
    youngs_modulus_range: Optional[Tuple[float, float]] = Field(
        None, description="Range (min, max) MPa"
    )
    tensile_strength: Optional[float] = Field(None, ge=0, description="Tensile strength (MPa)")
    compressive_strength: Optional[float] = Field(None, ge=0, description="Compressive strength (MPa)")
    elongation_at_break: Optional[float] = Field(None, ge=0, description="Elongation at break (%)")
    poisson_ratio: Optional[float] = Field(None, ge=0, le=0.5, description="Poisson's ratio")
    
    # ==================== DEGRADATION ====================
    degradation_type: Optional[DegradationType] = Field(None, description="Degradation mechanism")
    degradation_rate: Optional[float] = Field(
        None, 
        ge=0, 
        description="Degradation rate (% mass loss per day)"
    )
    half_life_days: Optional[float] = Field(None, ge=0, description="Half-life (days)")
    degradation_products: Optional[List[str]] = Field(
        None, 
        description="Degradation byproducts"
    )
    ph_sensitivity: Optional[Tuple[float, float]] = Field(
        None, 
        description="pH stability range (min, max)"
    )
    
    # ==================== BIOCOMPATIBILITY ====================
    biocompatibility_iso10993: Optional[bool] = Field(
        None, 
        description="ISO 10993 certified"
    )
    fda_approved: Optional[bool] = Field(None, description="FDA approved")
    cytotoxicity: Optional[str] = Field(
        None, 
        description="Cytotoxicity level (none/low/moderate/high)"
    )
    cell_adhesion_score: Optional[float] = Field(
        None, 
        ge=0, 
        le=1, 
        description="Cell adhesion score (0-1)"
    )
    protein_adsorption: Optional[str] = Field(
        None, 
        description="Protein adsorption characteristics"
    )
    
    # ==================== PROCESSING ====================
    processing_methods: Optional[List[str]] = Field(
        None, 
        description="Manufacturing methods (e.g., 3D printing, electrospinning)"
    )
    processing_temperature: Optional[Tuple[float, float]] = Field(
        None, 
        description="Processing temp range (°C)"
    )
    solvent_compatibility: Optional[List[str]] = Field(
        None, 
        description="Compatible solvents"
    )
    sterilization_methods: Optional[List[str]] = Field(
        None, 
        description="Compatible sterilization (autoclave, EtO, gamma)"
    )
    
    # ==================== APPLICATIONS ====================
    recommended_tissues: Optional[List[str]] = Field(
        None, 
        description="Recommended tissue types (bone, skin, cartilage, etc.)"
    )
    contraindicated_tissues: Optional[List[str]] = Field(
        None, 
        description="Not recommended for these tissues"
    )
    clinical_applications: Optional[List[str]] = Field(
        None, 
        description="Clinical use cases"
    )
    
    # ==================== REFERENCES ====================
    references: Optional[List[str]] = Field(
        None, 
        description="DOI/PMID references"
    )
    data_source: Optional[str] = Field(
        None, 
        description="Source (Zenodo, Figshare, literature, custom)"
    )
    validation_status: Optional[str] = Field(
        None, 
        description="Q1 validation status (validated/pending/custom/haussen_validated)"
    )
    
    # ==================== SPECIAL TAGS ====================
    haussen_lab: bool = Field(False, description="Material from Dr. Moema Haussen's research")
    
    # ==================== METADATA ====================
    created_by: Optional[str] = Field(None, description="User who created (for custom)")
    created_at: Optional[str] = Field(None, description="Creation timestamp")
    notes: Optional[str] = Field(None, description="Additional notes")
    
    class Config:
        json_schema_extra = {
            "example": {
                "material_id": "pcl_001",
                "name": "Polycaprolactone (PCL)",
                "material_type": "polymer",
                "is_custom": False,
                "molecular_weight": 80000,
                "density": 1.145,
                "melting_point": 60,
                "youngs_modulus": 400,
                "youngs_modulus_range": (200, 600),
                "degradation_type": "hydrolytic",
                "half_life_days": 730,
                "biocompatibility_iso10993": True,
                "fda_approved": True,
                "recommended_tissues": ["bone", "cartilage"],
                "references": ["doi:10.1016/j.biomaterials.2010.xxx"]
            }
        }


# ==================== VALIDATED BIOMATERIALS CATALOG ====================

VALIDATED_BIOMATERIALS: Dict[str, BiomaterialProperties] = {
    # ==================== STANDARD VALIDATED POLYMERS ====================
    
    "pcl": BiomaterialProperties(
        material_id="pcl_001",
        name="Polycaprolactone (PCL)",
        material_type=MaterialType.POLYMER,
        molecular_weight=80000,
        density=1.145,
        melting_point=60,
        glass_transition=-60,
        crystallinity=50,
        youngs_modulus=400,
        youngs_modulus_range=(200, 600),
        tensile_strength=16,
        elongation_at_break=700,
        degradation_type=DegradationType.HYDROLYTIC,
        half_life_days=730,
        degradation_products=["6-hydroxycaproic acid"],
        biocompatibility_iso10993=True,
        fda_approved=True,
        processing_methods=["3D printing", "electrospinning", "solvent casting"],
        sterilization_methods=["EtO", "gamma", "UV"],
        recommended_tissues=["bone", "cartilage", "ligament"],
        references=[
            "doi:10.1016/j.biomaterials.2010.09.031",
            "PMID:20971506"
        ],
        data_source="Validated literature + Zenodo dataset",
        validation_status="validated"
    ),
    
    "plga_50_50": BiomaterialProperties(
        material_id="plga_5050_001",
        name="PLGA 50:50 (Poly(lactic-co-glycolic acid))",
        material_type=MaterialType.POLYMER,
        composition={"PLA": 50, "PGA": 50},
        molecular_weight=45000,
        density=1.34,
        glass_transition=45,
        youngs_modulus=2000,
        youngs_modulus_range=(1500, 2500),
        tensile_strength=50,
        elongation_at_break=5,
        degradation_type=DegradationType.HYDROLYTIC,
        half_life_days=45,
        degradation_products=["lactic acid", "glycolic acid"],
        ph_sensitivity=(6.0, 8.0),
        biocompatibility_iso10993=True,
        fda_approved=True,
        processing_methods=["3D printing", "electrospinning", "microspheres", "solvent casting"],
        sterilization_methods=["EtO", "gamma"],
        recommended_tissues=["bone", "skin", "soft tissue"],
        clinical_applications=["drug delivery", "sutures", "bone fixation", "tissue engineering"],
        references=["doi:10.1016/j.addr.2012.09.012", "PMID:23000884"],
        data_source="FDA database + Literature",
        validation_status="validated"
    ),
    
    "plga_75_25": BiomaterialProperties(
        material_id="plga_7525_001",
        name="PLGA 75:25",
        material_type=MaterialType.POLYMER,
        composition={"PLA": 75, "PGA": 25},
        molecular_weight=80000,
        density=1.30,
        glass_transition=50,
        youngs_modulus=2500,
        youngs_modulus_range=(2000, 3000),
        tensile_strength=60,
        degradation_type=DegradationType.HYDROLYTIC,
        half_life_days=120,
        degradation_products=["lactic acid", "glycolic acid"],
        biocompatibility_iso10993=True,
        fda_approved=True,
        processing_methods=["3D printing", "electrospinning", "microspheres"],
        sterilization_methods=["EtO", "gamma"],
        recommended_tissues=["bone", "soft tissue"],
        clinical_applications=["long-term drug delivery", "bone scaffolds"],
        references=["doi:10.1016/j.addr.2012.09.012"],
        data_source="FDA database + Literature",
        validation_status="validated"
    ),
    
    "plga_85_15": BiomaterialProperties(
        material_id="plga_8515_001",
        name="PLGA 85:15",
        material_type=MaterialType.POLYMER,
        composition={"PLA": 85, "PGA": 15},
        molecular_weight=100000,
        density=1.27,
        glass_transition=55,
        youngs_modulus=2800,
        youngs_modulus_range=(2500, 3200),
        tensile_strength=70,
        degradation_type=DegradationType.HYDROLYTIC,
        half_life_days=180,
        degradation_products=["lactic acid", "glycolic acid"],
        biocompatibility_iso10993=True,
        fda_approved=True,
        processing_methods=["3D printing", "electrospinning"],
        sterilization_methods=["EtO", "gamma"],
        recommended_tissues=["bone", "cartilage"],
        clinical_applications=["sustained drug release", "orthopedic implants"],
        references=["doi:10.1016/j.addr.2012.09.012"],
        data_source="FDA database",
        validation_status="validated"
    ),
    
    "pla": BiomaterialProperties(
        material_id="pla_001",
        name="Poly(lactic acid) (PLA)",
        material_type=MaterialType.POLYMER,
        molecular_weight=100000,
        density=1.25,
        melting_point=175,
        glass_transition=60,
        crystallinity=37,
        youngs_modulus=3500,
        youngs_modulus_range=(3000, 4000),
        tensile_strength=70,
        elongation_at_break=4,
        degradation_type=DegradationType.HYDROLYTIC,
        half_life_days=365,
        degradation_products=["lactic acid"],
        biocompatibility_iso10993=True,
        fda_approved=True,
        processing_methods=["3D printing (FDM)", "injection molding", "electrospinning"],
        sterilization_methods=["EtO", "gamma"],
        recommended_tissues=["bone", "cartilage"],
        clinical_applications=["bone plates", "screws", "sutures"],
        references=["doi:10.1016/j.biomaterials.2006.08.022"],
        data_source="FDA approved materials",
        validation_status="validated"
    ),
    
    # ==================== CERAMICS ====================
    
    "hydroxyapatite": BiomaterialProperties(
        material_id="ha_001",
        name="Hydroxyapatite (HA)",
        material_type=MaterialType.CERAMIC,
        chemical_formula="Ca10(PO4)6(OH)2",
        density=3.16,
        melting_point=1650,
        youngs_modulus=114000,
        youngs_modulus_range=(80000, 120000),
        compressive_strength=500,
        tensile_strength=50,
        poisson_ratio=0.27,
        degradation_type=DegradationType.NON_DEGRADABLE,
        degradation_rate=0.001,
        biocompatibility_iso10993=True,
        fda_approved=True,
        cell_adhesion_score=0.95,
        processing_methods=["sintering", "sol-gel", "3D printing", "coating"],
        sterilization_methods=["autoclave", "dry heat"],
        recommended_tissues=["bone", "dental"],
        contraindicated_tissues=["soft tissue"],
        clinical_applications=["bone grafts", "dental implants", "coatings"],
        references=["doi:10.1016/j.actbio.2012.06.014"],
        data_source="NIST Materials Database",
        validation_status="validated"
    ),
    
    "beta_tcp": BiomaterialProperties(
        material_id="tcp_001",
        name="β-Tricalcium Phosphate (β-TCP)",
        material_type=MaterialType.CERAMIC,
        chemical_formula="Ca3(PO4)2",
        density=3.07,
        youngs_modulus=45000,
        youngs_modulus_range=(40000, 50000),
        compressive_strength=80,
        degradation_type=DegradationType.NON_DEGRADABLE,
        degradation_rate=0.02,
        biocompatibility_iso10993=True,
        fda_approved=True,
        cell_adhesion_score=0.92,
        processing_methods=["sintering", "3D printing"],
        sterilization_methods=["autoclave", "dry heat"],
        recommended_tissues=["bone"],
        clinical_applications=["bone void fillers", "scaffolds"],
        references=["doi:10.1016/j.biomaterials.2006.01.039"],
        data_source="FDA approved materials",
        validation_status="validated"
    ),
    
    # ==================== METALS ====================
    
    "titanium_ti6al4v": BiomaterialProperties(
        material_id="ti_001",
        name="Titanium Ti6Al4V",
        material_type=MaterialType.METAL,
        composition={"Ti": 90, "Al": 6, "V": 4},
        density=4.43,
        melting_point=1660,
        youngs_modulus=110000,
        youngs_modulus_range=(105000, 115000),
        tensile_strength=900,
        compressive_strength=970,
        elongation_at_break=14,
        poisson_ratio=0.32,
        degradation_type=DegradationType.NON_DEGRADABLE,
        biocompatibility_iso10993=True,
        fda_approved=True,
        processing_methods=["SLM", "EBM", "machining", "casting"],
        sterilization_methods=["autoclave", "dry heat", "gamma"],
        recommended_tissues=["bone", "dental"],
        clinical_applications=["orthopedic implants", "dental implants", "craniofacial"],
        references=["doi:10.1016/j.actbio.2014.09.022", "ASTM F136"],
        data_source="ASTM standards + FDA",
        validation_status="validated"
    ),
    
    # ==================== NATURAL MATERIALS ====================
    
    "collagen_type1": BiomaterialProperties(
        material_id="col1_001",
        name="Collagen Type I",
        material_type=MaterialType.NATURAL,
        molecular_weight=300000,
        density=1.3,
        youngs_modulus=5,
        youngs_modulus_range=(1, 10),
        tensile_strength=7,
        degradation_type=DegradationType.ENZYMATIC,
        half_life_days=14,
        degradation_products=["amino acids", "peptides"],
        biocompatibility_iso10993=True,
        cell_adhesion_score=0.98,
        processing_methods=["freeze-drying", "cross-linking", "electrospinning"],
        sterilization_methods=["EtO", "UV"],
        recommended_tissues=["skin", "tendon", "ligament", "cartilage", "bone"],
        clinical_applications=["wound dressings", "tissue engineering scaffolds"],
        references=["doi:10.1016/j.biomaterials.2019.119334"],
        data_source="Collagen biomaterials database",
        validation_status="validated"
    ),
    
    "chitosan": BiomaterialProperties(
        material_id="chitosan_001",
        name="Chitosan",
        material_type=MaterialType.NATURAL,
        chemical_formula="(C6H11NO4)n",
        molecular_weight=150000,
        density=1.35,
        youngs_modulus=3,
        degradation_type=DegradationType.ENZYMATIC,
        half_life_days=60,
        degradation_products=["glucosamine", "oligosaccharides"],
        biocompatibility_iso10993=True,
        cell_adhesion_score=0.85,
        processing_methods=["solvent casting", "freeze-drying", "electrospinning"],
        sterilization_methods=["UV", "gamma"],
        recommended_tissues=["skin", "cartilage", "bone"],
        clinical_applications=["wound healing", "drug delivery", "scaffolds"],
        references=["doi:10.1016/j.carbpol.2010.12.074"],
        data_source="Natural polymers database",
        validation_status="validated"
    ),
    
    # ==================== COMPOSITES ====================
    
    "ha_pcl_composite": BiomaterialProperties(
        material_id="ha_pcl_001",
        name="Hydroxyapatite/PCL Composite",
        material_type=MaterialType.COMPOSITE,
        composition={"HA": 30, "PCL": 70},
        density=1.5,
        youngs_modulus=1200,
        youngs_modulus_range=(800, 1500),
        tensile_strength=25,
        degradation_type=DegradationType.HYDROLYTIC,
        half_life_days=600,
        degradation_products=["6-hydroxycaproic acid", "calcium phosphate"],
        biocompatibility_iso10993=True,
        cell_adhesion_score=0.94,
        processing_methods=["3D printing", "solvent casting", "electrospinning"],
        sterilization_methods=["EtO", "gamma"],
        recommended_tissues=["bone"],
        clinical_applications=["bone tissue engineering", "load-bearing scaffolds"],
        references=["doi:10.1016/j.biomaterials.2011.03.063"],
        data_source="Composite materials research",
        validation_status="validated"
    ),
}


# ==================== DRA. MOEMA HAUSSEN MATERIALS (PUCRS) ====================

HAUSSEN_LAB_MATERIALS: Dict[str, BiomaterialProperties] = {
    "fibroin_pldla_blend": BiomaterialProperties(
        material_id="fibroin_pldla_haussen_001",
        name="Silk Fibroin/PLDLA Blend (3D Printed)",
        material_type=MaterialType.COMPOSITE,
        composition={"silk_fibroin": 30, "PLDLA": 70},
        density=1.25,
        youngs_modulus=1500,
        youngs_modulus_range=(1000, 2000),
        tensile_strength=45,
        degradation_type=DegradationType.HYDROLYTIC,
        half_life_days=180,
        degradation_products=["amino acids", "lactic acid"],
        biocompatibility_iso10993=True,
        cell_adhesion_score=0.92,
        processing_methods=["3D printing", "FDM", "bioprinting"],
        sterilization_methods=["EtO", "UV"],
        recommended_tissues=["bone"],
        clinical_applications=["bone regeneration", "craniofacial repair", "osteorregeneração experimental"],
        references=[
            "Tese PUCRS 2023 - Osteorregeneração experimental via impressão 3D",
            "Orientação: Dra. Moema de Alencar Hausen"
        ],
        data_source="PUCRS research - Dr. Moema Haussen lab",
        validation_status="haussen_validated",
        haussen_lab=True,
        notes="3D printed scaffolds for bone regeneration in murine models. Blend combines silk fibroin biocompatibility with PLDLA mechanical properties."
    ),
    
    "pdlla_tmc_copolymer": BiomaterialProperties(
        material_id="pdlla_tmc_haussen_002",
        name="Poly(D,L-lactide)-Trimethylene Carbonate Copolymer (PDLLA-TMC)",
        material_type=MaterialType.POLYMER,
        composition={"PDLLA": 70, "TMC": 30},
        density=1.28,
        youngs_modulus=1200,
        youngs_modulus_range=(1000, 1500),
        tensile_strength=35,
        elongation_at_break=450,
        degradation_type=DegradationType.HYDROLYTIC,
        half_life_days=240,
        degradation_products=["lactic acid", "carbonate"],
        biocompatibility_iso10993=True,
        cell_adhesion_score=0.88,
        processing_methods=["solvent casting", "electrospinning", "coating"],
        sterilization_methods=["EtO", "gamma"],
        recommended_tissues=["vascular"],
        clinical_applications=["vascular grafts", "saphenous vein coating", "coronary bypass"],
        references=[
            "Dissertação PUCRS 2022 - Modelo ex vivo de veias safenas humanas",
            "Orientação: Dra. Moema de Alencar Hausen"
        ],
        data_source="PUCRS research - Dr. Moema Haussen lab",
        validation_status="haussen_validated",
        haussen_lab=True,
        notes="Copolymer for vascular tissue engineering. TMC component provides enhanced elasticity compared to pure PLGA. Used with MSCs."
    ),
    
    "alginate_microspheres": BiomaterialProperties(
        material_id="alginate_haussen_003",
        name="Alginate Microspheres (Drug Delivery)",
        material_type=MaterialType.NATURAL,
        chemical_formula="(C6H8O6)n",  # Simplified
        density=1.60,
        youngs_modulus=None,  # Soft hydrogel
        degradation_type=DegradationType.ENZYMATIC,
        half_life_days=7,
        degradation_products=["guluronic acid", "mannuronic acid"],
        biocompatibility_iso10993=True,
        cell_adhesion_score=0.65,
        processing_methods=["ionic gelation", "microencapsulation"],
        sterilization_methods=["filtration", "UV"],
        recommended_tissues=["gastrointestinal"],
        clinical_applications=["drug delivery", "peptic ulcer", "gastric protection"],
        references=[
            "Dissertação PUCRS 2021 - Maytenus ilicifolia em úlcera péptica experimental",
            "Orientação: Dra. Moema de Alencar Hausen"
        ],
        data_source="PUCRS research - Dr. Moema Haussen lab",
        validation_status="haussen_validated",
        haussen_lab=True,
        notes="Microspheres (50-500 μm) for encapsulation of Maytenus ilicifolia. pH-dependent release profile for GI tract."
    ),
    
    "carboapatite_nanoparticles": BiomaterialProperties(
        material_id="carboapatite_haussen_004",
        name="Carbonate-Substituted Hydroxyapatite Nanoparticles (CO₃-HA)",
        material_type=MaterialType.CERAMIC,
        chemical_formula="Ca10(PO4)6(OH)2-xCO3",
        density=3.10,
        youngs_modulus=None,  # Nanoparticles (not bulk)
        degradation_type=DegradationType.NON_DEGRADABLE,
        degradation_rate=0.005,  # Very slow dissolution
        biocompatibility_iso10993=True,
        cell_adhesion_score=0.94,
        processing_methods=["precipitation", "sol-gel", "hydrothermal"],
        sterilization_methods=["autoclave", "dry heat"],
        recommended_tissues=["bone"],
        clinical_applications=["bone regeneration", "scaffold reinforcement", "osteoblast stimulation"],
        references=[
            "Coorientação PUCRS 2012 - Bioatividade in vitro em osteoblastos",
            "Orientação: Dra. Moema de Alencar Hausen"
        ],
        data_source="PUCRS research - Dr. Moema Haussen lab",
        validation_status="haussen_validated",
        haussen_lab=True,
        notes="Nanoparticles (<100 nm) with enhanced bioactivity vs pure HA. Carbonate substitution mimics natural bone mineral."
    ),
    
    "zincoapatite_nanoparticles": BiomaterialProperties(
        material_id="zincoapatite_haussen_005",
        name="Zinc-Substituted Hydroxyapatite Nanoparticles (Zn-HA)",
        material_type=MaterialType.CERAMIC,
        chemical_formula="Ca10-xZnx(PO4)6(OH)2",
        density=3.15,
        youngs_modulus=None,  # Nanoparticles
        degradation_type=DegradationType.NON_DEGRADABLE,
        degradation_rate=0.008,  # Slightly faster than HA due to Zn
        biocompatibility_iso10993=True,
        cell_adhesion_score=0.96,
        processing_methods=["precipitation", "sol-gel", "ion exchange"],
        sterilization_methods=["autoclave", "dry heat"],
        recommended_tissues=["bone"],
        clinical_applications=["bone regeneration", "antibacterial scaffolds", "osteoblast proliferation"],
        references=[
            "Coorientação PUCRS 2012 - Bioatividade in vitro em osteoblastos",
            "Orientação: Dra. Moema de Alencar Hausen"
        ],
        data_source="PUCRS research - Dr. Moema Haussen lab",
        validation_status="haussen_validated",
        haussen_lab=True,
        notes="Zinc-doped HA with antibacterial properties. Zn stimulates osteoblast proliferation and mineralization."
    ),
    
    "polyurethane_cartilage": BiomaterialProperties(
        material_id="polyurethane_haussen_006",
        name="Polyurethane Scaffold for Cartilage (PU)",
        material_type=MaterialType.POLYMER,
        density=1.20,
        youngs_modulus=25,
        youngs_modulus_range=(10, 50),
        compressive_strength=8,
        elongation_at_break=600,
        degradation_type=DegradationType.HYDROLYTIC,
        half_life_days=365,
        degradation_products=["polyols", "isocyanates"],
        biocompatibility_iso10993=True,
        cell_adhesion_score=0.82,
        processing_methods=["foam casting", "3D printing", "electrospinning"],
        sterilization_methods=["EtO", "gamma"],
        recommended_tissues=["cartilage"],
        clinical_applications=["cartilage repair", "bioreactor culture", "MSC differentiation"],
        references=[
            "Coorientação PUCRS 2020 - MSCs em condrócitos via biorreator",
            "Orientação: Dra. Moema de Alencar Hausen"
        ],
        data_source="PUCRS research - Dr. Moema Haussen lab",
        validation_status="haussen_validated",
        haussen_lab=True,
        notes="Elastic scaffold for cartilage TE. Used in bioreactor with dynamic/mechanical forces for MSC→chondrocyte differentiation."
    ),
    
    "plla_ha_dermal": BiomaterialProperties(
        material_id="plla_ha_haussen_007",
        name="Poly(L-lactide) + Hydroxyapatite (Dermal Biostimulation)",
        material_type=MaterialType.COMPOSITE,
        composition={"PLLA": 80, "HA": 20},
        density=1.45,
        youngs_modulus=2500,
        youngs_modulus_range=(2000, 3000),
        tensile_strength=55,
        degradation_type=DegradationType.HYDROLYTIC,
        half_life_days=540,  # 18 months
        degradation_products=["lactic acid", "calcium phosphate"],
        biocompatibility_iso10993=True,
        fda_approved=True,  # PLLA fillers are FDA approved
        cell_adhesion_score=0.88,
        processing_methods=["injection", "microsphere fabrication"],
        sterilization_methods=["EtO", "gamma"],
        recommended_tissues=["skin"],
        clinical_applications=["skin rejuvenation", "dermal biostimulation", "wrinkle treatment"],
        references=[
            "Orientação PUCRS - Bioestimulação comparativa PLLA vs HA em matriz dérmica",
            "Orientação: Dra. Moema de Alencar Hausen"
        ],
        data_source="PUCRS research - Dr. Moema Haussen lab",
        validation_status="haussen_validated",
        haussen_lab=True,
        notes="Injectable composite for facial rejuvenation. PLLA stimulates neocollagenesis, HA provides immediate volume."
    ),
    
    "nylon_chlorhexidine": BiomaterialProperties(
        material_id="nylon_chlorhex_haussen_008",
        name="Chlorhexidine-Functionalized Nylon Sutures",
        material_type=MaterialType.POLYMER,
        chemical_formula="(C6H11NO)n + C22H30Cl2N10",  # Nylon + Chlorhexidine
        density=1.14,
        youngs_modulus=2500,
        tensile_strength=80,
        elongation_at_break=30,
        degradation_type=DegradationType.NON_DEGRADABLE,  # Nylon is non-absorbable
        biocompatibility_iso10993=True,
        processing_methods=["coating", "surface functionalization", "dip coating"],
        sterilization_methods=["EtO", "gamma"],
        recommended_tissues=["skin"],
        clinical_applications=["antimicrobial sutures", "surgical wound closure", "SSI prophylaxis"],
        references=[
            "Orientação PUCRS - Funcionalização de fios de nylon como profilática cirúrgica",
            "Orientação: Dra. Moema de Alencar Hausen"
        ],
        data_source="PUCRS research - Dr. Moema Haussen lab",
        validation_status="haussen_validated",
        haussen_lab=True,
        notes="Antimicrobial sutures for surgical site infection (SSI) prophylaxis. Chlorhexidine provides broad-spectrum coverage."
    ),
    
    "capsaicin_delivery_system": BiomaterialProperties(
        material_id="capsaicin_system_haussen_009",
        name="Capsaicin Continuous Release System (Natural Biomaterials)",
        material_type=MaterialType.NATURAL,
        density=1.30,
        degradation_type=DegradationType.ENZYMATIC,
        half_life_days=14,
        biocompatibility_iso10993=True,
        processing_methods=["encapsulation", "hydrogel formation", "patch fabrication"],
        sterilization_methods=["filtration", "UV"],
        recommended_tissues=["peripheral nerve"],
        clinical_applications=["neuropathic pain", "postherpetic neuralgia", "TRPV1 desensitization"],
        references=[
            "Orientação PUCRS - Sistemas de liberação contínua de capsaicina para dor neuropática",
            "Orientação: Dra. Moema de Alencar Hausen"
        ],
        data_source="PUCRS research - Dr. Moema Haussen lab",
        validation_status="haussen_validated",
        haussen_lab=True,
        notes="Natural biomaterial-based delivery system for capsaicin. Provides sustained analgesic effect via TRPV1 agonism."
    ),
    
    "collagen_alginate_burn": BiomaterialProperties(
        material_id="collagen_alginate_haussen_010",
        name="Collagen/Alginate Composite for Burn Wounds",
        material_type=MaterialType.COMPOSITE,
        composition={"collagen": 60, "alginate": 40},
        density=1.35,
        youngs_modulus=5,
        degradation_type=DegradationType.ENZYMATIC,
        half_life_days=21,
        degradation_products=["amino acids", "peptides", "guluronic acid"],
        biocompatibility_iso10993=True,
        cell_adhesion_score=0.95,
        processing_methods=["freeze-drying", "membrane casting", "hydrogel"],
        sterilization_methods=["EtO", "gamma irradiation"],
        recommended_tissues=["skin"],
        clinical_applications=["3rd degree burns", "wound dressing", "skin regeneration"],
        references=[
            "Orientação PUCRS - Implantes para recuperação de pele queimada (3º grau)",
            "Orientação: Dra. Moema de Alencar Hausen"
        ],
        data_source="PUCRS research - Dr. Moema Haussen lab",
        validation_status="haussen_validated",
        haussen_lab=True,
        notes="Composite membrane for severe burn treatment. Collagen promotes cell migration, alginate provides moisture control."
    ),
    
    "uc_mscs_scaffold": BiomaterialProperties(
        material_id="uc_mscs_haussen_011",
        name="Umbilical Cord MSCs Delivery System",
        material_type=MaterialType.HYDROGEL,
        density=1.05,
        degradation_type=DegradationType.ENZYMATIC,
        half_life_days=30,
        biocompatibility_iso10993=True,
        cell_adhesion_score=0.98,
        processing_methods=["hydrogel encapsulation", "intra-articular injection"],
        sterilization_methods=["filtration"],
        recommended_tissues=["cartilage"],
        clinical_applications=["chronic joint pain", "osteoarthritis", "cartilage degeneration"],
        references=[
            "Orientação PUCRS - Células-tronco de cordão umbilical para dor crônica articular",
            "Orientação: Dra. Moema de Alencar Hausen"
        ],
        data_source="PUCRS research - Dr. Moema Haussen lab",
        validation_status="haussen_validated",
        haussen_lab=True,
        notes="UC-MSCs in hydrogel carrier for OA treatment. Paracrine anti-inflammatory effects and trophic factor secretion."
    ),
}

# Merge Haussen materials into validated catalog
VALIDATED_BIOMATERIALS.update(HAUSSEN_LAB_MATERIALS)

