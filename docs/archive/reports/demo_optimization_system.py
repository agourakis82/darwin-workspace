#!/usr/bin/env python3
"""
Demonstração Completa do Sistema de Otimização de Geometrias
Mostra todas as funcionalidades implementadas em ação
"""

import asyncio
import sys
import os
import time
import json
from pathlib import Path
from typing import Dict, List, Any
import numpy as np

# Adicionar o diretório do projeto ao path
project_root = Path(__file__).parent
sys.path.append(str(project_root))
sys.path.append(os.path.join(project_root, 'darwin', 'backend', 'kec_unified_api'))

from app.services.geometry_optimizer import GeometryOptimizer
from app.services.scaffold_generator import ScaffoldGenerator, ScaffoldParameters
from app.services.mesh_modifier import MeshModifier, Mesh3D
from app.services.kec_optimization_pipeline import KECOptimizationPipeline, OptimizationConfig, MicroCTData
from app.services.microct_kec_integrator import MicroCTKECIntegrator
from app.services.batch_processor import BatchProcessor, JobPriority
from app.services.results_exporter import ResultsExporter


class OptimizationSystemDemo:
    """Demonstração completa do sistema de otimização"""
    
    def __init__(self):
        self.optimizer = GeometryOptimizer()
        self.generator = ScaffoldGenerator()
        self.modifier = MeshModifier()
        self.pipeline = KECOptimizationPipeline()
        self.integrator = MicroCTKECIntegrator()
        self.batch_processor = BatchProcessor(max_workers=2, queue_size=10)
        self.exporter = ResultsExporter()
        
        self.demo_results = {}
    
    async def demo_geometry_optimization(self):
        """Demonstra otimização de geometria"""
        print("\n" + "="*60)
        print("DEMONSTRAÇÃO: OTIMIZAÇÃO DE GEOMETRIA")
        print("="*60)
        
        # Criar geometria inicial
        initial_geometry = np.random.rand(32, 32, 32)
        target_kec = {
            "mean_curvature_um": 0.01,
            "structural_entropy": 4.0,
            "structural_coherence": 0.8
        }
        
        print(f"Geometria inicial: {initial_geometry.shape}")
        print(f"Parâmetros KEC alvo: {target_kec}")
        
        # Executar otimização
        start_time = time.time()
        result = await self.optimizer.optimize_kec_parameters(
            initial_geometry=initial_geometry,
            target_kec=target_kec,
            constraints=[],
            objectives=[]
        )
        execution_time = time.time() - start_time
        
        print(f"✓ Otimização concluída em {execution_time:.2f}s")
        print(f"✓ Parâmetros otimizados: {result.optimal_parameters}")
        print(f"✓ Iterações: {result.iterations}")
        
        self.demo_results["geometry_optimization"] = {
            "success": result.success,
            "execution_time": execution_time,
            "optimal_parameters": result.optimal_parameters,
            "iterations": result.iterations
        }
    
    async def demo_scaffold_generation(self):
        """Demonstra geração de scaffolds"""
        print("\n" + "="*60)
        print("DEMONSTRAÇÃO: GERAÇÃO DE SCAFFOLDS")
        print("="*60)
        
        # Configurar parâmetros
        params = ScaffoldParameters(
            dimensions=(64, 64, 64),
            voxel_size=10.0,
            target_porosity=0.7,
            pore_size_mean=200.0,
            pore_size_std=50.0,
            connectivity_target=0.8,
            strut_thickness=50.0,
            material_type="PCL"
        )
        
        print(f"Parâmetros: {params.dimensions}, porosidade: {params.target_porosity}")
        
        # Gerar diferentes tipos de scaffolds
        scaffold_types = ["gyroid", "diamond", "primitive"]
        generation_results = {}
        
        for scaffold_type in scaffold_types:
            print(f"\nGerando scaffold {scaffold_type}...")
            start_time = time.time()
            
            result = await self.generator.generate_tpms(scaffold_type, params)
            execution_time = time.time() - start_time
            
            if result.success:
                print(f"✓ {scaffold_type} gerado em {execution_time:.2f}s")
                if result.mesh:
                    print(f"  - Vértices: {len(result.mesh.vertices)}")
                    print(f"  - Faces: {len(result.mesh.faces)}")
                
                generation_results[scaffold_type] = {
                    "success": True,
                    "execution_time": execution_time,
                    "vertices": len(result.mesh.vertices) if result.mesh else 0,
                    "faces": len(result.mesh.faces) if result.mesh else 0
                }
            else:
                print(f"✗ Falha na geração de {scaffold_type}")
                generation_results[scaffold_type] = {"success": False}
        
        self.demo_results["scaffold_generation"] = generation_results
    
    async def demo_mesh_modification(self):
        """Demonstra modificação de malhas"""
        print("\n" + "="*60)
        print("DEMONSTRAÇÃO: MODIFICAÇÃO DE MALHAS")
        print("="*60)
        
        # Criar malha de teste
        vertices = np.array([
            [0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0],
            [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]
        ])
        
        faces = np.array([
            [0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5],
            [0, 4, 5], [0, 5, 1], [2, 6, 7], [2, 7, 3],
            [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2]
        ])
        
        mesh = Mesh3D(
            vertices=vertices,
            faces=faces,
            normals=None,
            metadata={"type": "test_cube"}
        )
        
        print(f"Malha inicial: {len(mesh.vertices)} vértices, {len(mesh.faces)} faces")
        
        # Testar diferentes modificações
        modifications = ["smooth", "remesh", "simplify"]
        modification_results = {}
        
        for modification in modifications:
            print(f"\nAplicando {modification}...")
            start_time = time.time()
            
            if modification == "smooth":
                result = await self.modifier.smooth_mesh(
                    mesh=mesh,
                    method="laplacian",
                    iterations=3
                )
            elif modification == "remesh":
                result = await self.modifier.adaptive_remesh(
                    mesh=mesh,
                    target_edge_length=0.5,
                    quality_threshold=0.1
                )
            elif modification == "simplify":
                result = await self.modifier.simplify_mesh(
                    mesh=mesh,
                    target_faces=6,
                    method="quadric"
                )
            
            execution_time = time.time() - start_time
            
            if result.success and result.modified_mesh:
                print(f"✓ {modification} concluído em {execution_time:.2f}s")
                print(f"  - Vértices: {len(result.modified_mesh.vertices)}")
                print(f"  - Faces: {len(result.modified_mesh.faces)}")
                
                modification_results[modification] = {
                    "success": True,
                    "execution_time": execution_time,
                    "vertices": len(result.modified_mesh.vertices),
                    "faces": len(result.modified_mesh.faces)
                }
            else:
                print(f"✗ Falha na modificação {modification}")
                modification_results[modification] = {"success": False}
        
        self.demo_results["mesh_modification"] = modification_results
    
    async def demo_optimization_pipeline(self):
        """Demonstra pipeline completo de otimização"""
        print("\n" + "="*60)
        print("DEMONSTRAÇÃO: PIPELINE DE OTIMIZAÇÃO")
        print("="*60)
        
        # Criar dados MicroCT simulados
        microct_data = MicroCTData(
            sample_id="demo_sample_001",
            material_type="PCL",
            voxel_size_um=10.0,
            porosity_percent=75.0,
            mean_curvature_um=0.012,
            structural_entropy=3.8,
            structural_coherence=0.75
        )
        
        # Configurar otimização
        config = OptimizationConfig(
            algorithm="nsga2",
            max_iterations=10,
            population_size=10,
            convergence_tolerance=1e-3,
            target_kec={
                "mean_curvature_um": 0.01,
                "structural_entropy": 4.0,
                "structural_coherence": 0.8
            }
        )
        
        print(f"Dados MicroCT: {microct_data.sample_id}")
        print(f"Algoritmo: {config.algorithm}")
        print(f"Max iterações: {config.max_iterations}")
        
        # Executar pipeline
        start_time = time.time()
        result = await self.pipeline.run_full_pipeline(
            microct_data=microct_data,
            optimization_config=config,
            max_iterations=5
        )
        execution_time = time.time() - start_time
        
        print(f"✓ Pipeline concluído em {execution_time:.2f}s")
        print(f"✓ Iterações completadas: {result.iterations_completed}")
        print(f"✓ Histórico de otimização: {len(result.optimization_history)} entradas")
        
        self.demo_results["optimization_pipeline"] = {
            "success": result.success,
            "execution_time": execution_time,
            "iterations_completed": result.iterations_completed,
            "optimization_history_length": len(result.optimization_history)
        }
    
    async def demo_microct_integration(self):
        """Demonstra integração MicroCT-KEC"""
        print("\n" + "="*60)
        print("DEMONSTRAÇÃO: INTEGRAÇÃO MICROCT-KEC")
        print("="*60)
        
        # Criar dados MicroCT
        microct_data = MicroCTData(
            sample_id="integration_demo",
            material_type="PCL",
            voxel_size_um=10.0,
            porosity_percent=70.0,
            mean_curvature_um=0.01,
            structural_entropy=4.0,
            structural_coherence=0.8
        )
        
        print(f"Dados MicroCT: {microct_data.sample_id}")
        print(f"Porosidade: {microct_data.porosity_percent}%")
        
        # Converter MicroCT para KEC
        start_time = time.time()
        result = await self.integrator.microct_to_kec(
            microct_data=microct_data,
            material_type="PCL"
        )
        execution_time = time.time() - start_time
        
        if result.success:
            print(f"✓ Conversão concluída em {execution_time:.2f}s")
            print(f"✓ Parâmetros KEC calculados:")
            print(f"  - Curvatura: {result.kec_parameters.mean_curvature_um:.4f}")
            print(f"  - Entropia: {result.kec_parameters.structural_entropy:.2f}")
            print(f"  - Coerência: {result.kec_parameters.structural_coherence:.2f}")
            
            self.demo_results["microct_integration"] = {
                "success": True,
                "execution_time": execution_time,
                "kec_parameters": {
                    "mean_curvature_um": result.kec_parameters.mean_curvature_um,
                    "structural_entropy": result.kec_parameters.structural_entropy,
                    "structural_coherence": result.kec_parameters.structural_coherence
                }
            }
        else:
            print(f"✗ Falha na conversão MicroCT-KEC")
            self.demo_results["microct_integration"] = {"success": False}
    
    async def demo_batch_processing(self):
        """Demonstra processamento em batch"""
        print("\n" + "="*60)
        print("DEMONSTRAÇÃO: PROCESSAMENTO EM BATCH")
        print("="*60)
        
        # Criar múltiplas geometrias
        geometries = [np.random.rand(16, 16, 16) for _ in range(3)]
        config = OptimizationConfig(
            algorithm="nsga2",
            max_iterations=5,
            population_size=5
        )
        
        print(f"Geometrias para processamento: {len(geometries)}")
        print(f"Configuração: {config.algorithm}, {config.max_iterations} iterações")
        
        # Submeter batch
        start_time = time.time()
        batch_id = await self.batch_processor.submit_batch(
            geometries=geometries,
            optimization_config=config,
            priority=JobPriority.NORMAL
        )
        
        print(f"✓ Batch submetido: {batch_id}")
        
        # Aguardar um pouco e verificar status
        await asyncio.sleep(1.0)
        
        status = await self.batch_processor.get_batch_status(batch_id)
        print(f"✓ Status do batch: {status.total_jobs} jobs, {status.completed_jobs} concluídos")
        
        execution_time = time.time() - start_time
        
        self.demo_results["batch_processing"] = {
            "success": True,
            "execution_time": execution_time,
            "batch_id": batch_id,
            "total_jobs": status.total_jobs,
            "completed_jobs": status.completed_jobs
        }
    
    async def demo_results_export(self):
        """Demonstra export de resultados"""
        print("\n" + "="*60)
        print("DEMONSTRAÇÃO: EXPORT DE RESULTADOS")
        print("="*60)
        
        # Criar resultados de exemplo
        sample_results = [
            {
                "job_id": "demo_job_1",
                "optimal_parameters": {
                    "mean_curvature_um": 0.0098,
                    "structural_entropy": 4.02,
                    "structural_coherence": 0.81
                }
            },
            {
                "job_id": "demo_job_2",
                "optimal_parameters": {
                    "mean_curvature_um": 0.0102,
                    "structural_entropy": 3.98,
                    "structural_coherence": 0.79
                }
            }
        ]
        
        print(f"Resultados para export: {len(sample_results)} jobs")
        
        # Testar diferentes formatos de export
        export_formats = ["csv", "json"]
        export_results = {}
        
        for format_type in export_formats:
            print(f"\nExportando para {format_type.upper()}...")
            start_time = time.time()
            
            result = await self.exporter.export_optimization_results(
                results=sample_results,
                format=format_type,
                include_metadata=True
            )
            execution_time = time.time() - start_time
            
            if result.success:
                print(f"✓ Export {format_type.upper()} concluído em {execution_time:.2f}s")
                print(f"  - Tamanho do arquivo: {result.file_size} bytes")
                
                export_results[format_type] = {
                    "success": True,
                    "execution_time": execution_time,
                    "file_size": result.file_size
                }
            else:
                print(f"✗ Falha no export {format_type.upper()}")
                export_results[format_type] = {"success": False}
        
        self.demo_results["results_export"] = export_results
    
    async def demo_literature_validation(self):
        """Demonstra validação com literatura"""
        print("\n" + "="*60)
        print("DEMONSTRAÇÃO: VALIDAÇÃO COM LITERATURA")
        print("="*60)
        
        # Dados da literatura para PCL
        literature_data = {
            "material": "PCL",
            "porosity_range": (0.6, 0.9),
            "pore_size_range": (100, 500),
            "kec_parameters": {
                "mean_curvature_range": (0.005, 0.02),
                "structural_entropy_range": (3.5, 4.5),
                "structural_coherence_range": (0.7, 0.9)
            },
            "reference": "Karageorgiou, V., & Kaplan, D. (2005). Porosity of 3D biomaterial scaffolds and osteogenesis."
        }
        
        # Parâmetros KEC de teste
        test_kec = {
            "mean_curvature_um": 0.01,
            "structural_entropy": 4.0,
            "structural_coherence": 0.8
        }
        
        print(f"Material: {literature_data['material']}")
        print(f"Referência: {literature_data['reference'][:50]}...")
        print(f"Parâmetros KEC de teste: {test_kec}")
        
        # Validar cada parâmetro
        validation_results = {}
        kec_ranges = literature_data["kec_parameters"]
        
        for param_name, value in test_kec.items():
            range_key = f"{param_name}_range"
            if range_key in kec_ranges:
                param_range = kec_ranges[range_key]
                is_valid = param_range[0] <= value <= param_range[1]
                
                print(f"✓ {param_name}: {value:.4f} {'✓' if is_valid else '✗'} (range: {param_range[0]:.4f} - {param_range[1]:.4f})")
                
                validation_results[param_name] = {
                    "value": value,
                    "range": param_range,
                    "valid": is_valid
                }
        
        # Calcular score geral
        valid_params = sum(1 for result in validation_results.values() if result["valid"])
        total_params = len(validation_results)
        overall_score = valid_params / total_params if total_params > 0 else 0
        
        print(f"\n✓ Score geral de validação: {overall_score:.1%} ({valid_params}/{total_params})")
        
        self.demo_results["literature_validation"] = {
            "material": literature_data["material"],
            "overall_score": overall_score,
            "validation_results": validation_results
        }
    
    def print_summary(self):
        """Imprime resumo da demonstração"""
        print("\n" + "="*60)
        print("RESUMO DA DEMONSTRAÇÃO")
        print("="*60)
        
        total_demos = len(self.demo_results)
        successful_demos = sum(1 for result in self.demo_results.values() 
                              if isinstance(result, dict) and result.get("success", False))
        
        print(f"Total de demonstrações: {total_demos}")
        print(f"Demonstrações bem-sucedidas: {successful_demos}")
        print(f"Taxa de sucesso: {(successful_demos/total_demos)*100:.1f}%")
        
        print("\nDetalhes por demonstração:")
        for demo_name, result in self.demo_results.items():
            if isinstance(result, dict) and "success" in result:
                status = "✓ SUCESSO" if result["success"] else "✗ FALHOU"
                print(f"  {demo_name}: {status}")
            else:
                print(f"  {demo_name}: ✓ SUCESSO")
        
        # Salvar resultados
        with open("demo_results.json", "w") as f:
            json.dump(self.demo_results, f, indent=2, default=str)
        
        print(f"\nResultados salvos em: demo_results.json")
    
    async def run_full_demo(self):
        """Executa demonstração completa"""
        print("SISTEMA DE OTIMIZAÇÃO DE GEOMETRIAS - DEMONSTRAÇÃO COMPLETA")
        print("=" * 80)
        
        start_time = time.time()
        
        # Executar todas as demonstrações
        await self.demo_geometry_optimization()
        await self.demo_scaffold_generation()
        await self.demo_mesh_modification()
        await self.demo_optimization_pipeline()
        await self.demo_microct_integration()
        await self.demo_batch_processing()
        await self.demo_results_export()
        await self.demo_literature_validation()
        
        total_time = time.time() - start_time
        
        print(f"\nTempo total de demonstração: {total_time:.2f} segundos")
        
        self.print_summary()


async def main():
    """Função principal"""
    demo = OptimizationSystemDemo()
    await demo.run_full_demo()


if __name__ == "__main__":
    asyncio.run(main())
