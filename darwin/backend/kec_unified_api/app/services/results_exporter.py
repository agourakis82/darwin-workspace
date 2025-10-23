"""
Results Exporter Service
Export optimization results in various formats
"""

import asyncio
import logging
import time
import uuid
from typing import Dict, List, Any, Optional, Union, BinaryIO
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
import json
import csv
import io
import zipfile

import numpy as np

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

try:
    import h5py
    H5PY_AVAILABLE = True
except ImportError:
    H5PY_AVAILABLE = False

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

# Import services
from .geometry_optimizer import OptimizationResult
from .scaffold_generator import GenerationResult
from .mesh_modifier import MeshModificationResult
from .kec_optimization_pipeline import PipelineResult
# from .microct_validation import MicroCTData, MicroCTValidationResult
# from .kec_calculator import KECParameters

logger = logging.getLogger(__name__)


@dataclass
class KECParameters:
    """Parâmetros KEC"""
    mean_curvature_um: float
    structural_entropy: float
    structural_coherence: float


@dataclass
class MicroCTData:
    """Dados MicroCT simulados"""
    sample_id: str
    material_type: str
    voxel_size_um: float
    porosity_percent: float
    mean_curvature_um: float
    structural_entropy: float
    structural_coherence: float


@dataclass
class MicroCTValidationResult:
    """Resultado de validação MicroCT"""
    success: bool
    validation_score: float
    message: str


@dataclass
class ExportRequest:
    """Export request definition"""
    export_id: str
    format: str  # "csv", "excel", "json", "hdf5", "pdf", "stl", "obj"
    data: Any
    filename: Optional[str] = None
    include_metadata: bool = True
    include_visualizations: bool = False
    compression: bool = False


@dataclass
class ExportResult:
    """Export result"""
    success: bool
    export_id: str
    filename: str
    file_size: int
    format: str
    export_time: float
    message: str = ""


class ResultsExporter:
    """
    Results exporter for optimization data
    
    Features:
    - Multiple export formats (CSV, Excel, JSON, HDF5, PDF, STL, OBJ)
    - Batch export capabilities
    - Compression support
    - Metadata inclusion
    - Visualization export
    - Progress tracking
    """
    
    def __init__(self, export_dir: str = "/tmp/exports"):
        """
        Initialize results exporter
        
        Args:
            export_dir: Directory for exported files
        """
        self.export_dir = Path(export_dir)
        self.export_dir.mkdir(parents=True, exist_ok=True)
        
        # Export statistics
        self.total_exports = 0
        self.export_history: List[ExportResult] = []
        
        logger.info("Results Exporter initialized")
    
    async def export_optimization_results(
        self,
        results: List[OptimizationResult],
        format: str = "csv",
        filename: Optional[str] = None,
        include_metadata: bool = True
    ) -> ExportResult:
        """
        Export optimization results
        
        Args:
            results: List of optimization results
            format: Export format
            filename: Optional filename
            include_metadata: Include metadata in export
            
        Returns:
            Export result
        """
        start_time = time.time()
        export_id = str(uuid.uuid4())
        
        try:
            logger.info(f"Exporting {len(results)} optimization results in {format} format")
            
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"optimization_results_{timestamp}.{format}"
            
            filepath = self.export_dir / filename
            
            # Export based on format
            if format == "csv":
                await self._export_csv(results, filepath, include_metadata)
            elif format == "excel":
                await self._export_excel(results, filepath, include_metadata)
            elif format == "json":
                await self._export_json(results, filepath, include_metadata)
            elif format == "hdf5":
                await self._export_hdf5(results, filepath, include_metadata)
            else:
                raise ValueError(f"Unsupported export format: {format}")
            
            # Get file size
            file_size = filepath.stat().st_size
            
            result = ExportResult(
                success=True,
                export_id=export_id,
                filename=filename,
                file_size=file_size,
                format=format,
                export_time=time.time() - start_time,
                message=f"Successfully exported {len(results)} results"
            )
            
            self.export_history.append(result)
            self.total_exports += 1
            
            logger.info(f"Export completed: {filename} ({file_size} bytes)")
            return result
            
        except Exception as e:
            logger.error(f"Export failed: {e}")
            return ExportResult(
                success=False,
                export_id=export_id,
                filename=filename or "unknown",
                file_size=0,
                format=format,
                export_time=time.time() - start_time,
                message=str(e)
            )
    
    async def export_pipeline_results(
        self,
        result: PipelineResult,
        format: str = "json",
        filename: Optional[str] = None,
        include_visualizations: bool = False
    ) -> ExportResult:
        """
        Export pipeline results
        
        Args:
            result: Pipeline result
            format: Export format
            filename: Optional filename
            include_visualizations: Include visualizations
            
        Returns:
            Export result
        """
        start_time = time.time()
        export_id = str(uuid.uuid4())
        
        try:
            logger.info(f"Exporting pipeline results in {format} format")
            
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"pipeline_results_{timestamp}.{format}"
            
            filepath = self.export_dir / filename
            
            # Export based on format
            if format == "json":
                await self._export_pipeline_json(result, filepath, include_visualizations)
            elif format == "pdf":
                await self._export_pipeline_pdf(result, filepath, include_visualizations)
            elif format == "hdf5":
                await self._export_pipeline_hdf5(result, filepath, include_visualizations)
            else:
                raise ValueError(f"Unsupported export format for pipeline: {format}")
            
            # Get file size
            file_size = filepath.stat().st_size
            
            result = ExportResult(
                success=True,
                export_id=export_id,
                filename=filename,
                file_size=file_size,
                format=format,
                export_time=time.time() - start_time,
                message="Successfully exported pipeline results"
            )
            
            self.export_history.append(result)
            self.total_exports += 1
            
            logger.info(f"Pipeline export completed: {filename} ({file_size} bytes)")
            return result
            
        except Exception as e:
            logger.error(f"Pipeline export failed: {e}")
            return ExportResult(
                success=False,
                export_id=export_id,
                filename=filename or "unknown",
                file_size=0,
                format=format,
                export_time=time.time() - start_time,
                message=str(e)
            )
    
    async def export_mesh(
        self,
        mesh_data: Any,
        format: str = "stl",
        filename: Optional[str] = None
    ) -> ExportResult:
        """
        Export 3D mesh
        
        Args:
            mesh_data: Mesh data
            format: Export format (stl, obj, ply)
            filename: Optional filename
            
        Returns:
            Export result
        """
        start_time = time.time()
        export_id = str(uuid.uuid4())
        
        try:
            logger.info(f"Exporting mesh in {format} format")
            
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"mesh_{timestamp}.{format}"
            
            filepath = self.export_dir / filename
            
            # Export mesh based on format
            if format == "stl":
                await self._export_stl(mesh_data, filepath)
            elif format == "obj":
                await self._export_obj(mesh_data, filepath)
            elif format == "ply":
                await self._export_ply(mesh_data, filepath)
            else:
                raise ValueError(f"Unsupported mesh format: {format}")
            
            # Get file size
            file_size = filepath.stat().st_size
            
            result = ExportResult(
                success=True,
                export_id=export_id,
                filename=filename,
                file_size=file_size,
                format=format,
                export_time=time.time() - start_time,
                message="Successfully exported mesh"
            )
            
            self.export_history.append(result)
            self.total_exports += 1
            
            logger.info(f"Mesh export completed: {filename} ({file_size} bytes)")
            return result
            
        except Exception as e:
            logger.error(f"Mesh export failed: {e}")
            return ExportResult(
                success=False,
                export_id=export_id,
                filename=filename or "unknown",
                file_size=0,
                format=format,
                export_time=time.time() - start_time,
                message=str(e)
            )
    
    async def export_batch_results(
        self,
        batch_results: List[Any],
        format: str = "zip",
        filename: Optional[str] = None
    ) -> ExportResult:
        """
        Export batch results as archive
        
        Args:
            batch_results: List of batch results
            format: Archive format (zip, tar)
            filename: Optional filename
            
        Returns:
            Export result
        """
        start_time = time.time()
        export_id = str(uuid.uuid4())
        
        try:
            logger.info(f"Exporting batch results in {format} format")
            
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"batch_results_{timestamp}.{format}"
            
            filepath = self.export_dir / filename
            
            # Create archive
            if format == "zip":
                await self._export_zip(batch_results, filepath)
            else:
                raise ValueError(f"Unsupported archive format: {format}")
            
            # Get file size
            file_size = filepath.stat().st_size
            
            result = ExportResult(
                success=True,
                export_id=export_id,
                filename=filename,
                file_size=file_size,
                format=format,
                export_time=time.time() - start_time,
                message=f"Successfully exported {len(batch_results)} batch results"
            )
            
            self.export_history.append(result)
            self.total_exports += 1
            
            logger.info(f"Batch export completed: {filename} ({file_size} bytes)")
            return result
            
        except Exception as e:
            logger.error(f"Batch export failed: {e}")
            return ExportResult(
                success=False,
                export_id=export_id,
                filename=filename or "unknown",
                file_size=0,
                format=format,
                export_time=time.time() - start_time,
                message=str(e)
            )
    
    async def _export_csv(
        self,
        results: List[OptimizationResult],
        filepath: Path,
        include_metadata: bool
    ):
        """Export results to CSV"""
        if not PANDAS_AVAILABLE:
            # Fallback to basic CSV
            with open(filepath, 'w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                
                # Write header
                header = ['success', 'iterations', 'execution_time', 'message']
                if include_metadata:
                    header.extend(['optimal_parameters', 'objective_values'])
                writer.writerow(header)
                
                # Write data
                for result in results:
                    row = [
                        result.success,
                        result.iterations,
                        result.execution_time,
                        result.message
                    ]
                    if include_metadata:
                        row.extend([
                            json.dumps(result.optimal_parameters),
                            json.dumps(result.objective_values)
                        ])
                    writer.writerow(row)
        else:
            # Use pandas for better CSV handling
            data = []
            for result in results:
                row = {
                    'success': result.success,
                    'iterations': result.iterations,
                    'execution_time': result.execution_time,
                    'message': result.message
                }
                if include_metadata:
                    row['optimal_parameters'] = json.dumps(result.optimal_parameters)
                    row['objective_values'] = json.dumps(result.objective_values)
                data.append(row)
            
            df = pd.DataFrame(data)
            df.to_csv(filepath, index=False)
    
    async def _export_excel(
        self,
        results: List[OptimizationResult],
        filepath: Path,
        include_metadata: bool
    ):
        """Export results to Excel"""
        if not PANDAS_AVAILABLE:
            raise ImportError("Pandas required for Excel export")
        
        data = []
        for result in results:
            row = {
                'success': result.success,
                'iterations': result.iterations,
                'execution_time': result.execution_time,
                'message': result.message
            }
            if include_metadata:
                row['optimal_parameters'] = json.dumps(result.optimal_parameters)
                row['objective_values'] = json.dumps(result.objective_values)
            data.append(row)
        
        df = pd.DataFrame(data)
        df.to_excel(filepath, index=False, engine='openpyxl')
    
    async def _export_json(
        self,
        results: List[OptimizationResult],
        filepath: Path,
        include_metadata: bool
    ):
        """Export results to JSON"""
        export_data = {
            "export_info": {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "total_results": len(results),
                "include_metadata": include_metadata
            },
            "results": []
        }
        
        for result in results:
            result_data = {
                "success": result.success,
                "iterations": result.iterations,
                "execution_time": result.execution_time,
                "message": result.message
            }
            
            if include_metadata:
                result_data.update({
                    "optimal_parameters": result.optimal_parameters,
                    "objective_values": result.objective_values,
                    "convergence_history": result.convergence_history
                })
            
            export_data["results"].append(result_data)
        
        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2, default=str)
    
    async def _export_hdf5(
        self,
        results: List[OptimizationResult],
        filepath: Path,
        include_metadata: bool
    ):
        """Export results to HDF5"""
        if not H5PY_AVAILABLE:
            raise ImportError("h5py required for HDF5 export")
        
        with h5py.File(filepath, 'w') as f:
            # Create groups
            results_group = f.create_group('results')
            metadata_group = f.create_group('metadata')
            
            # Export metadata
            metadata_group.attrs['timestamp'] = datetime.now(timezone.utc).isoformat()
            metadata_group.attrs['total_results'] = len(results)
            metadata_group.attrs['include_metadata'] = include_metadata
            
            # Export results
            for i, result in enumerate(results):
                result_group = results_group.create_group(f'result_{i}')
                
                result_group.attrs['success'] = result.success
                result_group.attrs['iterations'] = result.iterations
                result_group.attrs['execution_time'] = result.execution_time
                result_group.attrs['message'] = result.message
                
                if include_metadata:
                    # Store parameters as datasets
                    if result.optimal_parameters:
                        params_group = result_group.create_group('optimal_parameters')
                        for key, value in result.optimal_parameters.items():
                            params_group.attrs[key] = value
                    
                    if result.objective_values:
                        obj_group = result_group.create_group('objective_values')
                        for key, value in result.objective_values.items():
                            obj_group.attrs[key] = value
    
    async def _export_pipeline_json(
        self,
        result: PipelineResult,
        filepath: Path,
        include_visualizations: bool
    ):
        """Export pipeline results to JSON"""
        export_data = {
            "export_info": {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "include_visualizations": include_visualizations
            },
            "pipeline_result": {
                "success": result.success,
                "job_id": result.job_id,
                "iterations_completed": result.iterations_completed,
                "execution_time": result.execution_time,
                "message": result.message,
                "convergence_metrics": result.convergence_metrics,
                "optimization_history": result.optimization_history
            }
        }
        
        if result.final_geometry is not None:
            export_data["pipeline_result"]["final_geometry"] = result.final_geometry.tolist()
        
        if result.final_kec:
            export_data["pipeline_result"]["final_kec"] = asdict(result.final_kec)
        
        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2, default=str)
    
    async def _export_pipeline_pdf(
        self,
        result: PipelineResult,
        filepath: Path,
        include_visualizations: bool
    ):
        """Export pipeline results to PDF"""
        if not REPORTLAB_AVAILABLE:
            raise ImportError("ReportLab required for PDF export")
        
        doc = SimpleDocTemplate(str(filepath), pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=1  # Center alignment
        )
        story.append(Paragraph("KEC Optimization Pipeline Results", title_style))
        story.append(Spacer(1, 12))
        
        # Summary
        story.append(Paragraph("Summary", styles['Heading2']))
        summary_data = [
            ['Status', 'Success' if result.success else 'Failed'],
            ['Job ID', result.job_id],
            ['Iterations Completed', str(result.iterations_completed)],
            ['Execution Time', f"{result.execution_time:.2f} seconds"],
            ['Message', result.message]
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 4*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 12))
        
        # Convergence metrics
        if result.convergence_metrics:
            story.append(Paragraph("Convergence Metrics", styles['Heading2']))
            metrics_data = [['Metric', 'Value']]
            for key, value in result.convergence_metrics.items():
                metrics_data.append([key, f"{value:.4f}"])
            
            metrics_table = Table(metrics_data, colWidths=[3*inch, 3*inch])
            metrics_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(metrics_table)
            story.append(Spacer(1, 12))
        
        # Build PDF
        doc.build(story)
    
    async def _export_pipeline_hdf5(
        self,
        result: PipelineResult,
        filepath: Path,
        include_visualizations: bool
    ):
        """Export pipeline results to HDF5"""
        if not H5PY_AVAILABLE:
            raise ImportError("h5py required for HDF5 export")
        
        with h5py.File(filepath, 'w') as f:
            # Metadata
            f.attrs['timestamp'] = datetime.now(timezone.utc).isoformat()
            f.attrs['success'] = result.success
            f.attrs['job_id'] = result.job_id
            f.attrs['iterations_completed'] = result.iterations_completed
            f.attrs['execution_time'] = result.execution_time
            f.attrs['message'] = result.message
            
            # Final geometry
            if result.final_geometry is not None:
                f.create_dataset('final_geometry', data=result.final_geometry)
            
            # Final KEC parameters
            if result.final_kec:
                kec_group = f.create_group('final_kec')
                for key, value in asdict(result.final_kec).items():
                    kec_group.attrs[key] = value
            
            # Convergence metrics
            if result.convergence_metrics:
                metrics_group = f.create_group('convergence_metrics')
                for key, value in result.convergence_metrics.items():
                    metrics_group.attrs[key] = value
            
            # Optimization history
            if result.optimization_history:
                history_group = f.create_group('optimization_history')
                for i, entry in enumerate(result.optimization_history):
                    entry_group = history_group.create_group(f'iteration_{i}')
                    entry_group.attrs['iteration'] = entry.get('iteration', i)
                    entry_group.attrs['timestamp'] = entry.get('timestamp', '')
                    
                    # Store KEC parameters
                    if 'kec_parameters' in entry:
                        kec_group = entry_group.create_group('kec_parameters')
                        for key, value in entry['kec_parameters'].items():
                            kec_group.attrs[key] = value
    
    async def _export_stl(self, mesh_data: Any, filepath: Path):
        """Export mesh to STL format"""
        # Simple STL export
        with open(filepath, 'w') as f:
            f.write("solid scaffold\n")
            
            if hasattr(mesh_data, 'faces') and hasattr(mesh_data, 'vertices'):
                for face in mesh_data.faces:
                    if len(face) >= 3:
                        v1, v2, v3 = mesh_data.vertices[face[:3]]
                        f.write(f"  facet normal 0 0 0\n")
                        f.write(f"    outer loop\n")
                        f.write(f"      vertex {v1[0]} {v1[1]} {v1[2]}\n")
                        f.write(f"      vertex {v2[0]} {v2[1]} {v2[2]}\n")
                        f.write(f"      vertex {v3[0]} {v3[1]} {v3[2]}\n")
                        f.write(f"    endloop\n")
                        f.write(f"  endfacet\n")
            
            f.write("endsolid scaffold\n")
    
    async def _export_obj(self, mesh_data: Any, filepath: Path):
        """Export mesh to OBJ format"""
        with open(filepath, 'w') as f:
            f.write("# OBJ file generated by KEC Optimization System\n")
            
            if hasattr(mesh_data, 'vertices'):
                for vertex in mesh_data.vertices:
                    f.write(f"v {vertex[0]} {vertex[1]} {vertex[2]}\n")
            
            if hasattr(mesh_data, 'faces'):
                for face in mesh_data.faces:
                    if len(face) >= 3:
                        # OBJ uses 1-based indexing
                        face_indices = [str(idx + 1) for idx in face[:3]]
                        f.write(f"f {' '.join(face_indices)}\n")
    
    async def _export_ply(self, mesh_data: Any, filepath: Path):
        """Export mesh to PLY format"""
        with open(filepath, 'w') as f:
            f.write("ply\n")
            f.write("format ascii 1.0\n")
            
            if hasattr(mesh_data, 'vertices') and hasattr(mesh_data, 'faces'):
                f.write(f"element vertex {len(mesh_data.vertices)}\n")
                f.write("property float x\n")
                f.write("property float y\n")
                f.write("property float z\n")
                f.write(f"element face {len(mesh_data.faces)}\n")
                f.write("property list uchar int vertex_indices\n")
                f.write("end_header\n")
                
                # Write vertices
                for vertex in mesh_data.vertices:
                    f.write(f"{vertex[0]} {vertex[1]} {vertex[2]}\n")
                
                # Write faces
                for face in mesh_data.faces:
                    if len(face) >= 3:
                        f.write(f"3 {face[0]} {face[1]} {face[2]}\n")
    
    async def _export_zip(self, batch_results: List[Any], filepath: Path):
        """Export batch results as ZIP archive"""
        with zipfile.ZipFile(filepath, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for i, result in enumerate(batch_results):
                # Create individual result file
                result_filename = f"result_{i}.json"
                result_data = json.dumps(asdict(result), indent=2, default=str)
                
                # Add to ZIP
                zipf.writestr(result_filename, result_data)
    
    def get_export_stats(self) -> Dict[str, Any]:
        """Get export statistics"""
        return {
            "total_exports": self.total_exports,
            "export_history": len(self.export_history),
            "export_dir": str(self.export_dir),
            "recent_exports": [
                {
                    "filename": result.filename,
                    "format": result.format,
                    "file_size": result.file_size,
                    "export_time": result.export_time,
                    "success": result.success
                }
                for result in self.export_history[-10:]  # Last 10 exports
            ]
        }


# Singleton instance
_results_exporter: Optional[ResultsExporter] = None


def get_results_exporter() -> ResultsExporter:
    """Get or create singleton results exporter"""
    global _results_exporter
    if _results_exporter is None:
        _results_exporter = ResultsExporter()
    return _results_exporter
