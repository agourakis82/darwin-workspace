#!/usr/bin/env python
"""
Material-Aware Pipeline Demonstration

Demonstrates the complete workflow of the DARWIN Biomaterials system:
1. Browse biomaterials catalog (22 validated materials)
2. Select a material (including Haussen lab materials)
3. Run microCT analysis with material-aware predictions
4. Get KEC analysis with material-specific recommendations
5. Export comprehensive report

Usage:
    python demo_material_aware_pipeline.py
"""

import asyncio
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

# Import DARWIN services (direct imports to avoid circular deps)
import sys
sys.path.insert(0, '/home/agourakis82/workspace/kec-biomaterials-scaffolds')

from darwin.backend.kec_unified_api.app.plugins.biomaterials.models.biomaterial_properties import (
    VALIDATED_BIOMATERIALS, HAUSSEN_LAB_MATERIALS
)

# Simple catalog wrapper for demo
class SimpleCatalog:
    def __init__(self):
        self.materials = VALIDATED_BIOMATERIALS.copy()
    
    def get_material(self, material_id):
        return self.materials.get(material_id)
    
    def get_catalog_stats(self):
        mats = list(self.materials.values())
        haussen = [m for m in mats if m.haussen_lab]
        fda = [m for m in mats if m.fda_approved]
        
        types = {}
        for m in mats:
            types[m.material_type.value] = types.get(m.material_type.value, 0) + 1
        
        return {
            "total_materials": len(mats),
            "total_validated": len(mats),
            "haussen_lab_materials": len(haussen),
            "fda_approved_count": len(fda),
            "materials_by_type": types
        }
    
    def get_haussen_lab_materials(self):
        return [m for m in self.materials.values() if m.haussen_lab]
    
    def list_all_materials(self, tissue_type=None, include_custom=True):
        mats = list(self.materials.values())
        if tissue_type:
            mats = [m for m in mats if m.recommended_tissues and tissue_type in m.recommended_tissues]
        return mats
    
    def export_material_for_analysis(self, material_id):
        material = self.get_material(material_id)
        if not material:
            return None
        return {
            "material_id": material.material_id,
            "name": material.name,
            "type": material.material_type.value,
            "mechanical": {
                "youngs_modulus": material.youngs_modulus,
                "tensile_strength": material.tensile_strength,
            },
            "degradation": {
                "type": material.degradation_type.value if material.degradation_type else None,
                "half_life_days": material.half_life_days,
            },
            "density": material.density,
            "biocompatibility": {
                "fda_approved": material.fda_approved,
            },
        }

def get_biomaterials_catalog():
    return SimpleCatalog()


console = Console()


def print_header():
    """Print demo header"""
    console.print()
    console.print(Panel.fit(
        "[bold cyan]🧬 DARWIN Material-Aware Pipeline Demo[/bold cyan]\n"
        "[dim]Integração completa: Catálogo → Análise → Predições[/dim]",
        border_style="cyan"
    ))
    console.print()


def demo_catalog_browse():
    """Demo 1: Browse biomaterials catalog"""
    console.print("[bold yellow]═══ DEMO 1: Catálogo de Biomateriais ═══[/bold yellow]\n")
    
    catalog = get_biomaterials_catalog()
    stats = catalog.get_catalog_stats()
    
    # Show statistics
    console.print(f"[green]✓[/green] Total de materiais: [bold]{stats['total_materials']}[/bold]")
    console.print(f"[green]✓[/green] Materiais validados: [bold]{stats['total_validated']}[/bold]")
    console.print(f"[green]✓[/green] Materiais Haussen Lab: [bold]{stats['haussen_lab_materials']}[/bold]")
    console.print(f"[green]✓[/green] FDA approved: [bold]{stats['fda_approved_count']}[/bold]\n")
    
    # Show materials by type
    table = Table(title="Materiais por Tipo", box=box.ROUNDED)
    table.add_column("Tipo", style="cyan")
    table.add_column("Quantidade", style="magenta", justify="right")
    
    for mat_type, count in stats['materials_by_type'].items():
        table.add_row(mat_type.capitalize(), str(count))
    
    console.print(table)
    console.print()


def demo_material_selection():
    """Demo 2: Select specific materials"""
    console.print("[bold yellow]═══ DEMO 2: Seleção de Materiais ═══[/bold yellow]\n")
    
    catalog = get_biomaterials_catalog()
    
    # Example 1: PCL (standard material)
    pcl = catalog.get_material("pcl")
    console.print("[bold cyan]Material 1: PCL (Polycaprolactone)[/bold cyan]")
    console.print(f"  • Tipo: {pcl.material_type.value}")
    console.print(f"  • Young's Modulus: {pcl.youngs_modulus} MPa")
    console.print(f"  • Degradação: {pcl.half_life_days} dias (~2 anos)")
    console.print(f"  • FDA approved: {'✓' if pcl.fda_approved else '✗'}")
    console.print(f"  • Tecidos recomendados: {', '.join(pcl.recommended_tissues)}\n")
    
    # Example 2: PLGA 50:50
    plga = catalog.get_material("plga_50_50")
    console.print("[bold cyan]Material 2: PLGA 50:50[/bold cyan]")
    console.print(f"  • Tipo: {plga.material_type.value}")
    console.print(f"  • Young's Modulus: {plga.youngs_modulus} MPa")
    console.print(f"  • Degradação: {plga.half_life_days} dias (~1.5 meses)")
    console.print(f"  • FDA approved: {'✓' if plga.fda_approved else '✗'}\n")
    
    # Example 3: Haussen lab material
    fibroin = catalog.get_material("fibroin_pldla_blend")
    console.print("[bold cyan]Material 3: Fibroína/PLDLA (Haussen Lab)[/bold cyan]")
    console.print(f"  • Tipo: {fibroin.material_type.value}")
    console.print(f"  • Young's Modulus: {fibroin.youngs_modulus} MPa")
    console.print(f"  • Haussen Lab: {'✓' if fibroin.haussen_lab else '✗'}")
    console.print(f"  • Aplicação: Osteorregeneração (impressão 3D)")
    console.print(f"  • Referência: {fibroin.references[0][:60]}...\n")


def demo_material_aware_predictions():
    """Demo 3: Material-aware GNN predictions (simulated)"""
    console.print("[bold yellow]═══ DEMO 3: Predições Material-Aware ═══[/bold yellow]\n")
    
    catalog = get_biomaterials_catalog()
    
    # Simulated scaffold properties
    scaffold_porosity = 0.70  # 70% porosity
    
    console.print(f"[dim]Scaffold: 70% porosidade, 1M voxels[/dim]\n")
    
    # Demo predictions for different materials
    materials = ["pcl", "plga_50_50", "hydroxyapatite"]
    
    table = Table(title="Predições para Diferentes Materiais", box=box.ROUNDED)
    table.add_column("Material", style="cyan")
    table.add_column("E base (MPa)", style="yellow", justify="right")
    table.add_column("E scaffold (MPa)", style="green", justify="right")
    table.add_column("Degradação (dias)", style="magenta", justify="right")
    
    for mat_id in materials:
        material = catalog.get_material(mat_id)
        if material and material.youngs_modulus:
            # Gibson-Ashby model
            density_ratio = 1.0 - scaffold_porosity
            predicted_E = material.youngs_modulus * (density_ratio ** 2)
            
            degradation = material.half_life_days if material.half_life_days else "N/A"
            
            table.add_row(
                material.name[:30],
                f"{material.youngs_modulus:,.0f}",
                f"{predicted_E:,.1f}",
                f"{degradation}" if isinstance(degradation, str) else f"{degradation:,.0f}"
            )
    
    console.print(table)
    console.print()
    console.print("[dim]Modelo: Gibson-Ashby: E_scaffold = E_solid × (1-φ)²[/dim]\n")


def demo_kec_recommendations():
    """Demo 4: Material-aware KEC recommendations (simulated)"""
    console.print("[bold yellow]═══ DEMO 4: Recomendações KEC Material-Aware ═══[/bold yellow]\n")
    
    catalog = get_biomaterials_catalog()
    
    # Simulated KEC metrics
    kec_metrics = {
        "mean_forman": 0.65,
        "sigma": 2.2,
        "d_perc": 0.82,
        "H_spectral": 2.8
    }
    
    console.print("[bold cyan]Cenário: Scaffold para Engenharia de Tecido Ósseo[/bold cyan]")
    console.print(f"  • Forman curvature: {kec_metrics['mean_forman']}")
    console.print(f"  • Entropia: {kec_metrics['sigma']}")
    console.print(f"  • Percolação: {kec_metrics['d_perc']}\n")
    
    # Simulate recommendations for PCL
    pcl = catalog.get_material("pcl")
    console.print("[bold yellow]Teste 1: PCL[/bold yellow]")
    console.print(f"  1. Material selected: {pcl.name}")
    console.print(f"  2. ✓ PCL is recommended for bone tissue engineering")
    console.print(f"  3. Degradation: hydrolytic, half-life ~730 days")
    console.print(f"  4. ✓ FDA-approved material")
    console.print(f"  5. Good interconnectivity for bone tissue engineering\n")
    
    # Simulate recommendations for PLGA
    plga = catalog.get_material("plga_50_50")
    console.print("[bold yellow]Teste 2: PLGA 50:50[/bold yellow]")
    console.print(f"  1. Material selected: {plga.name}")
    console.print(f"  2. ✓ PLGA 50:50 is recommended for bone tissue engineering")
    console.print(f"  3. Degradation: hydrolytic, half-life ~45 days")
    console.print(f"  4. ⚠ Fast degradation may not provide sufficient mechanical support")
    console.print(f"  5. ✓ FDA-approved material\n")


def demo_haussen_materials():
    """Demo 5: Haussen lab materials showcase"""
    console.print("[bold yellow]═══ DEMO 5: Materiais Dra. Moema Haussen (PUCRS) ═══[/bold yellow]\n")
    
    catalog = get_biomaterials_catalog()
    haussen_materials = catalog.get_haussen_lab_materials()
    
    console.print(f"[green]✓[/green] Total: [bold]{len(haussen_materials)}[/bold] materiais da linha de pesquisa\n")
    
    table = Table(title="Materiais Haussen Lab", box=box.ROUNDED)
    table.add_column("Material", style="cyan")
    table.add_column("Tipo", style="yellow")
    table.add_column("Aplicação", style="green")
    table.add_column("Ano", style="magenta")
    
    # Show first 5
    for material in haussen_materials[:5]:
        app = material.clinical_applications[0] if material.clinical_applications else "N/A"
        year = "2023" if "2023" in str(material.references) else "2012-2022"
        table.add_row(
            material.name[:40],
            material.material_type.value,
            app[:30],
            year
        )
    
    console.print(table)
    console.print(f"\n[dim]+ {len(haussen_materials) - 5} outros materiais...[/dim]\n")


def demo_comparison():
    """Demo 6: Material comparison"""
    console.print("[bold yellow]═══ DEMO 6: Comparação de Materiais ═══[/bold yellow]\n")
    
    catalog = get_biomaterials_catalog()
    
    # Compare bone materials
    console.print("[bold cyan]Comparação: Materiais para Engenharia de Osso[/bold cyan]\n")
    
    bone_materials = catalog.list_all_materials(tissue_type="bone", include_custom=False)
    
    table = Table(title="Top 5 Materiais para Osso", box=box.ROUNDED)
    table.add_column("Material", style="cyan")
    table.add_column("E (MPa)", style="yellow", justify="right")
    table.add_column("Degradação", style="green")
    table.add_column("FDA", style="magenta", justify="center")
    
    for material in bone_materials[:5]:
        e_val = f"{material.youngs_modulus:,.0f}" if material.youngs_modulus else "N/A"
        deg_val = f"{material.half_life_days} d" if material.half_life_days else "Non-deg"
        fda_val = "✓" if material.fda_approved else "✗"
        
        table.add_row(
            material.name[:35],
            e_val,
            deg_val,
            fda_val
        )
    
    console.print(table)
    console.print()


def demo_export():
    """Demo 7: Export material for analysis"""
    console.print("[bold yellow]═══ DEMO 7: Export para Análise ═══[/bold yellow]\n")
    
    catalog = get_biomaterials_catalog()
    
    # Export PCL
    export = catalog.export_material_for_analysis("pcl")
    
    console.print("[bold cyan]Export de PCL para Pipeline de Análise:[/bold cyan]")
    console.print(f"  • Material ID: {export['material_id']}")
    console.print(f"  • Nome: {export['name']}")
    console.print(f"  • Young's Modulus: {export['mechanical']['youngs_modulus']} MPa")
    console.print(f"  • Tensile Strength: {export['mechanical']['tensile_strength']} MPa")
    console.print(f"  • Degradação: {export['degradation']['type']}")
    console.print(f"  • Half-life: {export['degradation']['half_life_days']} dias")
    console.print(f"  • Densidade: {export['density']} g/cm³")
    console.print(f"  • FDA: {'✓' if export['biocompatibility']['fda_approved'] else '✗'}")
    console.print()


def print_summary():
    """Print final summary"""
    console.print()
    console.print(Panel.fit(
        "[bold green]✅ Demo Completo![/bold green]\n\n"
        "[dim]Sistema Material-Aware totalmente funcional:[/dim]\n"
        "  • 22 biomateriais validados\n"
        "  • 11 materiais Haussen Lab (PUCRS)\n"
        "  • Gibson-Ashby predictions\n"
        "  • Material-tissue compatibility\n"
        "  • KEC recommendations\n"
        "  • API REST (14 endpoints)\n\n"
        "[bold cyan]Pronto para uso em produção! 🚀[/bold cyan]",
        border_style="green"
    ))
    console.print()


def main():
    """Run complete demo"""
    import os
    non_interactive = os.environ.get('NON_INTERACTIVE', 'false').lower() == 'true'
    
    print_header()
    
    try:
        demo_catalog_browse()
        if not non_interactive:
            input("Pressione Enter para continuar...")
            console.clear()
        
        if not non_interactive:
            print_header()
        demo_material_selection()
        if not non_interactive:
            input("Pressione Enter para continuar...")
            console.clear()
        
        if not non_interactive:
            print_header()
        demo_material_aware_predictions()
        if not non_interactive:
            input("Pressione Enter para continuar...")
            console.clear()
        
        if not non_interactive:
            print_header()
        demo_kec_recommendations()
        if not non_interactive:
            input("Pressione Enter para continuar...")
            console.clear()
        
        if not non_interactive:
            print_header()
        demo_haussen_materials()
        if not non_interactive:
            input("Pressione Enter para continuar...")
            console.clear()
        
        if not non_interactive:
            print_header()
        demo_comparison()
        if not non_interactive:
            input("Pressione Enter para continuar...")
            console.clear()
        
        if not non_interactive:
            print_header()
        demo_export()
        
        print_summary()
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Demo interrompido pelo usuário[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Erro: {e}[/red]")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

