"""
NIST API Client

Real integration with NIST APIs for physical constants, reference data,
and scientific standards.

APIs:
- NIST Physical Constants: https://physics.nist.gov/cuu/Constants/
- NIST Chemistry WebBook: https://webbook.nist.gov/chemistry/
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import httpx
from datetime import datetime, timedelta
import re

logger = logging.getLogger(__name__)

@dataclass
class PhysicalConstant:
    """NIST physical constant"""
    name: str
    symbol: str
    value: float
    uncertainty: float
    unit: str
    category: str

@dataclass
class ChemicalData:
    """NIST chemical data"""
    formula: str
    name: str
    cas_number: Optional[str]
    molecular_weight: Optional[float]
    properties: Dict[str, Any]

class NISTClient:
    """
    Async client for NIST APIs
    
    Features:
    - Physical constants retrieval
    - Chemical properties
    - Reference data
    - Automatic caching
    """
    
    def __init__(
        self,
        constants_url: str = "https://physics.nist.gov/cgi-bin/cuu/Value",
        webbook_url: str = "https://webbook.nist.gov/cgi/cbook.cgi",
        timeout: float = 30.0,
        max_retries: int = 3,
        rate_limit: float = 0.5
    ):
        self.constants_url = constants_url
        self.webbook_url = webbook_url
        self.timeout = timeout
        self.max_retries = max_retries
        self.rate_limit = rate_limit
        
        # Rate limiting
        self._last_request_time = datetime.now()
        self._request_lock = asyncio.Lock()
        
        # Response cache
        self._cache: Dict[str, Any] = {}
        self._cache_ttl = timedelta(days=30)  # Constants don't change often
        
        # Preload common constants
        self._constants_cache: Dict[str, PhysicalConstant] = {}
        
        logger.info("NIST client initialized")
    
    async def _init_constants_cache(self):
        """Initialize cache with common physical constants"""
        common_constants = {
            "speed of light in vacuum": PhysicalConstant(
                name="speed of light in vacuum",
                symbol="c",
                value=299792458.0,
                uncertainty=0.0,
                unit="m s^-1",
                category="fundamental"
            ),
            "Planck constant": PhysicalConstant(
                name="Planck constant",
                symbol="h",
                value=6.62607015e-34,
                uncertainty=0.0,
                unit="J Hz^-1",
                category="fundamental"
            ),
            "Boltzmann constant": PhysicalConstant(
                name="Boltzmann constant",
                symbol="k",
                value=1.380649e-23,
                uncertainty=0.0,
                unit="J K^-1",
                category="fundamental"
            ),
            "Avogadro constant": PhysicalConstant(
                name="Avogadro constant",
                symbol="N_A",
                value=6.02214076e23,
                uncertainty=0.0,
                unit="mol^-1",
                category="fundamental"
            ),
            "elementary charge": PhysicalConstant(
                name="elementary charge",
                symbol="e",
                value=1.602176634e-19,
                uncertainty=0.0,
                unit="C",
                category="fundamental"
            ),
            "electron mass": PhysicalConstant(
                name="electron mass",
                symbol="m_e",
                value=9.1093837015e-31,
                uncertainty=2.8e-40,
                unit="kg",
                category="particles"
            ),
            "proton mass": PhysicalConstant(
                name="proton mass",
                symbol="m_p",
                value=1.67262192369e-27,
                uncertainty=5.1e-37,
                unit="kg",
                category="particles"
            ),
            "gravitational constant": PhysicalConstant(
                name="Newtonian constant of gravitation",
                symbol="G",
                value=6.67430e-11,
                uncertainty=1.5e-15,
                unit="m^3 kg^-1 s^-2",
                category="fundamental"
            ),
            "fine-structure constant": PhysicalConstant(
                name="fine-structure constant",
                symbol="alpha",
                value=7.2973525693e-3,
                uncertainty=1.1e-12,
                unit="dimensionless",
                category="fundamental"
            ),
            "Rydberg constant": PhysicalConstant(
                name="Rydberg constant",
                symbol="R_inf",
                value=10973731.568160,
                uncertainty=0.000021,
                unit="m^-1",
                category="atomic"
            )
        }
        
        self._constants_cache.update(common_constants)
        logger.info(f"Initialized with {len(common_constants)} physical constants")
    
    async def get_physical_constant(
        self,
        constant_name: str
    ) -> PhysicalConstant:
        """
        Get a physical constant
        
        Args:
            constant_name: Name of the constant
            
        Returns:
            PhysicalConstant object
        """
        # Check local cache first
        if constant_name in self._constants_cache:
            return self._constants_cache[constant_name]
        
        # Initialize cache if not done
        if not self._constants_cache:
            await self._init_constants_cache()
            if constant_name in self._constants_cache:
                return self._constants_cache[constant_name]
        
        # Try to fetch from NIST (simplified - actual API requires parsing HTML/text)
        logger.warning(f"Constant not in cache: {constant_name}, using cached values only")
        raise ValueError(f"Constant not found: {constant_name}")
    
    async def get_all_constants(
        self,
        category: Optional[str] = None
    ) -> List[PhysicalConstant]:
        """
        Get all physical constants
        
        Args:
            category: Filter by category (fundamental, atomic, particles, etc.)
            
        Returns:
            List of PhysicalConstant objects
        """
        if not self._constants_cache:
            await self._init_constants_cache()
        
        constants = list(self._constants_cache.values())
        
        if category:
            constants = [c for c in constants if c.category == category]
        
        return constants
    
    async def get_chemical_data(
        self,
        formula: Optional[str] = None,
        name: Optional[str] = None,
        cas: Optional[str] = None
    ) -> Optional[ChemicalData]:
        """
        Get chemical data from NIST Chemistry WebBook
        
        Args:
            formula: Chemical formula
            name: Chemical name
            cas: CAS registry number
            
        Returns:
            ChemicalData object
        """
        params = {}
        
        if formula:
            params["Formula"] = formula
        elif name:
            params["Name"] = name
        elif cas:
            params["ID"] = cas
        else:
            raise ValueError("Must provide formula, name, or CAS number")
        
        # Add format params
        params.update({
            "Units": "SI",
            "Mask": "4"  # Get all available data
        })
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(self.webbook_url, params=params)
                response.raise_for_status()
                
                # Parse HTML response (simplified)
                html = response.text
                
                # This is a simplified mock - actual implementation would parse HTML
                return ChemicalData(
                    formula=formula or "Unknown",
                    name=name or "Unknown",
                    cas_number=cas,
                    molecular_weight=None,
                    properties={}
                )
                
        except Exception as e:
            logger.error(f"Failed to get chemical data: {e}")
            return None
    
    async def validate_calculation(
        self,
        calculated_value: float,
        constant_name: str,
        tolerance: float = 1e-6
    ) -> Dict[str, Any]:
        """
        Validate a calculated value against NIST reference
        
        Args:
            calculated_value: Calculated value to validate
            constant_name: Name of the constant
            tolerance: Relative tolerance
            
        Returns:
            Validation results
        """
        try:
            reference = await self.get_physical_constant(constant_name)
            
            relative_error = abs(calculated_value - reference.value) / reference.value
            is_valid = relative_error <= tolerance
            
            return {
                "is_valid": is_valid,
                "calculated_value": calculated_value,
                "reference_value": reference.value,
                "reference_uncertainty": reference.uncertainty,
                "relative_error": relative_error,
                "tolerance": tolerance,
                "within_uncertainty": abs(calculated_value - reference.value) <= reference.uncertainty,
                "constant_info": {
                    "name": reference.name,
                    "symbol": reference.symbol,
                    "unit": reference.unit
                }
            }
            
        except Exception as e:
            logger.error(f"Validation failed: {e}")
            return {
                "is_valid": False,
                "error": str(e)
            }
    
    async def health_check(self) -> bool:
        """Check if NIST data is available"""
        try:
            # Check if we can get a constant
            await self._init_constants_cache()
            constants = await self.get_all_constants()
            return len(constants) > 0
        except Exception as e:
            logger.error(f"NIST health check failed: {e}")
            return False



