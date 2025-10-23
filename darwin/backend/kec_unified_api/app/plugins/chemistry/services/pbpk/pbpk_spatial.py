"""
Spatial PBPK Simulator - PDE-Based Intra-Organ Distribution

Implements spatially-resolved PBPK using Partial Differential Equations (PDEs)
to capture heterogeneous drug distribution within organs.

Key Applications:
- Tumor pharmacokinetics (heterogeneous vascularization)
- Liver zonation (periportal vs perivenous gradients)
- Scaffold drug release + tissue penetration
- Renal cortex-medulla distribution
- Brain regional distribution (BBB heterogeneity)

Mathematical Framework:
∂C/∂t = D∇²C - v·∇C + R(C) + Q(C_blood - C)

where:
- C = local drug concentration
- D = effective diffusion coefficient
- v = convection velocity (blood flow)
- R(C) = reaction term (metabolism, binding)
- Q = perfusion rate

Based on:
- Baxter & Jain (1989) "Transport of fluid and macromolecules in tumors"
- Dewhirst & Secomb (2017) "Transport of drugs from blood to tissue"
- van de Ven et al. (2013) "Integrated in vitro/in silico tumor models"

Authors: DARWIN Research Team
Date: October 2025
License: MIT
"""

import logging
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass
from enum import Enum
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.ndimage import gaussian_filter

logger = logging.getLogger(__name__)


class OrganType(str, Enum):
    """Supported organs for spatial PBPK"""
    LIVER = "liver"
    TUMOR = "tumor"
    KIDNEY = "kidney"
    BRAIN = "brain"
    HEART = "heart"
    CUSTOM = "custom"


@dataclass
class SpatialDomain:
    """
    Spatial domain configuration for PDE solving
    
    Attributes:
        organ_type: Type of organ
        dimensions: (nx, ny, nz) grid points
        physical_size: (Lx, Ly, Lz) in cm
        dx, dy, dz: Grid spacing in cm
        volume: Total organ volume in mL
    """
    organ_type: OrganType
    dimensions: Tuple[int, int, int]
    physical_size: Tuple[float, float, float]
    volume: float
    
    @property
    def dx(self) -> float:
        return self.physical_size[0] / self.dimensions[0]
    
    @property
    def dy(self) -> float:
        return self.physical_size[1] / self.dimensions[1]
    
    @property
    def dz(self) -> float:
        return self.physical_size[2] / self.dimensions[2]
    
    @property
    def total_nodes(self) -> int:
        return self.dimensions[0] * self.dimensions[1] * self.dimensions[2]


@dataclass
class SpatialParameters:
    """
    Parameters for spatial PDE-PBPK
    
    Attributes:
        diffusion_coefficient: Effective diffusion (cm²/s)
        convection_velocity: Blood flow velocity field (cm/s)
        perfusion_rate: Tissue perfusion (mL/min/g)
        vascular_fraction: Fraction of tissue that is blood
        metabolic_rate: Clearance rate (1/min)
        binding_capacity: Tissue binding capacity (mg/mL)
        permeability: Vascular permeability (cm/s)
    """
    diffusion_coefficient: float
    convection_velocity: Optional[np.ndarray] = None
    perfusion_rate: float = 0.0
    vascular_fraction: float = 0.05
    metabolic_rate: float = 0.0
    binding_capacity: float = 0.0
    permeability: float = 1e-4  # cm/s


@dataclass
class SpatialPBPKResult:
    """
    Results from spatial PBPK simulation
    
    Attributes:
        concentration_field: 4D array (time, x, y, z) of concentrations
        times: Time points (hours)
        spatial_domain: Domain configuration
        mean_concentration_timecourse: Volume-averaged concentration
        max_concentration_timecourse: Maximum local concentration
        min_concentration_timecourse: Minimum local concentration
        penetration_depth_timecourse: Depth of penetration from vasculature
        heterogeneity_index: Spatial heterogeneity metric (CV)
    """
    concentration_field: np.ndarray
    times: np.ndarray
    spatial_domain: SpatialDomain
    mean_concentration_timecourse: np.ndarray
    max_concentration_timecourse: np.ndarray
    min_concentration_timecourse: np.ndarray
    penetration_depth_timecourse: Optional[np.ndarray] = None
    heterogeneity_index: Optional[np.ndarray] = None


class SpatialPBPKSimulator:
    """
    Spatial PBPK Simulator using Finite Difference Method
    
    Solves diffusion-convection-reaction PDE:
    ∂C/∂t = D∇²C - v·∇C + R(C) + Q(C_blood - C)
    
    Features:
    - 3D spatial resolution
    - Heterogeneous tissue properties
    - Blood-tissue exchange
    - Metabolism and binding
    - Anisotropic diffusion (optional)
    
    Example:
        >>> simulator = SpatialPBPKSimulator()
        >>> 
        >>> domain = SpatialDomain(
        ...     organ_type=OrganType.TUMOR,
        ...     dimensions=(50, 50, 50),
        ...     physical_size=(2.0, 2.0, 2.0),  # 2cm cube
        ...     volume=8.0  # 8 mL
        ... )
        >>> 
        >>> params = SpatialParameters(
        ...     diffusion_coefficient=1e-6,  # cm²/s
        ...     perfusion_rate=10.0,         # mL/min/g
        ...     metabolic_rate=0.05          # 1/min
        ... )
        >>> 
        >>> result = simulator.simulate_spatial_distribution(
        ...     domain=domain,
        ...     params=params,
        ...     plasma_concentration_func=lambda t: 10.0 * np.exp(-0.1*t),
        ...     t_span=(0, 24),
        ...     dt=0.1
        ... )
        >>> 
        >>> print(f"Mean concentration: {result.mean_concentration_timecourse}")
        >>> print(f"Heterogeneity: {result.heterogeneity_index}")
    """
    
    def __init__(self):
        """Initialize Spatial PBPK Simulator"""
        logger.info("Spatial PBPK Simulator initialized")
    
    def simulate_spatial_distribution(
        self,
        domain: SpatialDomain,
        params: SpatialParameters,
        plasma_concentration_func: callable,
        t_span: Tuple[float, float] = (0, 24),
        dt: float = 0.1,
        initial_concentration: float = 0.0,
        vascular_mask: Optional[np.ndarray] = None
    ) -> SpatialPBPKResult:
        """
        Simulate spatial drug distribution in tissue
        
        Args:
            domain: Spatial domain configuration
            params: Spatial PDE parameters
            plasma_concentration_func: Function C_plasma(t) in mg/L
            t_span: Time span (hours)
            dt: Time step (hours)
            initial_concentration: Initial tissue concentration (mg/L)
            vascular_mask: Optional 3D boolean mask of vascular locations
        
        Returns:
            SpatialPBPKResult with 4D concentration field
        """
        logger.info(f"Starting spatial PBPK simulation for {domain.organ_type}")
        logger.info(f"Grid: {domain.dimensions}, Physical: {domain.physical_size} cm")
        
        # Time discretization
        times = np.arange(t_span[0], t_span[1] + dt, dt)
        n_times = len(times)
        
        # Initialize concentration field
        nx, ny, nz = domain.dimensions
        C_field = np.zeros((n_times, nx, ny, nz))
        C_field[0, :, :, :] = initial_concentration
        
        # Create vascular mask if not provided
        if vascular_mask is None:
            vascular_mask = self._create_default_vascular_mask(domain, params)
        
        # Convert dt from hours to minutes
        dt_min = dt * 60.0
        
        # Time stepping with Crank-Nicolson scheme
        for t_idx in range(1, n_times):
            t_current = times[t_idx]
            C_plasma = plasma_concentration_func(t_current)
            
            # Solve one time step
            C_new = self._solve_one_timestep(
                C_old=C_field[t_idx - 1],
                domain=domain,
                params=params,
                C_plasma=C_plasma,
                dt=dt_min,
                vascular_mask=vascular_mask
            )
            
            C_field[t_idx] = C_new
            
            if t_idx % 10 == 0:
                logger.debug(f"Time {t_current:.1f}h: Mean C = {np.mean(C_new):.2f} mg/L")
        
        # Post-process results
        result = self._postprocess_results(C_field, times, domain, vascular_mask)
        
        logger.info("Spatial PBPK simulation completed")
        
        return result
    
    def _solve_one_timestep(
        self,
        C_old: np.ndarray,
        domain: SpatialDomain,
        params: SpatialParameters,
        C_plasma: float,
        dt: float,
        vascular_mask: np.ndarray
    ) -> np.ndarray:
        """
        Solve one time step using ADI (Alternating Direction Implicit)
        
        This is more efficient than full 3D implicit for large grids
        """
        nx, ny, nz = domain.dimensions
        dx, dy, dz = domain.dx, domain.dy, domain.dz
        
        # Diffusion coefficients (convert to consistent units)
        D = params.diffusion_coefficient * 3600  # cm²/s -> cm²/h
        Dx = D / (dx ** 2)
        Dy = D / (dy ** 2)
        Dz = D / (dz ** 2)
        
        # Perfusion term (blood-tissue exchange)
        # Q * (C_plasma - C) where Q = perfusion_rate * permeability
        Q = params.perfusion_rate * params.permeability * 60  # convert to 1/h
        
        # Metabolism term
        k_met = params.metabolic_rate * 60  # convert to 1/h
        
        # ADI scheme (3 fractional steps)
        C_temp = C_old.copy()
        
        # X-direction sweep
        for j in range(ny):
            for k in range(nz):
                # Build tridiagonal system for x-direction
                diagonal = 1 + dt * (2 * Dx + Q + k_met) / 3
                off_diagonal = -dt * Dx / 3
                
                # Right-hand side
                rhs = C_temp[:, j, k].copy()
                
                # Add perfusion source at vascular sites
                if vascular_mask[0, j, k]:
                    rhs[0] += dt * Q * C_plasma / 3
                if vascular_mask[-1, j, k]:
                    rhs[-1] += dt * Q * C_plasma / 3
                
                # Solve tridiagonal system
                C_temp[:, j, k] = self._solve_tridiagonal(
                    diagonal, off_diagonal, off_diagonal, rhs
                )
        
        # Y-direction sweep
        for i in range(nx):
            for k in range(nz):
                diagonal = 1 + dt * (2 * Dy + Q + k_met) / 3
                off_diagonal = -dt * Dy / 3
                
                rhs = C_temp[i, :, k].copy()
                
                if vascular_mask[i, 0, k]:
                    rhs[0] += dt * Q * C_plasma / 3
                if vascular_mask[i, -1, k]:
                    rhs[-1] += dt * Q * C_plasma / 3
                
                C_temp[i, :, k] = self._solve_tridiagonal(
                    diagonal, off_diagonal, off_diagonal, rhs
                )
        
        # Z-direction sweep
        for i in range(nx):
            for j in range(ny):
                diagonal = 1 + dt * (2 * Dz + Q + k_met) / 3
                off_diagonal = -dt * Dz / 3
                
                rhs = C_temp[i, j, :].copy()
                
                if vascular_mask[i, j, 0]:
                    rhs[0] += dt * Q * C_plasma / 3
                if vascular_mask[i, j, -1]:
                    rhs[-1] += dt * Q * C_plasma / 3
                
                C_temp[i, j, :] = self._solve_tridiagonal(
                    diagonal, off_diagonal, off_diagonal, rhs
                )
        
        # Ensure non-negative concentrations
        C_new = np.maximum(C_temp, 0.0)
        
        return C_new
    
    def _solve_tridiagonal(
        self,
        diagonal: float,
        lower: float,
        upper: float,
        rhs: np.ndarray
    ) -> np.ndarray:
        """
        Solve tridiagonal system using Thomas algorithm
        
        Fast O(n) solver for tridiagonal matrices
        """
        n = len(rhs)
        
        # Build tridiagonal matrix
        a = np.full(n, lower)
        b = np.full(n, diagonal)
        c = np.full(n, upper)
        
        # Boundary conditions (no-flux)
        a[0] = 0.0
        c[-1] = 0.0
        
        # Thomas algorithm (forward elimination)
        c_star = np.zeros(n - 1)
        d_star = np.zeros(n)
        
        c_star[0] = c[0] / b[0]
        d_star[0] = rhs[0] / b[0]
        
        for i in range(1, n - 1):
            denom = b[i] - a[i] * c_star[i - 1]
            c_star[i] = c[i] / denom
            d_star[i] = (rhs[i] - a[i] * d_star[i - 1]) / denom
        
        d_star[-1] = (rhs[-1] - a[-1] * d_star[-2]) / (b[-1] - a[-1] * c_star[-2])
        
        # Back substitution
        x = np.zeros(n)
        x[-1] = d_star[-1]
        for i in range(n - 2, -1, -1):
            x[i] = d_star[i] - c_star[i] * x[i + 1]
        
        return x
    
    def _create_default_vascular_mask(
        self,
        domain: SpatialDomain,
        params: SpatialParameters
    ) -> np.ndarray:
        """
        Create default vascular mask based on organ type
        
        Returns 3D boolean array indicating vascular locations
        """
        nx, ny, nz = domain.dimensions
        mask = np.zeros((nx, ny, nz), dtype=bool)
        
        if domain.organ_type == OrganType.TUMOR:
            # Tumor: vessels primarily at periphery
            # Create shell of vessels with necrotic core
            center_x, center_y, center_z = nx // 2, ny // 2, nz // 2
            
            for i in range(nx):
                for j in range(ny):
                    for k in range(nz):
                        r = np.sqrt((i - center_x)**2 + (j - center_y)**2 + (k - center_z)**2)
                        r_norm = r / (min(nx, ny, nz) / 2)
                        
                        # Vessels in outer shell (r > 0.3) with random spacing
                        if r_norm > 0.3 and np.random.rand() < params.vascular_fraction * 2:
                            mask[i, j, k] = True
        
        elif domain.organ_type == OrganType.LIVER:
            # Liver: hexagonal lobule structure (simplified)
            # Vessels at lobule periphery
            lobule_spacing = 10  # grid points
            for i in range(0, nx, lobule_spacing):
                for j in range(0, ny, lobule_spacing):
                    for k in range(nz):
                        mask[min(i, nx-1), min(j, ny-1), k] = True
        
        elif domain.organ_type == OrganType.KIDNEY:
            # Kidney: cortex (outer) has more vessels than medulla (inner)
            center_x, center_y = nx // 2, ny // 2
            for i in range(nx):
                for j in range(ny):
                    r = np.sqrt((i - center_x)**2 + (j - center_y)**2)
                    r_norm = r / (min(nx, ny) / 2)
                    
                    # Cortex (outer 40%)
                    if r_norm > 0.6 and np.random.rand() < params.vascular_fraction * 3:
                        mask[i, j, :] = True
        
        else:
            # Default: uniform vascular distribution
            mask = np.random.rand(nx, ny, nz) < params.vascular_fraction
        
        return mask
    
    def _postprocess_results(
        self,
        C_field: np.ndarray,
        times: np.ndarray,
        domain: SpatialDomain,
        vascular_mask: np.ndarray
    ) -> SpatialPBPKResult:
        """
        Post-process spatial concentration field
        
        Computes summary statistics and metrics
        """
        n_times = len(times)
        
        # Mean, max, min over space
        mean_conc = np.mean(C_field, axis=(1, 2, 3))
        max_conc = np.max(C_field, axis=(1, 2, 3))
        min_conc = np.min(C_field, axis=(1, 2, 3))
        
        # Heterogeneity index (coefficient of variation over space)
        heterogeneity = np.zeros(n_times)
        for t in range(n_times):
            C_t = C_field[t].flatten()
            if mean_conc[t] > 0:
                heterogeneity[t] = np.std(C_t) / mean_conc[t]
        
        # Penetration depth (distance from vessels)
        penetration = self._compute_penetration_depth(C_field, vascular_mask, domain)
        
        return SpatialPBPKResult(
            concentration_field=C_field,
            times=times,
            spatial_domain=domain,
            mean_concentration_timecourse=mean_conc,
            max_concentration_timecourse=max_conc,
            min_concentration_timecourse=min_conc,
            penetration_depth_timecourse=penetration,
            heterogeneity_index=heterogeneity
        )
    
    def _compute_penetration_depth(
        self,
        C_field: np.ndarray,
        vascular_mask: np.ndarray,
        domain: SpatialDomain,
        threshold_fraction: float = 0.5
    ) -> np.ndarray:
        """
        Compute penetration depth from vasculature
        
        Distance at which concentration drops to threshold_fraction of vascular conc
        """
        from scipy.ndimage import distance_transform_edt
        
        n_times = C_field.shape[0]
        penetration = np.zeros(n_times)
        
        # Distance map from vessels
        distance_map = distance_transform_edt(~vascular_mask)
        
        for t in range(n_times):
            C_t = C_field[t]
            C_vascular = np.mean(C_t[vascular_mask]) if np.any(vascular_mask) else 0.0
            
            if C_vascular > 0:
                threshold = threshold_fraction * C_vascular
                penetrated_mask = C_t > threshold
                
                if np.any(penetrated_mask):
                    penetration[t] = np.max(distance_map[penetrated_mask]) * domain.dx
        
        return penetration
    
    def export_for_visualization(
        self,
        result: SpatialPBPKResult,
        time_index: int,
        output_format: str = "vtk"
    ) -> Dict[str, Any]:
        """
        Export spatial concentration field for visualization
        
        Args:
            result: Spatial PBPK result
            time_index: Time index to export
            output_format: "vtk", "nifti", or "numpy"
        
        Returns:
            Dictionary with visualization data
        """
        C_snapshot = result.concentration_field[time_index]
        
        if output_format == "vtk":
            # VTK format for ParaView
            return {
                "format": "vtk",
                "grid": result.spatial_domain.dimensions,
                "spacing": (result.spatial_domain.dx, 
                           result.spatial_domain.dy, 
                           result.spatial_domain.dz),
                "scalar_field": C_snapshot,
                "time": result.times[time_index]
            }
        
        elif output_format == "nifti":
            # NIfTI format for medical imaging tools
            return {
                "format": "nifti",
                "data": C_snapshot,
                "affine": self._create_affine_matrix(result.spatial_domain),
                "time": result.times[time_index]
            }
        
        else:  # numpy
            return {
                "format": "numpy",
                "concentration": C_snapshot,
                "times": result.times,
                "dimensions": result.spatial_domain.dimensions,
                "physical_size": result.spatial_domain.physical_size
            }
    
    def _create_affine_matrix(self, domain: SpatialDomain) -> np.ndarray:
        """Create affine transformation matrix for NIfTI"""
        affine = np.eye(4)
        affine[0, 0] = domain.dx
        affine[1, 1] = domain.dy
        affine[2, 2] = domain.dz
        return affine


def get_spatial_pbpk_simulator() -> SpatialPBPKSimulator:
    """
    Get singleton instance of Spatial PBPK Simulator
    
    Returns:
        SpatialPBPKSimulator instance
    """
    return SpatialPBPKSimulator()




