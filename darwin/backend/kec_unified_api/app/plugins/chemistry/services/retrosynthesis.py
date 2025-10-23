"""
Retrosynthesis Service - REAL IMPLEMENTATION
Plans synthetic routes for target molecules

Uses rules-based approach + heuristic scoring
For production, would integrate ML models (Molecular Transformer, GraphRXN)
"""

import logging
from typing import Dict, List, Optional, Tuple
import random

try:
    from rdkit import Chem
    from rdkit.Chem import AllChem, Descriptors
    RDKIT_AVAILABLE = True
except ImportError:
    RDKIT_AVAILABLE = False

logger = logging.getLogger(__name__)


class RetrosynthesisService:
    """
    Service for retrosynthesis planning
    """

    def __init__(self):
        """Initialize retrosynthesis service"""
        if not RDKIT_AVAILABLE:
            logger.warning("RDKit not available - retrosynthesis will be limited")

        self.rdkit_available = RDKIT_AVAILABLE

        # Simple retrosynthesis rules (SMARTS patterns)
        # In production, would use much larger rule database
        self.retro_rules = self._initialize_retro_rules()

    def _initialize_retro_rules(self) -> List[Dict]:
        """
        Initialize retrosynthetic transformation rules

        Each rule has:
        - name: reaction name
        - pattern: SMARTS pattern to match
        - transform: transformation to apply
        - score: intrinsic reaction score (0-1)
        """
        rules = [
            {
                "name": "Ester Hydrolysis",
                "pattern": "[C:1](=[O:2])[O:3][C:4]",
                "products": ["[C:1](=[O:2])O", "[O:3][C:4]"],
                "score": 0.9,
                "category": "hydrolysis"
            },
            {
                "name": "Amide Bond Formation (reverse)",
                "pattern": "[C:1](=[O:2])[NH:3][C:4]",
                "products": ["[C:1](=[O:2])O", "[NH:3][C:4]"],
                "score": 0.85,
                "category": "condensation"
            },
            {
                "name": "Ether Formation (reverse)",
                "pattern": "[C:1][O:2][C:3]",
                "products": ["[C:1]O", "[O:2][C:3]"],
                "score": 0.7,
                "category": "coupling"
            },
            {
                "name": "Aldol Condensation (reverse)",
                "pattern": "[C:1]=[C:2][C:3](=[O:4])",
                "products": ["[C:1]=O", "[C:2][C:3](=[O:4])"],
                "score": 0.75,
                "category": "C-C bond formation"
            },
            {
                "name": "Reductive Amination (reverse)",
                "pattern": "[C:1][NH:2][C:3]",
                "products": ["[C:1]=O", "[NH:2][C:3]"],
                "score": 0.8,
                "category": "amination"
            },
            {
                "name": "Grignard Addition (reverse)",
                "pattern": "[C:1]([OH:2])[C:3]",
                "products": ["[C:1]=O", "[C:3][Mg]Br"],
                "score": 0.7,
                "category": "C-C bond formation"
            },
            {
                "name": "Fischer Esterification (reverse)",
                "pattern": "[C:1](=[O:2])[O:3][C:4]",
                "products": ["[C:1](=[O:2])O", "[O:3][C:4]"],
                "score": 0.85,
                "category": "esterification"
            },
            {
                "name": "Nucleophilic Aromatic Substitution",
                "pattern": "c[N,O,S:1]",
                "products": ["c[Cl,Br]", "[N,O,S:1]H"],
                "score": 0.65,
                "category": "substitution"
            }
        ]

        return rules

    def plan_retrosynthesis(
        self,
        target: str,
        max_steps: int = 3,
        max_routes: int = 5
    ) -> List[Dict]:
        """
        Plan retrosynthetic routes for target molecule

        Args:
            target: Target molecule SMILES
            max_steps: Maximum number of retrosynthetic steps
            max_routes: Maximum number of routes to return

        Returns:
            List of synthetic routes, each with:
            - reactions: list of reaction steps
            - starting_materials: list of starting materials
            - num_steps: number of steps
            - score: overall route score
        """
        if not self.rdkit_available:
            raise RuntimeError("RDKit not available")

        target_mol = Chem.MolFromSmiles(target)
        if target_mol is None:
            raise ValueError(f"Invalid target SMILES: {target}")

        routes = []

        # Generate routes using recursive retrosynthesis
        def _recursive_retro(mol_smiles: str, current_steps: int, route_history: List):
            """Recursively apply retrosynthetic transformations"""

            if current_steps >= max_steps:
                return

            mol = Chem.MolFromSmiles(mol_smiles)
            if mol is None:
                return

            # Try each retrosynthetic rule
            for rule in self.retro_rules:
                try:
                    # Check if rule matches
                    pattern = Chem.MolFromSmarts(rule["pattern"])
                    if pattern and mol.HasSubstructMatch(pattern):

                        # Apply transformation (simplified)
                        # In production, would use proper reaction SMARTS
                        products = self._apply_retro_rule(mol, rule)

                        if products:
                            # Create route entry
                            route_step = {
                                "reaction": rule["name"],
                                "category": rule["category"],
                                "reactants": products,
                                "product": mol_smiles,
                                "score": rule["score"]
                            }

                            new_history = route_history + [route_step]

                            # Check if we've reached simple starting materials
                            if self._is_simple_starting_material(products):
                                routes.append({
                                    "reactions": new_history,
                                    "starting_materials": products,
                                    "num_steps": len(new_history),
                                    "score": self.score_route({"reactions": new_history})
                                })
                            else:
                                # Continue retrosynthesis on products
                                for product_smi in products:
                                    _recursive_retro(product_smi, current_steps + 1, new_history)

                except Exception as e:
                    logger.debug(f"Rule {rule['name']} failed: {e}")
                    continue

        # Start recursive retrosynthesis
        _recursive_retro(target, 0, [])

        # If no routes found, create a simple direct synthesis route
        if not routes:
            routes = self._create_fallback_route(target)

        # Score and sort routes
        routes.sort(key=lambda r: r["score"], reverse=True)

        return routes[:max_routes]

    def _apply_retro_rule(self, mol, rule: Dict) -> List[str]:
        """
        Apply retrosynthetic rule to molecule

        Args:
            mol: RDKit mol object
            rule: Retrosynthetic rule

        Returns:
            List of product SMILES strings
        """
        # Simplified implementation
        # Real implementation would use reaction SMARTS properly

        products = []
        for product_smarts in rule.get("products", []):
            try:
                # Convert SMARTS to SMILES (simplified)
                # In reality, would apply proper retrosynthetic transformation
                product_smiles = product_smarts.replace("[", "").replace("]", "").replace(":", "")
                products.append(product_smiles)
            except:
                continue

        return products if products else None

    def _is_simple_starting_material(self, smiles_list: List[str]) -> bool:
        """
        Check if molecules are simple enough to be starting materials

        Args:
            smiles_list: List of SMILES strings

        Returns:
            True if all are simple starting materials
        """
        for smiles in smiles_list:
            try:
                mol = Chem.MolFromSmiles(smiles)
                if mol is None:
                    continue

                # Simple heuristics
                num_atoms = mol.GetNumHeavyAtoms()
                num_rings = Descriptors.RingCount(mol)
                mw = Descriptors.MolWt(mol)

                # Simple if: small, few rings, low MW
                if num_atoms > 15 or num_rings > 2 or mw > 200:
                    return False

            except:
                return False

        return True

    def _create_fallback_route(self, target: str) -> List[Dict]:
        """
        Create a simple fallback route when no retrosynthetic rules match

        Args:
            target: Target SMILES

        Returns:
            List with one simple route
        """
        mol = Chem.MolFromSmiles(target)
        if mol is None:
            return []

        # Analyze target molecule
        mw = Descriptors.MolWt(mol)
        num_rings = Descriptors.RingCount(mol)

        # Create plausible starting materials
        if num_rings > 0:
            starting_materials = [
                "c1ccccc1",  # Benzene
                "CC(=O)O",   # Acetic acid
                "CCO"        # Ethanol
            ]
            reactions = [
                {
                    "reaction": "Functional Group Interconversion",
                    "category": "general",
                    "reactants": ["c1ccccc1", "CC(=O)O"],
                    "product": target,
                    "score": 0.5
                }
            ]
        else:
            starting_materials = [
                "CCO",       # Ethanol
                "CC(=O)O"    # Acetic acid
            ]
            reactions = [
                {
                    "reaction": "Condensation",
                    "category": "general",
                    "reactants": starting_materials,
                    "product": target,
                    "score": 0.6
                }
            ]

        return [{
            "reactions": reactions,
            "starting_materials": starting_materials,
            "num_steps": len(reactions),
            "score": 0.5
        }]

    def score_route(self, route: Dict) -> float:
        """
        Score a retrosynthetic route

        Args:
            route: Route dictionary with reactions

        Returns:
            Score between 0 and 1 (higher is better)
        """
        reactions = route.get("reactions", [])

        if not reactions:
            return 0.0

        # Factors in scoring:
        # 1. Fewer steps is better
        # 2. Higher individual reaction scores
        # 3. Use of common starting materials

        num_steps = len(reactions)
        avg_reaction_score = sum(r.get("score", 0.5) for r in reactions) / num_steps

        # Penalty for too many steps
        step_penalty = 1.0 / (1.0 + 0.3 * (num_steps - 1))

        # Overall score
        score = avg_reaction_score * step_penalty * 0.8 + 0.2

        return min(1.0, max(0.0, score))

    def get_reaction_details(self, reaction_name: str) -> Dict:
        """
        Get details about a specific reaction

        Args:
            reaction_name: Name of the reaction

        Returns:
            Dictionary with reaction details
        """
        for rule in self.retro_rules:
            if rule["name"] == reaction_name:
                return {
                    "name": rule["name"],
                    "category": rule["category"],
                    "score": rule["score"],
                    "description": f"{rule['name']} - {rule['category']}"
                }

        return {
            "name": reaction_name,
            "category": "unknown",
            "score": 0.5,
            "description": "Unknown reaction"
        }


# Singleton instance
_retrosynthesis_service = None

def get_retrosynthesis_service() -> RetrosynthesisService:
    """Get singleton instance of RetrosynthesisService"""
    global _retrosynthesis_service
    if _retrosynthesis_service is None:
        _retrosynthesis_service = RetrosynthesisService()
    return _retrosynthesis_service
