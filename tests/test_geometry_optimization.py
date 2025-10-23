"""
Testes para o Sistema de Otimização de Geometrias
Testa convergência, qualidade de geometrias e performance
"""

import pytest
import asyncio
import numpy as np
import time
from typing import Dict, List, Any
from unittest.mock import Mock, patch

# Import dos serviços a serem testados
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'darwin', 'backend', 'kec_unified_api'))

from app.services.geometry_optimizer import (
    GeometryOptimizer, OptimizationResult, OptimizationObjective, OptimizationConstraint
)
from app.services.scaffold_generator import (
    ScaffoldGenerator, ScaffoldParameters, GenerationResult
)
from app.services.mesh_modifier import (
    MeshModifier, MeshModificationResult, Mesh3D
)
from app.services.kec_optimization_pipeline import (
    KECOptimizationPipeline, OptimizationConfig, PipelineResult
)
from app.services.microct_kec_integrator import (
    MicroCTKECIntegrator, IntegrationResult
)
from app.services.batch_processor import (
    BatchProcessor, BatchJob, BatchStatus, BatchResult, JobStatus, JobPriority
)
from app.services.results_exporter import (
    ResultsExporter, ExportResult
)
from app.services.microct_validation import MicroCTData
from app.services.kec_calculator import KECParameters


class TestGeometryOptimizer:
    """Testes para GeometryOptimizer"""
    
    @pytest.fixture
    def optimizer(self):
        """Fixture para GeometryOptimizer"""
        return GeometryOptimizer(
            algorithm="nsga2",
            max_iterations=50,
            population_size=20,
            convergence_tolerance=1e-3
        )
    
    @pytest.fixture
    def sample_geometry(self):
        """Fixture para geometria de teste"""
        return np.random.rand(32, 32, 32)
    
    @pytest.fixture
    def target_kec(self):
        """Fixture para parâmetros KEC alvo"""
        return {
            "mean_curvature_um": 0.01,
            "structural_entropy": 4.0,
            "structural_coherence": 0.8
        }
    
    @pytest.fixture
    def constraints(self):
        """Fixture para constraints"""
        return [
            OptimizationConstraint(
                name="porosity",
                constraint_type="bound",
                lower_bound=0.6,
                upper_bound=0.9
            ),
            OptimizationConstraint(
                name="pore_size",
                constraint_type="bound",
                lower_bound=100.0,
                upper_bound=500.0
            )
        ]
    
    @pytest.fixture
    def objectives(self):
        """Fixture para objetivos"""
        return [
            OptimizationObjective(
                name="curvature_error",
                target_value=0.0,
                weight=1.0,
                minimize=True
            ),
            OptimizationObjective(
                name="entropy_error",
                target_value=0.0,
                weight=1.0,
                minimize=True
            ),
            OptimizationObjective(
                name="coherence_error",
                target_value=0.0,
                weight=1.0,
                minimize=True
            )
        ]
    
    @pytest.mark.asyncio
    async def test_optimization_convergence(self, optimizer, sample_geometry, target_kec, constraints, objectives):
        """Testa convergência da otimização"""
        result = await optimizer.optimize_kec_parameters(
            initial_geometry=sample_geometry,
            target_kec=target_kec,
            constraints=constraints,
            objectives=objectives
        )
        
        # Verificar que a otimização foi executada
        assert result is not None
        assert isinstance(result, OptimizationResult)
        assert result.iterations > 0
        assert result.execution_time > 0
        
        # Verificar histórico de convergência
        assert len(result.convergence_history) > 0
        
        # Verificar que os parâmetros otimizados estão dentro dos bounds
        for param_name, value in result.optimal_parameters.items():
            if param_name in target_kec:
                # Verificar se está próximo do target (tolerância de 20%)
                target_value = target_kec[param_name]
                relative_error = abs(value - target_value) / target_value
                assert relative_error < 0.2, f"Parameter {param_name} error too large: {relative_error}"
    
    @pytest.mark.asyncio
    async def test_multi_objective_optimization(self, optimizer, objectives, constraints):
        """Testa otimização multi-objetivo"""
        pareto_front = await optimizer.multi_objective_optimize(
            objectives=objectives,
            constraints=constraints,
            pareto_points=20
        )
        
        # Verificar que o Pareto front foi gerado
        assert pareto_front is not None
        assert len(pareto_front.points) > 0
        
        # Verificar que cada ponto tem parâmetros e objetivos
        for point in pareto_front.points:
            assert point.parameters is not None
            assert point.objectives is not None
            assert len(point.objectives) == len(objectives)
    
    def test_optimization_algorithms(self):
        """Testa diferentes algoritmos de otimização"""
        algorithms = ["nsga2", "moead", "bayesian", "gradient"]
        
        for algorithm in algorithms:
            optimizer = GeometryOptimizer(algorithm=algorithm)
            assert optimizer.algorithm == algorithm
    
    def test_optimization_parameters(self):
        """Testa configuração de parâmetros"""
        optimizer = GeometryOptimizer(
            max_iterations=100,
            population_size=50,
            convergence_tolerance=1e-4
        )
        
        assert optimizer.max_iterations == 100
        assert optimizer.population_size == 50
        assert optimizer.convergence_tolerance == 1e-4


class TestScaffoldGenerator:
    """Testes para ScaffoldGenerator"""
    
    @pytest.fixture
    def generator(self):
        """Fixture para ScaffoldGenerator"""
        return ScaffoldGenerator()
    
    @pytest.fixture
    def scaffold_params(self):
        """Fixture para parâmetros de scaffold"""
        return ScaffoldParameters(
            dimensions=(64, 64, 64),
            voxel_size=10.0,
            target_porosity=0.7,
            pore_size_mean=200.0,
            pore_size_std=50.0,
            connectivity_target=0.8,
            strut_thickness=50.0,
            material_type="PCL"
        )
    
    @pytest.mark.asyncio
    async def test_tpms_generation(self, generator, scaffold_params):
        """Testa geração de scaffolds TPMS"""
        tpms_types = ["gyroid", "diamond", "primitive", "schwarz_p"]
        
        for tpms_type in tpms_types:
            result = await generator.generate_tpms(tpms_type, scaffold_params)
            
            # Verificar que a geração foi bem-sucedida
            assert result is not None
            assert isinstance(result, GenerationResult)
            assert result.success
            
            # Verificar que a malha foi gerada
            if result.mesh:
                assert result.mesh.vertices is not None
                assert result.mesh.faces is not None
                assert len(result.mesh.vertices) > 0
                assert len(result.mesh.faces) > 0
    
    @pytest.mark.asyncio
    async def test_voronoi_generation(self, generator, scaffold_params):
        """Testa geração de scaffolds Voronoi"""
        result = await generator.generate_voronoi(scaffold_params, num_seeds=20)
        
        assert result is not None
        assert isinstance(result, GenerationResult)
        assert result.success
        
        if result.mesh:
            assert result.mesh.vertices is not None
            assert result.mesh.faces is not None
    
    @pytest.mark.asyncio
    async def test_lattice_generation(self, generator, scaffold_params):
        """Testa geração de scaffolds lattice"""
        lattice_types = ["cubic", "bcc", "fcc", "octet"]
        
        for lattice_type in lattice_types:
            result = await generator.generate_lattice(lattice_type, scaffold_params)
            
            assert result is not None
            assert isinstance(result, GenerationResult)
            assert result.success
    
    @pytest.mark.asyncio
    async def test_random_pores_generation(self, generator, scaffold_params):
        """Testa geração de scaffolds com poros aleatórios"""
        result = await generator.generate_random_pores(scaffold_params)
        
        assert result is not None
        assert isinstance(result, GenerationResult)
        assert result.success
    
    @pytest.mark.asyncio
    async def test_mesh_export(self, generator, scaffold_params):
        """Testa export de malhas"""
        result = await generator.generate_tpms("gyroid", scaffold_params)
        
        if result.success and result.mesh:
            # Testar export para diferentes formatos
            export_formats = ["stl", "obj", "ply"]
            
            for format_type in export_formats:
                success = await generator.export_mesh(
                    result.mesh,
                    f"test_export.{format_type}",
                    format_type
                )
                assert success, f"Failed to export to {format_type}"
    
    def test_generation_stats(self, generator):
        """Testa estatísticas de geração"""
        stats = generator.get_generation_stats()
        
        assert "total_generations" in stats
        assert "cache_hits" in stats
        assert "cache_hit_rate" in stats
        assert "cache_dir" in stats


class TestMeshModifier:
    """Testes para MeshModifier"""
    
    @pytest.fixture
    def modifier(self):
        """Fixture para MeshModifier"""
        return MeshModifier()
    
    @pytest.fixture
    def sample_mesh(self):
        """Fixture para malha de teste"""
        # Criar uma malha simples (cubo)
        vertices = np.array([
            [0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0],
            [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]
        ])
        
        faces = np.array([
            [0, 1, 2], [0, 2, 3], [4, 7, 6], [4, 6, 5],
            [0, 4, 5], [0, 5, 1], [2, 6, 7], [2, 7, 3],
            [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2]
        ])
        
        return Mesh3D(
            vertices=vertices,
            faces=faces,
            normals=None,
            metadata={"type": "test_cube"}
        )
    
    @pytest.mark.asyncio
    async def test_mesh_smoothing(self, modifier, sample_mesh):
        """Testa suavização de malhas"""
        smoothing_methods = ["laplacian", "taubin", "bilateral"]
        
        for method in smoothing_methods:
            result = await modifier.smooth_mesh(
                mesh=sample_mesh,
                method=method,
                iterations=3
            )
            
            assert result is not None
            assert isinstance(result, MeshModificationResult)
            assert result.success
            
            if result.modified_mesh:
                assert result.modified_mesh.vertices is not None
                assert result.modified_mesh.faces is not None
    
    @pytest.mark.asyncio
    async def test_adaptive_remeshing(self, modifier, sample_mesh):
        """Testa remeshing adaptativo"""
        result = await modifier.adaptive_remesh(
            mesh=sample_mesh,
            target_edge_length=0.5,
            quality_threshold=0.1,
            max_iterations=5
        )
        
        assert result is not None
        assert isinstance(result, MeshModificationResult)
        assert result.success
    
    @pytest.mark.asyncio
    async def test_morphological_operations(self, modifier, sample_mesh):
        """Testa operações morfológicas"""
        operations = ["erode", "dilate", "open", "close"]
        
        for operation in operations:
            result = await modifier.morphological_operation(
                mesh=sample_mesh,
                operation=operation,
                kernel_size=0.1,
                iterations=1
            )
            
            assert result is not None
            assert isinstance(result, MeshModificationResult)
            assert result.success
    
    @pytest.mark.asyncio
    async def test_mesh_simplification(self, modifier, sample_mesh):
        """Testa simplificação de malhas"""
        result = await modifier.simplify_mesh(
            mesh=sample_mesh,
            target_faces=6,
            method="quadric"
        )
        
        assert result is not None
        assert isinstance(result, MeshModificationResult)
        assert result.success
        
        if result.modified_mesh:
            assert len(result.modified_mesh.faces) <= len(sample_mesh.faces)
    
    @pytest.mark.asyncio
    async def test_mesh_subdivision(self, modifier, sample_mesh):
        """Testa subdivisão de malhas"""
        result = await modifier.subdivide_mesh(
            mesh=sample_mesh,
            iterations=1,
            method="loop"
        )
        
        assert result is not None
        assert isinstance(result, MeshModificationResult)
        assert result.success
        
        if result.modified_mesh:
            assert len(result.modified_mesh.faces) >= len(sample_mesh.faces)
    
    @pytest.mark.asyncio
    async def test_mesh_repair(self, modifier, sample_mesh):
        """Testa reparo de malhas"""
        result = await modifier.repair_mesh(
            mesh=sample_mesh,
            fill_holes=True,
            remove_duplicates=True,
            remove_degenerates=True
        )
        
        assert result is not None
        assert isinstance(result, MeshModificationResult)
        assert result.success


class TestKECOptimizationPipeline:
    """Testes para KECOptimizationPipeline"""
    
    @pytest.fixture
    def pipeline(self):
        """Fixture para KECOptimizationPipeline"""
        return KECOptimizationPipeline()
    
    @pytest.fixture
    def sample_microct_data(self):
        """Fixture para dados MicroCT de teste"""
        return MicroCTData(
            sample_id="test_sample",
            material_type="PCL",
            voxel_size_um=10.0,
            image_dimensions=(512, 512, 512),
            bit_depth=16,
            threshold_method="Otsu",
            porosity_percent=75.0,
            porosity_sd=2.0,
            pore_size_mean_um=200.0,
            pore_size_sd_um=50.0,
            connectivity_percent=85.0,
            connectivity_sd=3.0,
            mean_curvature_um=0.01,
            structural_entropy=4.0,
            structural_coherence=0.8
        )
    
    @pytest.fixture
    def optimization_config(self):
        """Fixture para configuração de otimização"""
        return OptimizationConfig(
            algorithm="nsga2",
            max_iterations=20,
            population_size=20,
            convergence_tolerance=1e-3,
            target_kec={
                "mean_curvature_um": 0.01,
                "structural_entropy": 4.0,
                "structural_coherence": 0.8
            }
        )
    
    @pytest.mark.asyncio
    async def test_full_pipeline(self, pipeline, sample_microct_data, optimization_config):
        """Testa pipeline completo"""
        result = await pipeline.run_full_pipeline(
            microct_data=sample_microct_data,
            optimization_config=optimization_config,
            max_iterations=5
        )
        
        assert result is not None
        assert isinstance(result, PipelineResult)
        assert result.iterations_completed > 0
        assert result.execution_time > 0
        
        # Verificar histórico de otimização
        assert len(result.optimization_history) > 0
        
        # Verificar métricas de convergência
        assert result.convergence_metrics is not None
    
    @pytest.mark.asyncio
    async def test_batch_pipeline(self, pipeline, optimization_config):
        """Testa pipeline em batch"""
        # Criar múltiplos dados MicroCT
        microct_data_list = []
        for i in range(3):
            data = MicroCTData(
                sample_id=f"test_sample_{i}",
                material_type="PCL",
                voxel_size_um=10.0,
                image_dimensions=(256, 256, 256),
                bit_depth=16,
                threshold_method="Otsu",
                porosity_percent=70.0 + i * 5,
                mean_curvature_um=0.01,
                structural_entropy=4.0,
                structural_coherence=0.8
            )
            microct_data_list.append(data)
        
        results = await pipeline.run_batch_pipeline(
            microct_data_list=microct_data_list,
            optimization_config=optimization_config,
            max_iterations=3
        )
        
        assert len(results) == 3
        for result in results:
            assert isinstance(result, PipelineResult)
    
    @pytest.mark.asyncio
    async def test_pipeline_status_tracking(self, pipeline, sample_microct_data, optimization_config):
        """Testa rastreamento de status do pipeline"""
        # Executar pipeline em background
        task = asyncio.create_task(
            pipeline.run_full_pipeline(
                microct_data=sample_microct_data,
                optimization_config=optimization_config,
                max_iterations=10
            )
        )
        
        # Aguardar um pouco e verificar status
        await asyncio.sleep(0.1)
        
        # Verificar estatísticas do pipeline
        stats = pipeline.get_pipeline_stats()
        assert "active_jobs" in stats
        assert "completed_jobs" in stats
        assert "cache_dir" in stats
        
        # Aguardar conclusão
        await task


class TestMicroCTKECIntegrator:
    """Testes para MicroCTKECIntegrator"""
    
    @pytest.fixture
    def integrator(self):
        """Fixture para MicroCTKECIntegrator"""
        return MicroCTKECIntegrator()
    
    @pytest.fixture
    def sample_microct_data(self):
        """Fixture para dados MicroCT de teste"""
        return MicroCTData(
            sample_id="test_sample",
            material_type="PCL",
            voxel_size_um=10.0,
            image_dimensions=(512, 512, 512),
            bit_depth=16,
            threshold_method="Otsu",
            porosity_percent=75.0,
            porosity_sd=2.0,
            pore_size_mean_um=200.0,
            pore_size_sd_um=50.0,
            connectivity_percent=85.0,
            connectivity_sd=3.0
        )
    
    @pytest.mark.asyncio
    async def test_microct_to_kec_conversion(self, integrator, sample_microct_data):
        """Testa conversão MicroCT para KEC"""
        result = await integrator.microct_to_kec(
            microct_data=sample_microct_data,
            material_type="PCL"
        )
        
        assert result is not None
        assert isinstance(result, IntegrationResult)
        assert result.success
        
        # Verificar que os parâmetros KEC foram calculados
        assert result.kec_parameters is not None
        assert hasattr(result.kec_parameters, 'mean_curvature_um')
        assert hasattr(result.kec_parameters, 'structural_entropy')
        assert hasattr(result.kec_parameters, 'structural_coherence')
    
    @pytest.mark.asyncio
    async def test_kec_to_microct_conversion(self, integrator):
        """Testa conversão KEC para MicroCT"""
        kec_params = KECParameters(
            mean_curvature_um=0.01,
            structural_entropy=4.0,
            structural_coherence=0.8
        )
        
        microct_params = await integrator.kec_to_microct(
            kec_parameters=kec_params,
            material_type="PCL"
        )
        
        assert microct_params is not None
        assert isinstance(microct_params, dict)
    
    @pytest.mark.asyncio
    async def test_integration_validation(self, integrator, sample_microct_data):
        """Testa validação da integração"""
        # Converter MicroCT para KEC
        integration_result = await integrator.microct_to_kec(
            microct_data=sample_microct_data,
            material_type="PCL"
        )
        
        # Validar integração
        validation_scores = await integrator.validate_integration(
            microct_data=sample_microct_data,
            kec_parameters=integration_result.kec_parameters,
            material_type="PCL"
        )
        
        assert validation_scores is not None
        assert "overall_accuracy" in validation_scores
    
    @pytest.mark.asyncio
    async def test_cross_validation_with_literature(self, integrator, sample_microct_data):
        """Testa validação cruzada com literatura"""
        integration_result = await integrator.microct_to_kec(
            microct_data=sample_microct_data,
            material_type="PCL"
        )
        
        cross_validation = await integrator.cross_validate_with_literature(
            microct_data=sample_microct_data,
            kec_parameters=integration_result.kec_parameters,
            material_type="PCL"
        )
        
        assert cross_validation is not None
        assert "status" in cross_validation
    
    def test_integration_stats(self, integrator):
        """Testa estatísticas de integração"""
        stats = integrator.get_integration_stats()
        
        assert "mapping_rules_count" in stats
        assert "material_types" in stats
        assert "validation_datasets" in stats


class TestBatchProcessor:
    """Testes para BatchProcessor"""
    
    @pytest.fixture
    def batch_processor(self):
        """Fixture para BatchProcessor"""
        return BatchProcessor(max_workers=2, queue_size=10)
    
    @pytest.fixture
    def sample_geometries(self):
        """Fixture para geometrias de teste"""
        return [
            np.random.rand(32, 32, 32) for _ in range(5)
        ]
    
    @pytest.fixture
    def optimization_config(self):
        """Fixture para configuração de otimização"""
        return OptimizationConfig(
            algorithm="nsga2",
            max_iterations=10,
            population_size=10,
            convergence_tolerance=1e-3
        )
    
    @pytest.mark.asyncio
    async def test_batch_submission(self, batch_processor, sample_geometries, optimization_config):
        """Testa submissão de batch"""
        batch_id = await batch_processor.submit_batch(
            geometries=sample_geometries,
            optimization_config=optimization_config,
            priority=JobPriority.NORMAL
        )
        
        assert batch_id is not None
        assert isinstance(batch_id, str)
        
        # Verificar status do batch
        status = await batch_processor.get_batch_status(batch_id)
        assert status is not None
        assert status.total_jobs == len(sample_geometries)
        assert status.pending_jobs == len(sample_geometries)
    
    @pytest.mark.asyncio
    async def test_batch_processing(self, batch_processor, sample_geometries, optimization_config):
        """Testa processamento de batch"""
        # Iniciar processador
        await batch_processor.start()
        
        try:
            # Submeter batch
            batch_id = await batch_processor.submit_batch(
                geometries=sample_geometries,
                optimization_config=optimization_config
            )
            
            # Aguardar processamento
            await asyncio.sleep(2.0)
            
            # Verificar resultados
            results = await batch_processor.get_batch_results(batch_id)
            assert results is not None
            assert results.total_jobs == len(sample_geometries)
            
        finally:
            # Parar processador
            await batch_processor.stop()
    
    @pytest.mark.asyncio
    async def test_batch_cancellation(self, batch_processor, sample_geometries, optimization_config):
        """Testa cancelamento de batch"""
        batch_id = await batch_processor.submit_batch(
            geometries=sample_geometries,
            optimization_config=optimization_config
        )
        
        # Cancelar batch
        success = await batch_processor.cancel_batch(batch_id)
        assert success
        
        # Verificar status
        status = await batch_processor.get_batch_status(batch_id)
        assert status.cancelled_jobs > 0
    
    @pytest.mark.asyncio
    async def test_batch_pause_resume(self, batch_processor, sample_geometries, optimization_config):
        """Testa pausar e retomar batch"""
        batch_id = await batch_processor.submit_batch(
            geometries=sample_geometries,
            optimization_config=optimization_config
        )
        
        # Pausar batch
        success = await batch_processor.pause_batch(batch_id)
        assert success
        
        # Retomar batch
        success = await batch_processor.resume_batch(batch_id)
        assert success
    
    def test_processor_stats(self, batch_processor):
        """Testa estatísticas do processador"""
        stats = batch_processor.get_processor_stats()
        
        assert "is_running" in stats
        assert "max_workers" in stats
        assert "active_workers" in stats
        assert "queue_size" in stats
        assert "active_jobs" in stats
        assert "completed_jobs" in stats


class TestResultsExporter:
    """Testes para ResultsExporter"""
    
    @pytest.fixture
    def exporter(self):
        """Fixture para ResultsExporter"""
        return ResultsExporter()
    
    @pytest.fixture
    def sample_optimization_results(self):
        """Fixture para resultados de otimização de teste"""
        results = []
        for i in range(3):
            result = OptimizationResult(
                success=True,
                optimal_parameters={
                    "mean_curvature_um": 0.01 + i * 0.001,
                    "structural_entropy": 4.0 + i * 0.1,
                    "structural_coherence": 0.8 + i * 0.01
                },
                objective_values={
                    "curvature_error": 0.1 + i * 0.01,
                    "entropy_error": 0.2 + i * 0.01,
                    "coherence_error": 0.15 + i * 0.01
                },
                iterations=10 + i,
                execution_time=5.0 + i,
                convergence_history=[],
                message=f"Test result {i}"
            )
            results.append(result)
        return results
    
    @pytest.fixture
    def sample_mesh(self):
        """Fixture para malha de teste"""
        return Mesh3D(
            vertices=np.random.rand(100, 3),
            faces=np.random.randint(0, 100, (50, 3)),
            normals=None,
            metadata={"type": "test_mesh"}
        )
    
    @pytest.mark.asyncio
    async def test_export_optimization_results_csv(self, exporter, sample_optimization_results):
        """Testa export de resultados para CSV"""
        result = await exporter.export_optimization_results(
            results=sample_optimization_results,
            format="csv",
            include_metadata=True
        )
        
        assert result is not None
        assert isinstance(result, ExportResult)
        assert result.success
        assert result.format == "csv"
        assert result.file_size > 0
    
    @pytest.mark.asyncio
    async def test_export_optimization_results_json(self, exporter, sample_optimization_results):
        """Testa export de resultados para JSON"""
        result = await exporter.export_optimization_results(
            results=sample_optimization_results,
            format="json",
            include_metadata=True
        )
        
        assert result is not None
        assert isinstance(result, ExportResult)
        assert result.success
        assert result.format == "json"
        assert result.file_size > 0
    
    @pytest.mark.asyncio
    async def test_export_mesh_stl(self, exporter, sample_mesh):
        """Testa export de malha para STL"""
        result = await exporter.export_mesh(
            mesh_data=sample_mesh,
            format="stl"
        )
        
        assert result is not None
        assert isinstance(result, ExportResult)
        assert result.success
        assert result.format == "stl"
        assert result.file_size > 0
    
    @pytest.mark.asyncio
    async def test_export_mesh_obj(self, exporter, sample_mesh):
        """Testa export de malha para OBJ"""
        result = await exporter.export_mesh(
            mesh_data=sample_mesh,
            format="obj"
        )
        
        assert result is not None
        assert isinstance(result, ExportResult)
        assert result.success
        assert result.format == "obj"
        assert result.file_size > 0
    
    @pytest.mark.asyncio
    async def test_export_batch_results(self, exporter, sample_optimization_results):
        """Testa export de resultados em batch"""
        result = await exporter.export_batch_results(
            batch_results=sample_optimization_results,
            format="zip"
        )
        
        assert result is not None
        assert isinstance(result, ExportResult)
        assert result.success
        assert result.format == "zip"
        assert result.file_size > 0
    
    def test_export_stats(self, exporter):
        """Testa estatísticas de export"""
        stats = exporter.get_export_stats()
        
        assert "total_exports" in stats
        assert "export_history" in stats
        assert "export_dir" in stats
        assert "recent_exports" in stats


class TestPerformance:
    """Testes de performance"""
    
    @pytest.mark.asyncio
    async def test_optimization_performance(self):
        """Testa performance da otimização"""
        optimizer = GeometryOptimizer(
            algorithm="nsga2",
            max_iterations=20,
            population_size=10
        )
        
        geometry = np.random.rand(16, 16, 16)
        target_kec = {
            "mean_curvature_um": 0.01,
            "structural_entropy": 4.0,
            "structural_coherence": 0.8
        }
        
        start_time = time.time()
        result = await optimizer.optimize_kec_parameters(
            initial_geometry=geometry,
            target_kec=target_kec,
            constraints=[],
            objectives=[]
        )
        execution_time = time.time() - start_time
        
        # Verificar que a otimização foi executada em tempo razoável
        assert execution_time < 30.0  # Menos de 30 segundos
        assert result.success
    
    @pytest.mark.asyncio
    async def test_generation_performance(self):
        """Testa performance da geração"""
        generator = ScaffoldGenerator()
        params = ScaffoldParameters(
            dimensions=(32, 32, 32),
            voxel_size=10.0,
            target_porosity=0.7
        )
        
        start_time = time.time()
        result = await generator.generate_tpms("gyroid", params)
        execution_time = time.time() - start_time
        
        # Verificar que a geração foi executada em tempo razoável
        assert execution_time < 10.0  # Menos de 10 segundos
        assert result.success
    
    @pytest.mark.asyncio
    async def test_batch_processing_performance(self):
        """Testa performance do processamento em batch"""
        processor = BatchProcessor(max_workers=2, queue_size=10)
        
        # Criar geometrias de teste
        geometries = [np.random.rand(16, 16, 16) for _ in range(5)]
        config = OptimizationConfig(
            algorithm="nsga2",
            max_iterations=5,
            population_size=5
        )
        
        await processor.start()
        
        try:
            start_time = time.time()
            batch_id = await processor.submit_batch(geometries, config)
            
            # Aguardar processamento
            await asyncio.sleep(3.0)
            
            results = await processor.get_batch_results(batch_id)
            execution_time = time.time() - start_time
            
            # Verificar que o batch foi processado em tempo razoável
            assert execution_time < 60.0  # Menos de 1 minuto
            assert results is not None
            
        finally:
            await processor.stop()


if __name__ == "__main__":
    # Executar testes
    pytest.main([__file__, "-v", "--tb=short"])
