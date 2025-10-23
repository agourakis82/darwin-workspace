"""
Symbolic Memory for Scientific Agents
Integrates with existing Knowledge Graph for structured scientific facts
"""

import logging
from typing import Dict, List, Optional, Any, Set
from datetime import datetime, timezone
from dataclasses import dataclass

from .models import Hypothesis, ExecutionResult, CriticReport

logger = logging.getLogger(__name__)


@dataclass
class Fact:
    """Scientific fact representation"""
    subject: str
    predicate: str
    object: str
    confidence: float
    source: str
    timestamp: datetime
    metadata: Dict[str, Any]


@dataclass
class ScientificConcept:
    """Scientific concept with relationships"""
    name: str
    domain: str
    definition: str
    properties: Dict[str, Any]
    relationships: Dict[str, List[str]]
    confidence: float


class ScientificOntology:
    """Scientific ontology for concept management"""
    
    def __init__(self):
        self.concepts: Dict[str, ScientificConcept] = {}
        self.relationships: Dict[str, List[str]] = {}
        self.domains = {
            "biomaterials", "chemistry", "physics", "psychiatry", 
            "internal_medicine", "philosophy", "complex_systems", 
            "heliobiology", "huggingface", "q1_scholar"
        }
        
    def add_concept(self, concept: ScientificConcept):
        """Add a scientific concept to the ontology"""
        self.concepts[concept.name] = concept
        
        # Update relationships
        for relation, targets in concept.relationships.items():
            if relation not in self.relationships:
                self.relationships[relation] = []
            self.relationships[relation].extend(targets)
    
    def get_concept(self, name: str) -> Optional[ScientificConcept]:
        """Get a concept by name"""
        return self.concepts.get(name)
    
    def find_related_concepts(self, concept_name: str, relation_type: str) -> List[str]:
        """Find concepts related by a specific relation type"""
        concept = self.concepts.get(concept_name)
        if not concept:
            return []
        return concept.relationships.get(relation_type, [])
    
    def get_domain_concepts(self, domain: str) -> List[ScientificConcept]:
        """Get all concepts in a specific domain"""
        return [c for c in self.concepts.values() if c.domain == domain]


class SymbolicMemory:
    """
    Structured memory for scientific facts and relationships.
    
    Integrates with existing Knowledge Graph infrastructure to provide
    structured storage and retrieval of scientific knowledge.
    """
    
    def __init__(self, kg_service=None):
        """
        Initialize symbolic memory.
        
        Args:
            kg_service: Knowledge Graph service (optional, will create if not provided)
        """
        self.kg = kg_service
        self.ontology = ScientificOntology()
        self.fact_store: Dict[str, Fact] = {}
        self.hypothesis_facts: Dict[str, List[str]] = {}  # hypothesis_id -> fact_ids
        self.experiment_facts: Dict[str, List[str]] = {}  # experiment_id -> fact_ids
        
        # Initialize with basic scientific concepts
        self._initialize_basic_concepts()
        
        logger.info("🧠 Symbolic Memory initialized")
    
    def _initialize_basic_concepts(self):
        """Initialize with basic scientific concepts"""
        basic_concepts = [
            ScientificConcept(
                name="hypothesis",
                domain="general",
                definition="A testable explanation for a phenomenon",
                properties={"testable": True, "falsifiable": True},
                relationships={"is_type_of": ["scientific_statement"]},
                confidence=1.0
            ),
            ScientificConcept(
                name="experiment",
                domain="general", 
                definition="A controlled procedure to test a hypothesis",
                properties={"controlled": True, "reproducible": True},
                relationships={"tests": ["hypothesis"], "produces": ["evidence"]},
                confidence=1.0
            ),
            ScientificConcept(
                name="evidence",
                domain="general",
                definition="Data that supports or refutes a hypothesis",
                properties={"empirical": True, "quantifiable": True},
                relationships={"supports": ["hypothesis"], "refutes": ["hypothesis"]},
                confidence=1.0
            ),
            ScientificConcept(
                name="correlation",
                domain="statistics",
                definition="Statistical relationship between two variables",
                properties={"directional": False, "causal": False},
                relationships={"indicates": ["relationship"], "measured_by": ["correlation_coefficient"]},
                confidence=1.0
            ),
            ScientificConcept(
                name="causation",
                domain="statistics",
                definition="Causal relationship where one variable causes another",
                properties={"directional": True, "causal": True},
                relationships={"requires": ["temporal_order", "mechanism"], "stronger_than": ["correlation"]},
                confidence=1.0
            )
        ]
        
        for concept in basic_concepts:
            self.ontology.add_concept(concept)
    
    def store_hypothesis(self, hypothesis: Hypothesis, evidence: ExecutionResult):
        """
        Store hypothesis as graph structure with evidence links.
        
        Args:
            hypothesis: Hypothesis to store
            evidence: Evidence from experiment
        """
        fact_ids = []
        
        # Create facts for hypothesis
        hypothesis_fact = Fact(
            subject=hypothesis.id,
            predicate="is_hypothesis",
            object=hypothesis.statement,
            confidence=hypothesis.confidence,
            source="scientific_agent",
            timestamp=datetime.now(timezone.utc),
            metadata={
                "type": hypothesis.type,
                "domains": hypothesis.domains,
                "novelty": hypothesis.novelty_level,
                "feasibility": hypothesis.feasibility_level
            }
        )
        
        fact_id = f"hyp_{hypothesis.id}_{datetime.now().timestamp()}"
        self.fact_store[fact_id] = hypothesis_fact
        fact_ids.append(fact_id)
        
        # Create facts for evidence
        if evidence.success:
            evidence_fact = Fact(
                subject=hypothesis.id,
                predicate="supported_by",
                object=evidence.experiment_id,
                confidence=evidence.metrics.get("confidence", 0.5),
                source="experiment",
                timestamp=evidence.executed_at,
                metadata={
                    "metrics": evidence.metrics,
                    "duration": evidence.duration_seconds,
                    "cost": evidence.cost
                }
            )
            
            evidence_fact_id = f"ev_{evidence.experiment_id}_{datetime.now().timestamp()}"
            self.fact_store[evidence_fact_id] = evidence_fact
            fact_ids.append(evidence_fact_id)
        
        # Store fact relationships
        self.hypothesis_facts[hypothesis.id] = fact_ids
        
        logger.info(f"📚 Stored hypothesis {hypothesis.id} with {len(fact_ids)} facts")
    
    def query_related_facts(self, concept: str) -> List[Fact]:
        """
        Query KB for facts related to concept.
        
        Args:
            concept: Concept to search for
            
        Returns:
            List of related facts
        """
        related_facts = []
        
        # Search by subject
        for fact_id, fact in self.fact_store.items():
            if concept.lower() in fact.subject.lower() or concept.lower() in fact.object.lower():
                related_facts.append(fact)
        
        # Search by ontology relationships
        concept_obj = self.ontology.get_concept(concept)
        if concept_obj:
            for relation, targets in concept_obj.relationships.items():
                for target in targets:
                    target_facts = self.query_related_facts(target)
                    related_facts.extend(target_facts)
        
        # Remove duplicates and sort by confidence
        unique_facts = list({f"{f.subject}_{f.predicate}_{f.object}": f for f in related_facts}.values())
        unique_facts.sort(key=lambda f: f.confidence, reverse=True)
        
        return unique_facts
    
    def check_consistency(self, new_fact: Fact) -> bool:
        """
        Check if new fact is consistent with existing KB.
        
        Args:
            new_fact: Fact to check for consistency
            
        Returns:
            True if consistent, False if contradictory
        """
        # Check for direct contradictions
        for existing_fact in self.fact_store.values():
            if (existing_fact.subject == new_fact.subject and 
                existing_fact.predicate == new_fact.predicate and
                existing_fact.object != new_fact.object):
                
                # Check confidence levels
                if (existing_fact.confidence > 0.8 and new_fact.confidence > 0.8):
                    logger.warning(f"⚠️ Potential contradiction: {existing_fact} vs {new_fact}")
                    return False
        
        # Check domain consistency
        if hasattr(new_fact, 'metadata') and 'domains' in new_fact.metadata:
            fact_domains = new_fact.metadata['domains']
            for domain in fact_domains:
                if domain not in self.ontology.domains:
                    logger.warning(f"⚠️ Unknown domain: {domain}")
                    return False
        
        return True
    
    def get_hypothesis_evidence(self, hypothesis_id: str) -> List[Fact]:
        """
        Get all evidence facts for a hypothesis.
        
        Args:
            hypothesis_id: Hypothesis ID
            
        Returns:
            List of evidence facts
        """
        fact_ids = self.hypothesis_facts.get(hypothesis_id, [])
        return [self.fact_store[fact_id] for fact_id in fact_ids if fact_id in self.fact_store]
    
    def get_domain_knowledge(self, domain: str) -> List[Fact]:
        """
        Get all facts related to a specific domain.
        
        Args:
            domain: Scientific domain
            
        Returns:
            List of domain-related facts
        """
        domain_facts = []
        
        for fact in self.fact_store.values():
            if (hasattr(fact, 'metadata') and 
                'domains' in fact.metadata and 
                domain in fact.metadata['domains']):
                domain_facts.append(fact)
        
        return domain_facts
    
    def add_scientific_fact(
        self,
        subject: str,
        predicate: str,
        object: str,
        confidence: float = 1.0,
        source: str = "unknown",
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Add a scientific fact to the knowledge base.
        
        Args:
            subject: Subject of the fact
            predicate: Relationship predicate
            object: Object of the fact
            confidence: Confidence level (0.0 to 1.0)
            source: Source of the fact
            metadata: Additional metadata
            
        Returns:
            Fact ID
        """
        fact = Fact(
            subject=subject,
            predicate=predicate,
            object=object,
            confidence=confidence,
            source=source,
            timestamp=datetime.now(timezone.utc),
            metadata=metadata or {}
        )
        
        # Check consistency
        if not self.check_consistency(fact):
            logger.warning(f"⚠️ Inconsistent fact rejected: {fact}")
            return None
        
        # Store fact
        fact_id = f"fact_{len(self.fact_store)}_{datetime.now().timestamp()}"
        self.fact_store[fact_id] = fact
        
        logger.info(f"📝 Added fact: {subject} {predicate} {object} (confidence: {confidence})")
        return fact_id
    
    def search_facts(
        self,
        subject: Optional[str] = None,
        predicate: Optional[str] = None,
        object: Optional[str] = None,
        min_confidence: float = 0.0,
        domain: Optional[str] = None
    ) -> List[Fact]:
        """
        Search facts with multiple criteria.
        
        Args:
            subject: Subject filter
            predicate: Predicate filter
            object: Object filter
            min_confidence: Minimum confidence threshold
            domain: Domain filter
            
        Returns:
            List of matching facts
        """
        matching_facts = []
        
        for fact in self.fact_store.values():
            # Apply filters
            if subject and subject.lower() not in fact.subject.lower():
                continue
            if predicate and predicate.lower() not in fact.predicate.lower():
                continue
            if object and object.lower() not in fact.object.lower():
                continue
            if fact.confidence < min_confidence:
                continue
            if domain and (not fact.metadata.get('domains') or domain not in fact.metadata['domains']):
                continue
            
            matching_facts.append(fact)
        
        # Sort by confidence
        matching_facts.sort(key=lambda f: f.confidence, reverse=True)
        return matching_facts
    
    def get_knowledge_summary(self) -> Dict[str, Any]:
        """Get summary of knowledge base contents"""
        return {
            "total_facts": len(self.fact_store),
            "total_concepts": len(self.ontology.concepts),
            "domains_covered": list(self.ontology.domains),
            "hypotheses_stored": len(self.hypothesis_facts),
            "experiments_stored": len(self.experiment_facts),
            "average_confidence": sum(f.confidence for f in self.fact_store.values()) / max(len(self.fact_store), 1),
            "fact_sources": list(set(f.source for f in self.fact_store.values())),
            "recent_facts": len([f for f in self.fact_store.values() 
                               if (datetime.now(timezone.utc) - f.timestamp).days < 7])
        }
    
    def export_knowledge(self, format: str = "json") -> Dict[str, Any]:
        """
        Export knowledge base in specified format.
        
        Args:
            format: Export format ("json", "rdf", "graph")
            
        Returns:
            Exported knowledge
        """
        if format == "json":
            return {
                "facts": [
                    {
                        "id": fact_id,
                        "subject": fact.subject,
                        "predicate": fact.predicate,
                        "object": fact.object,
                        "confidence": fact.confidence,
                        "source": fact.source,
                        "timestamp": fact.timestamp.isoformat(),
                        "metadata": fact.metadata
                    }
                    for fact_id, fact in self.fact_store.items()
                ],
                "concepts": [
                    {
                        "name": concept.name,
                        "domain": concept.domain,
                        "definition": concept.definition,
                        "properties": concept.properties,
                        "relationships": concept.relationships,
                        "confidence": concept.confidence
                    }
                    for concept in self.ontology.concepts.values()
                ],
                "summary": self.get_knowledge_summary()
            }
        else:
            raise ValueError(f"Unsupported export format: {format}")
    
    def import_knowledge(self, knowledge_data: Dict[str, Any]):
        """
        Import knowledge from exported data.
        
        Args:
            knowledge_data: Knowledge data to import
        """
        # Import facts
        if "facts" in knowledge_data:
            for fact_data in knowledge_data["facts"]:
                fact = Fact(
                    subject=fact_data["subject"],
                    predicate=fact_data["predicate"],
                    object=fact_data["object"],
                    confidence=fact_data["confidence"],
                    source=fact_data["source"],
                    timestamp=datetime.fromisoformat(fact_data["timestamp"]),
                    metadata=fact_data["metadata"]
                )
                fact_id = fact_data["id"]
                self.fact_store[fact_id] = fact
        
        # Import concepts
        if "concepts" in knowledge_data:
            for concept_data in knowledge_data["concepts"]:
                concept = ScientificConcept(
                    name=concept_data["name"],
                    domain=concept_data["domain"],
                    definition=concept_data["definition"],
                    properties=concept_data["properties"],
                    relationships=concept_data["relationships"],
                    confidence=concept_data["confidence"]
                )
                self.ontology.add_concept(concept)
        
        logger.info(f"📥 Imported {len(knowledge_data.get('facts', []))} facts and {len(knowledge_data.get('concepts', []))} concepts")
