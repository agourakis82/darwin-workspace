# Sistema de Catálogo de Biomateriais

## Visão Geral

Sistema para gerenciar propriedades de biomateriais com:
- **Biblioteca pré-configurada** de biomateriais validados (datasets públicos)
- **Biomateriais custom** com formulário completo de propriedades
- **Validação Q1** contra literatura científica
- **Integração com pipeline de análise**

---

## Arquitetura

```
┌─────────────────────────────────────────────────────────────┐
│              BIOMATERIALS CATALOG SYSTEM                     │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────────┐    ┌─────────────────────────┐   │
│  │  Public Datasets     │    │   Custom Materials      │   │
│  │  (Validated Q1)      │    │   (User-defined)        │   │
│  ├──────────────────────┤    ├─────────────────────────┤   │
│  │ • PCL                │    │ • Material Name         │   │
│  │ • PLGA (50:50)       │    │ • Chemical Composition  │   │
│  │ • Hydroxyapatite     │    │ • Degradation Profile   │   │
│  │ • Collagen Type I    │    │ • Mechanical Properties │   │
│  │ • Chitosan           │    │ • Biocompatibility      │   │
│  │ • PEEK               │    │ • Processing Parameters │   │
│  │ • Titanium           │    │ • References            │   │
│  └──────────────────────┘    └─────────────────────────┘   │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │         Material Properties Database                 │   │
│  │  • Physical  • Chemical  • Mechanical  • Biological  │   │
│  └──────────────────────────────────────────────────────┘   │
│                            ↓                                 │
│  ┌──────────────────────────────────────────────────────┐   │
│  │      Integration with Analysis Pipeline              │   │
│  │  MicroCT → KEC → GNN → Predictions (material-aware)  │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## Estrutura de Dados: MaterialProperties

### Pydantic Model

```python
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from enum import Enum

class MaterialType(str, Enum):
    """Tipos de biomateriais"""
    POLYMER = "polymer"
    CERAMIC = "ceramic"
    METAL = "metal"
    COMPOSITE = "composite"
    NATURAL = "natural"
    HYDROGEL = "hydrogel"

class DegradationType(str, Enum):
    """Mecanismo de degradação"""
    HYDROLYTIC = "hydrolytic"
    ENZYMATIC = "enzymatic"
    OXIDATIVE = "oxidative"
    MECHANICAL = "mechanical"
    NON_DEGRADABLE = "non_degradable"

class BiomaterialProperties(BaseModel):
    """Propriedades completas de um biomaterial"""
    
    # ==================== IDENTIFICAÇÃO ====================
    material_id: str = Field(..., description="Unique identifier")
    name: str = Field(..., description="Material name")
    material_type: MaterialType = Field(..., description="Material classification")
    is_custom: bool = Field(False, description="User-defined material")
    
    # ==================== COMPOSIÇÃO QUÍMICA ====================
    chemical_formula: Optional[str] = Field(None, description="Chemical formula")
    molecular_weight: Optional[float] = Field(None, description="Molecular weight (g/mol)")
    composition: Optional[Dict[str, float]] = Field(
        None, 
        description="Composition (e.g., {'PLA': 50, 'PGA': 50} for PLGA 50:50)"
    )
    
    # ==================== PROPRIEDADES FÍSICAS ====================
    density: Optional[float] = Field(None, ge=0, description="Density (g/cm³)")
    melting_point: Optional[float] = Field(None, description="Melting point (°C)")
    glass_transition: Optional[float] = Field(None, description="Glass transition temp (°C)")
    crystallinity: Optional[float] = Field(None, ge=0, le=100, description="Crystallinity (%)")
    
    # ==================== PROPRIEDADES MECÂNICAS ====================
    youngs_modulus: Optional[float] = Field(None, ge=0, description="Young's modulus (MPa)")
    youngs_modulus_range: Optional[tuple[float, float]] = Field(
        None, description="Range (min, max) MPa"
    )
    tensile_strength: Optional[float] = Field(None, ge=0, description="Tensile strength (MPa)")
    compressive_strength: Optional[float] = Field(None, ge=0, description="Compressive strength (MPa)")
    elongation_at_break: Optional[float] = Field(None, ge=0, description="Elongation at break (%)")
    poisson_ratio: Optional[float] = Field(None, ge=0, le=0.5, description="Poisson's ratio")
    
    # ==================== DEGRADAÇÃO ====================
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
    ph_sensitivity: Optional[tuple[float, float]] = Field(
        None, 
        description="pH stability range (min, max)"
    )
    
    # ==================== BIOCOMPATIBILIDADE ====================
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
    
    # ==================== PROCESSAMENTO ====================
    processing_methods: Optional[List[str]] = Field(
        None, 
        description="Manufacturing methods (e.g., 3D printing, electrospinning)"
    )
    processing_temperature: Optional[tuple[float, float]] = Field(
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
    
    # ==================== APLICAÇÕES ====================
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
    
    # ==================== REFERÊNCIAS ====================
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
        description="Q1 validation status (validated/pending/custom)"
    )
    
    # ==================== METADADOS ====================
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
```

---

## Biblioteca de Biomateriais Pré-configurados

### Catálogo Inicial (Validado Q1)

```python
VALIDATED_BIOMATERIALS = {
    # ==================== POLÍMEROS ====================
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
        half_life_days=730,  # ~2 years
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
        degradation_type=DegradationType.HYDROLYTIC,
        half_life_days=45,  # ~1.5 months
        degradation_products=["lactic acid", "glycolic acid"],
        ph_sensitivity=(6.0, 8.0),
        biocompatibility_iso10993=True,
        fda_approved=True,
        processing_methods=["3D printing", "electrospinning", "microspheres"],
        sterilization_methods=["EtO", "gamma"],
        recommended_tissues=["bone", "skin", "soft tissue"],
        references=["doi:10.1016/j.addr.2012.09.012"],
        data_source="FDA database + Literature",
        validation_status="validated"
    ),
    
    # ==================== CERÂMICOS ====================
    "hydroxyapatite": BiomaterialProperties(
        material_id="hap_001",
        name="Hydroxyapatite (HA)",
        material_type=MaterialType.CERAMIC,
        chemical_formula="Ca10(PO4)6(OH)2",
        density=3.16,
        melting_point=1650,
        youngs_modulus=114000,
        youngs_modulus_range=(80000, 120000),
        compressive_strength=500,
        degradation_type=DegradationType.NON_DEGRADABLE,
        degradation_rate=0.001,  # Very slow dissolution
        biocompatibility_iso10993=True,
        fda_approved=True,
        cell_adhesion_score=0.95,
        processing_methods=["sintering", "sol-gel", "3D printing"],
        sterilization_methods=["autoclave", "dry heat"],
        recommended_tissues=["bone", "dental"],
        contraindicated_tissues=["soft tissue"],
        references=["doi:10.1016/j.actbio.2012.06.014"],
        data_source="NIST Materials Database",
        validation_status="validated"
    ),
    
    # ==================== NATURAIS ====================
    "collagen_type1": BiomaterialProperties(
        material_id="col1_001",
        name="Collagen Type I",
        material_type=MaterialType.NATURAL,
        molecular_weight=300000,
        density=1.3,
        youngs_modulus=5,
        youngs_modulus_range=(1, 10),
        degradation_type=DegradationType.ENZYMATIC,
        half_life_days=14,  # Highly variable
        degradation_products=["amino acids", "peptides"],
        biocompatibility_iso10993=True,
        cell_adhesion_score=0.98,
        processing_methods=["freeze-drying", "cross-linking", "electrospinning"],
        sterilization_methods=["EtO", "UV"],
        recommended_tissues=["skin", "tendon", "ligament", "cartilage"],
        references=["doi:10.1016/j.biomaterials.2019.119334"],
        data_source="Collagen biomaterials database",
        validation_status="validated"
    ),
    
    # ==================== METAIS ====================
    "titanium_ti6al4v": BiomaterialProperties(
        material_id="ti_001",
        name="Titanium Ti6Al4V",
        material_type=MaterialType.METAL,
        composition={"Ti": 90, "Al": 6, "V": 4},
        density=4.43,
        melting_point=1660,
        youngs_modulus=110000,
        tensile_strength=900,
        degradation_type=DegradationType.NON_DEGRADABLE,
        biocompatibility_iso10993=True,
        fda_approved=True,
        processing_methods=["SLM", "EBM", "machining"],
        sterilization_methods=["autoclave", "dry heat", "gamma"],
        recommended_tissues=["bone", "dental"],
        clinical_applications=["orthopedic implants", "dental implants"],
        references=["doi:10.1016/j.actbio.2014.09.022"],
        data_source="ASTM standards + FDA",
        validation_status="validated"
    ),
}
```

---

## Backend Implementation

### 1. BiomaterialsCatalogService

```python
# darwin/backend/kec_unified_api/app/plugins/biomaterials/services/biomaterials_catalog.py

from typing import List, Dict, Optional
from pathlib import Path
import json
from loguru import logger

from ..models.biomaterial_properties import BiomaterialProperties, VALIDATED_BIOMATERIALS

class BiomaterialsCatalogService:
    """
    Service for managing biomaterials catalog
    
    Features:
    - Load validated biomaterials from public datasets
    - Create/edit/delete custom biomaterials
    - Search and filter materials
    - Export material properties for analysis
    """
    
    def __init__(self, custom_materials_db_path: Optional[Path] = None):
        self.custom_db_path = custom_materials_db_path or Path("data/custom_biomaterials.json")
        self.validated_materials = VALIDATED_BIOMATERIALS.copy()
        self.custom_materials: Dict[str, BiomaterialProperties] = {}
        
        self._load_custom_materials()
        logger.info(f"Biomaterials Catalog initialized: "
                   f"{len(self.validated_materials)} validated, "
                   f"{len(self.custom_materials)} custom")
    
    # ==================== VALIDATED MATERIALS ====================
    
    def get_validated_material(self, material_id: str) -> Optional[BiomaterialProperties]:
        """Get a validated biomaterial by ID"""
        return self.validated_materials.get(material_id)
    
    def list_validated_materials(
        self,
        material_type: Optional[str] = None,
        tissue_type: Optional[str] = None
    ) -> List[BiomaterialProperties]:
        """List all validated biomaterials with optional filters"""
        materials = list(self.validated_materials.values())
        
        if material_type:
            materials = [m for m in materials if m.material_type == material_type]
        
        if tissue_type:
            materials = [
                m for m in materials 
                if m.recommended_tissues and tissue_type in m.recommended_tissues
            ]
        
        return materials
    
    # ==================== CUSTOM MATERIALS ====================
    
    def create_custom_material(
        self,
        material_data: Dict,
        user_id: Optional[str] = None
    ) -> BiomaterialProperties:
        """Create a new custom biomaterial"""
        from datetime import datetime
        
        # Ensure custom flag and metadata
        material_data["is_custom"] = True
        material_data["created_by"] = user_id
        material_data["created_at"] = datetime.now().isoformat()
        material_data["validation_status"] = "custom"
        
        # Create material
        material = BiomaterialProperties(**material_data)
        
        # Store
        self.custom_materials[material.material_id] = material
        self._save_custom_materials()
        
        logger.info(f"Created custom material: {material.name} ({material.material_id})")
        return material
    
    def update_custom_material(
        self,
        material_id: str,
        updates: Dict
    ) -> BiomaterialProperties:
        """Update an existing custom biomaterial"""
        if material_id not in self.custom_materials:
            raise ValueError(f"Custom material {material_id} not found")
        
        material = self.custom_materials[material_id]
        
        # Update fields
        for key, value in updates.items():
            if hasattr(material, key):
                setattr(material, key, value)
        
        self._save_custom_materials()
        logger.info(f"Updated custom material: {material_id}")
        return material
    
    def delete_custom_material(self, material_id: str) -> bool:
        """Delete a custom biomaterial"""
        if material_id in self.custom_materials:
            del self.custom_materials[material_id]
            self._save_custom_materials()
            logger.info(f"Deleted custom material: {material_id}")
            return True
        return False
    
    def get_custom_material(self, material_id: str) -> Optional[BiomaterialProperties]:
        """Get a custom biomaterial by ID"""
        return self.custom_materials.get(material_id)
    
    def list_custom_materials(self) -> List[BiomaterialProperties]:
        """List all custom biomaterials"""
        return list(self.custom_materials.values())
    
    # ==================== UNIFIED ACCESS ====================
    
    def get_material(self, material_id: str) -> Optional[BiomaterialProperties]:
        """Get any material (validated or custom)"""
        return (
            self.validated_materials.get(material_id) or
            self.custom_materials.get(material_id)
        )
    
    def list_all_materials(
        self,
        material_type: Optional[str] = None,
        tissue_type: Optional[str] = None,
        include_custom: bool = True
    ) -> List[BiomaterialProperties]:
        """List all materials with filters"""
        materials = list(self.validated_materials.values())
        
        if include_custom:
            materials.extend(self.custom_materials.values())
        
        # Apply filters
        if material_type:
            materials = [m for m in materials if m.material_type == material_type]
        
        if tissue_type:
            materials = [
                m for m in materials
                if m.recommended_tissues and tissue_type in m.recommended_tissues
            ]
        
        return materials
    
    # ==================== SEARCH ====================
    
    def search_materials(
        self,
        query: str,
        include_custom: bool = True
    ) -> List[BiomaterialProperties]:
        """Search materials by name or ID"""
        query_lower = query.lower()
        materials = self.list_all_materials(include_custom=include_custom)
        
        return [
            m for m in materials
            if query_lower in m.name.lower() or query_lower in m.material_id.lower()
        ]
    
    # ==================== PERSISTENCE ====================
    
    def _load_custom_materials(self):
        """Load custom materials from JSON file"""
        if self.custom_db_path.exists():
            try:
                with open(self.custom_db_path, 'r') as f:
                    data = json.load(f)
                
                for material_id, material_data in data.items():
                    self.custom_materials[material_id] = BiomaterialProperties(**material_data)
                
                logger.info(f"Loaded {len(self.custom_materials)} custom materials")
            except Exception as e:
                logger.error(f"Error loading custom materials: {e}")
    
    def _save_custom_materials(self):
        """Save custom materials to JSON file"""
        try:
            self.custom_db_path.parent.mkdir(parents=True, exist_ok=True)
            
            data = {
                material_id: material.model_dump()
                for material_id, material in self.custom_materials.items()
            }
            
            with open(self.custom_db_path, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.debug(f"Saved {len(self.custom_materials)} custom materials")
        except Exception as e:
            logger.error(f"Error saving custom materials: {e}")
```

### 2. FastAPI Routers

```python
# darwin/backend/kec_unified_api/app/plugins/biomaterials/routers/materials_catalog.py

from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional

from ..services.biomaterials_catalog import BiomaterialsCatalogService
from ..models.biomaterial_properties import BiomaterialProperties

router = APIRouter(prefix="/biomaterials/catalog", tags=["Biomaterials Catalog"])

# Dependency injection
def get_catalog_service() -> BiomaterialsCatalogService:
    return BiomaterialsCatalogService()

# ==================== VALIDATED MATERIALS ====================

@router.get("/validated", response_model=List[BiomaterialProperties])
async def list_validated_materials(
    material_type: Optional[str] = None,
    tissue_type: Optional[str] = None,
    service: BiomaterialsCatalogService = Depends(get_catalog_service)
):
    """List all validated biomaterials from public datasets"""
    return service.list_validated_materials(material_type, tissue_type)

@router.get("/validated/{material_id}", response_model=BiomaterialProperties)
async def get_validated_material(
    material_id: str,
    service: BiomaterialsCatalogService = Depends(get_catalog_service)
):
    """Get a specific validated biomaterial"""
    material = service.get_validated_material(material_id)
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    return material

# ==================== CUSTOM MATERIALS ====================

@router.post("/custom", response_model=BiomaterialProperties)
async def create_custom_material(
    material_data: dict,
    user_id: Optional[str] = None,
    service: BiomaterialsCatalogService = Depends(get_catalog_service)
):
    """Create a new custom biomaterial"""
    try:
        return service.create_custom_material(material_data, user_id)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.put("/custom/{material_id}", response_model=BiomaterialProperties)
async def update_custom_material(
    material_id: str,
    updates: dict,
    service: BiomaterialsCatalogService = Depends(get_catalog_service)
):
    """Update an existing custom biomaterial"""
    try:
        return service.update_custom_material(material_id, updates)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.delete("/custom/{material_id}")
async def delete_custom_material(
    material_id: str,
    service: BiomaterialsCatalogService = Depends(get_catalog_service)
):
    """Delete a custom biomaterial"""
    success = service.delete_custom_material(material_id)
    if not success:
        raise HTTPException(status_code=404, detail="Material not found")
    return {"message": "Material deleted successfully"}

@router.get("/custom", response_model=List[BiomaterialProperties])
async def list_custom_materials(
    service: BiomaterialsCatalogService = Depends(get_catalog_service)
):
    """List all custom biomaterials"""
    return service.list_custom_materials()

# ==================== UNIFIED ====================

@router.get("/all", response_model=List[BiomaterialProperties])
async def list_all_materials(
    material_type: Optional[str] = None,
    tissue_type: Optional[str] = None,
    include_custom: bool = True,
    service: BiomaterialsCatalogService = Depends(get_catalog_service)
):
    """List all materials (validated + custom)"""
    return service.list_all_materials(material_type, tissue_type, include_custom)

@router.get("/search", response_model=List[BiomaterialProperties])
async def search_materials(
    q: str,
    include_custom: bool = True,
    service: BiomaterialsCatalogService = Depends(get_catalog_service)
):
    """Search materials by name or ID"""
    return service.search_materials(q, include_custom)

@router.get("/{material_id}", response_model=BiomaterialProperties)
async def get_material(
    material_id: str,
    service: BiomaterialsCatalogService = Depends(get_catalog_service)
):
    """Get any material (validated or custom)"""
    material = service.get_material(material_id)
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    return material
```

---

## Frontend: Material Selection UI

### Dashboard Component

```python
# darwin/frontend/components/MaterialSelector.tsx (React) or .py (Dash)

# Dash/Plotly version:
import dash
from dash import dcc, html, callback, Input, Output, State
import dash_bootstrap_components as dbc

def create_material_selector():
    return html.Div([
        html.H3("📦 Select Biomaterial"),
        
        # ==================== TAB SELECTOR ====================
        dcc.Tabs(id="material-tabs", value="validated", children=[
            dcc.Tab(label="✅ Validated Materials (Q1 Datasets)", value="validated"),
            dcc.Tab(label="➕ Custom Material", value="custom")
        ]),
        
        # ==================== VALIDATED MATERIALS TAB ====================
        html.Div(id="validated-materials-content", children=[
            # Filters
            html.Div([
                dcc.Dropdown(
                    id="material-type-filter",
                    options=[
                        {"label": "Polymers", "value": "polymer"},
                        {"label": "Ceramics", "value": "ceramic"},
                        {"label": "Metals", "value": "metal"},
                        {"label": "Natural", "value": "natural"},
                        {"label": "All", "value": "all"}
                    ],
                    value="all",
                    placeholder="Filter by type"
                ),
                dcc.Dropdown(
                    id="tissue-type-filter",
                    options=[
                        {"label": "Bone", "value": "bone"},
                        {"label": "Skin", "value": "skin"},
                        {"label": "Cartilage", "value": "cartilage"},
                        {"label": "All", "value": "all"}
                    ],
                    value="all",
                    placeholder="Filter by tissue"
                )
            ], style={"display": "flex", "gap": "10px"}),
            
            # Material grid
            html.Div(id="material-grid", children=[
                # Material cards loaded dynamically
            ])
        ]),
        
        # ==================== CUSTOM MATERIAL TAB ====================
        html.Div(id="custom-material-content", children=[
            html.H4("Create Custom Biomaterial"),
            
            # Form fields
            dbc.Form([
                # Basic info
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Material Name *"),
                        dbc.Input(id="custom-name", type="text", required=True)
                    ]),
                    dbc.Col([
                        dbc.Label("Material Type *"),
                        dcc.Dropdown(
                            id="custom-type",
                            options=[
                                {"label": "Polymer", "value": "polymer"},
                                {"label": "Ceramic", "value": "ceramic"},
                                {"label": "Metal", "value": "metal"},
                                {"label": "Composite", "value": "composite"},
                                {"label": "Natural", "value": "natural"},
                                {"label": "Hydrogel", "value": "hydrogel"}
                            ]
                        )
                    ])
                ]),
                
                # Chemical properties
                html.Hr(),
                html.H5("Chemical Properties"),
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Chemical Formula"),
                        dbc.Input(id="custom-formula", type="text")
                    ]),
                    dbc.Col([
                        dbc.Label("Molecular Weight (g/mol)"),
                        dbc.Input(id="custom-mw", type="number")
                    ])
                ]),
                
                # Mechanical properties
                html.Hr(),
                html.H5("Mechanical Properties"),
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Young's Modulus (MPa)"),
                        dbc.Input(id="custom-youngs", type="number")
                    ]),
                    dbc.Col([
                        dbc.Label("Tensile Strength (MPa)"),
                        dbc.Input(id="custom-tensile", type="number")
                    ])
                ]),
                
                # Degradation
                html.Hr(),
                html.H5("Degradation Profile"),
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Degradation Type"),
                        dcc.Dropdown(
                            id="custom-degradation-type",
                            options=[
                                {"label": "Hydrolytic", "value": "hydrolytic"},
                                {"label": "Enzymatic", "value": "enzymatic"},
                                {"label": "Oxidative", "value": "oxidative"},
                                {"label": "Non-degradable", "value": "non_degradable"}
                            ]
                        )
                    ]),
                    dbc.Col([
                        dbc.Label("Half-life (days)"),
                        dbc.Input(id="custom-halflife", type="number")
                    ])
                ]),
                
                # Biocompatibility
                html.Hr(),
                html.H5("Biocompatibility"),
                dbc.Row([
                    dbc.Col([
                        dbc.Checkbox(id="custom-iso10993", label="ISO 10993 Certified")
                    ]),
                    dbc.Col([
                        dbc.Checkbox(id="custom-fda", label="FDA Approved")
                    ])
                ]),
                
                # Applications
                html.Hr(),
                html.H5("Applications"),
                dbc.Label("Recommended Tissues"),
                dcc.Dropdown(
                    id="custom-tissues",
                    options=[
                        {"label": "Bone", "value": "bone"},
                        {"label": "Skin", "value": "skin"},
                        {"label": "Cartilage", "value": "cartilage"},
                        {"label": "Tendon/Ligament", "value": "tendon"},
                        {"label": "Nerve", "value": "nerve"},
                        {"label": "Vascular", "value": "vascular"}
                    ],
                    multi=True
                ),
                
                # References
                html.Hr(),
                html.H5("References & Notes"),
                dbc.Textarea(id="custom-references", placeholder="DOI, PMID, or notes"),
                
                # Submit
                html.Br(),
                dbc.Button("💾 Save Custom Material", id="save-custom-btn", color="primary")
            ])
        ], style={"display": "none"}),  # Hidden by default
        
        # ==================== SELECTED MATERIAL DISPLAY ====================
        html.Hr(),
        html.Div(id="selected-material-display", children=[
            html.H4("Selected Material: None"),
            html.Div(id="material-properties-summary")
        ])
    ])


# Callbacks for interactivity
@callback(
    Output("validated-materials-content", "style"),
    Output("custom-material-content", "style"),
    Input("material-tabs", "value")
)
def toggle_tabs(active_tab):
    if active_tab == "validated":
        return {"display": "block"}, {"display": "none"}
    else:
        return {"display": "none"}, {"display": "block"}

@callback(
    Output("material-grid", "children"),
    Input("material-type-filter", "value"),
    Input("tissue-type-filter", "value")
)
def load_validated_materials(material_type, tissue_type):
    # Fetch from API
    # Return material cards
    pass
```

---

## Integração com Pipeline de Análise

### Material-Aware Predictions

```python
# Ao rodar análise, usar propriedades do material

async def analyze_scaffold_complete(
    microct_image: np.ndarray,
    material_id: str,  # ← Material selecionado
    tissue_type: str = "bone"
):
    # 1. Get material properties
    catalog = BiomaterialsCatalogService()
    material = catalog.get_material(material_id)
    
    if not material:
        raise ValueError(f"Material {material_id} not found")
    
    # 2. Run analysis
    microct_data, pore_network = process_microct(microct_image)
    kec_metrics = await analyze_kec(pore_network.graph)
    
    # 3. Material-aware predictions
    gnn_predictions = await predict_mechanical_properties(
        pore_network.graph,
        microct_data,
        material_properties=material  # ← Use material data
    )
    
    # 4. Degradation-aware predictions
    if material.degradation_type != DegradationType.NON_DEGRADABLE:
        degradation_profile = predict_scaffold_degradation(
            scaffold_geometry=microct_data,
            material=material  # ← Use degradation kinetics
        )
    
    # 5. Tissue compatibility check
    compatibility_score = evaluate_tissue_compatibility(
        tissue_type=tissue_type,
        material=material,
        scaffold_metrics=kec_metrics
    )
    
    return ScaffoldAnalysisResult(
        material_info=material,
        compatibility_score=compatibility_score,
        ...
    )
```

---

## Próximos Passos

1. **Criar Pydantic models** (`biomaterial_properties.py`)
2. **Implementar BiomaterialsCatalogService** com CRUD
3. **Criar FastAPI routers** para API REST
4. **Frontend: Material Selector** (Dash ou React)
5. **Integrar com pipeline de análise** (material-aware predictions)
6. **Validação Q1**: Comparar materiais custom vs validados
7. **Expandir catálogo**: Adicionar mais materiais de datasets públicos

---

## Datasets Públicos para Validação

### Fontes de Dados de Biomateriais:

1. **MatWeb** - http://www.matweb.com/
   - Database de propriedades mecânicas

2. **NIST Materials Database**
   - Propriedades certificadas

3. **Zenodo Biomaterials**
   - Datasets de scaffolds caracterizados

4. **FDA Device Database**
   - Materiais aprovados para uso clínico

5. **PubChem**
   - Propriedades químicas de polímeros

6. **Literature Mining**
   - Extrair propriedades de papers Q1




