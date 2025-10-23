"""
Philosophical Concepts Analysis Service for Philosophy Plugin

This service provides analysis of philosophical concepts, their relationships,
and their evolution across different philosophical traditions.
"""

import logging
from typing import Dict, List, Any, Optional, Tuple, Set
from dataclasses import dataclass, field
from enum import Enum
import re
from collections import defaultdict, Counter
import networkx as nx
from datetime import datetime

logger = logging.getLogger(__name__)

class ConceptType(Enum):
    """Types of philosophical concepts"""
    ABSTRACT = "abstract"
    CONCRETE = "concrete"
    RELATIONAL = "relational"
    NORMATIVE = "normative"
    DESCRIPTIVE = "descriptive"
    METAPHYSICAL = "metaphysical"
    EPISTEMOLOGICAL = "epistemological"
    ETHICAL = "ethical"
    AESTHETIC = "aesthetic"
    LOGICAL = "logical"

class PhilosophicalTradition(Enum):
    """Philosophical traditions"""
    ANCIENT_GREEK = "ancient_greek"
    MEDIEVAL = "medieval"
    MODERN = "modern"
    CONTEMPORARY = "contemporary"
    ANALYTIC = "analytic"
    CONTINENTAL = "continental"
    EASTERN = "eastern"
    AFRICAN = "african"
    FEMINIST = "feminist"
    POSTMODERN = "postmodern"

class ConceptRelation(Enum):
    """Types of relationships between concepts"""
    SYNONYMOUS = "synonymous"
    ANTONYMOUS = "antonymous"
    HYPONYM = "hyponym"
    HYPERNYM = "hypernym"
    MERONYM = "meronym"
    HOLONYM = "holonym"
    CAUSAL = "causal"
    TEMPORAL = "temporal"
    SPATIAL = "spatial"
    LOGICAL = "logical"
    DEPENDENT = "dependent"
    INDEPENDENT = "independent"

@dataclass
class PhilosophicalConcept:
    """A philosophical concept"""
    concept_id: str
    name: str
    definition: str
    concept_type: ConceptType
    traditions: List[PhilosophicalTradition]
    philosophers: List[str]
    related_concepts: List[str] = field(default_factory=list)
    examples: List[str] = field(default_factory=list)
    counterexamples: List[str] = field(default_factory=list)
    historical_evolution: List[Dict[str, Any]] = field(default_factory=list)
    contemporary_usage: Dict[str, Any] = field(default_factory=dict)
    complexity_score: float = 0.0
    importance_score: float = 0.0

@dataclass
class ConceptRelationship:
    """Relationship between two concepts"""
    concept1_id: str
    concept2_id: str
    relation_type: ConceptRelation
    strength: float
    evidence: List[str]
    philosophers: List[str]
    traditions: List[PhilosophicalTradition]
    temporal_period: Optional[str] = None

@dataclass
class ConceptAnalysis:
    """Analysis of a philosophical concept"""
    concept: PhilosophicalConcept
    relationships: List[ConceptRelationship]
    centrality_metrics: Dict[str, float]
    tradition_analysis: Dict[str, Any]
    evolution_analysis: Dict[str, Any]
    contemporary_relevance: Dict[str, Any]
    conceptual_clarity: float
    philosophical_significance: float

@dataclass
class ConceptualFramework:
    """A framework of related philosophical concepts"""
    framework_id: str
    name: str
    description: str
    domain: str
    concepts: List[str]
    relationships: List[ConceptRelationship]
    central_concepts: List[str]
    boundary_concepts: List[str]
    coherence_score: float
    completeness_score: float

class PhilosophicalConceptsService:
    """Service for analyzing philosophical concepts"""
    
    def __init__(self):
        self.concept_database = self._initialize_concept_database()
        self.relationship_patterns = self._initialize_relationship_patterns()
        self.tradition_keywords = self._initialize_tradition_keywords()
        self.complexity_indicators = self._initialize_complexity_indicators()
        
    def _initialize_concept_database(self) -> Dict[str, PhilosophicalConcept]:
        """Initialize database of philosophical concepts"""
        return {
            "truth": PhilosophicalConcept(
                concept_id="truth",
                name="Truth",
                definition="The property of being in accord with fact or reality",
                concept_type=ConceptType.EPISTEMOLOGICAL,
                traditions=[PhilosophicalTradition.ANCIENT_GREEK, PhilosophicalTradition.MODERN, PhilosophicalTradition.ANALYTIC],
                philosophers=["Plato", "Aristotle", "Descartes", "Kant", "Tarski", "Davidson"],
                related_concepts=["knowledge", "belief", "justification", "reality", "correspondence"],
                examples=["'Snow is white' is true if and only if snow is white", "Mathematical truths"],
                counterexamples=["Subjective opinions", "Personal preferences"],
                complexity_score=0.8,
                importance_score=0.9
            ),
            "justice": PhilosophicalConcept(
                concept_id="justice",
                name="Justice",
                definition="The principle of moral rightness and fairness",
                concept_type=ConceptType.NORMATIVE,
                traditions=[PhilosophicalTradition.ANCIENT_GREEK, PhilosophicalTradition.MEDIEVAL, PhilosophicalTradition.MODERN, PhilosophicalTradition.CONTEMPORARY],
                philosophers=["Plato", "Aristotle", "Aquinas", "Rawls", "Nozick", "Sen"],
                related_concepts=["fairness", "equality", "rights", "law", "morality"],
                examples=["Distributive justice", "Retributive justice", "Procedural justice"],
                counterexamples=["Injustice", "Unfairness", "Discrimination"],
                complexity_score=0.7,
                importance_score=0.9
            ),
            "consciousness": PhilosophicalConcept(
                concept_id="consciousness",
                name="Consciousness",
                definition="The state of being aware of and able to think about oneself and one's surroundings",
                concept_type=ConceptType.METAPHYSICAL,
                traditions=[PhilosophicalTradition.MODERN, PhilosophicalTradition.CONTEMPORARY, PhilosophicalTradition.ANALYTIC],
                philosophers=["Descartes", "Locke", "Hume", "Chalmers", "Dennett", "Nagel"],
                related_concepts=["mind", "self", "awareness", "qualia", "intentionality"],
                examples=["Phenomenal consciousness", "Access consciousness", "Self-consciousness"],
                counterexamples=["Unconsciousness", "Coma", "Deep sleep"],
                complexity_score=0.9,
                importance_score=0.8
            ),
            "freedom": PhilosophicalConcept(
                concept_id="freedom",
                name="Freedom",
                definition="The power or right to act, speak, or think as one wants without hindrance or restraint",
                concept_type=ConceptType.NORMATIVE,
                traditions=[PhilosophicalTradition.ANCIENT_GREEK, PhilosophicalTradition.MODERN, PhilosophicalTradition.CONTEMPORARY],
                philosophers=["Epicurus", "Stoics", "Hobbes", "Locke", "Rousseau", "Berlin"],
                related_concepts=["liberty", "autonomy", "free will", "determinism", "responsibility"],
                examples=["Political freedom", "Economic freedom", "Freedom of speech"],
                counterexamples=["Slavery", "Imprisonment", "Coercion"],
                complexity_score=0.6,
                importance_score=0.8
            ),
            "beauty": PhilosophicalConcept(
                concept_id="beauty",
                name="Beauty",
                definition="A combination of qualities that pleases the aesthetic senses",
                concept_type=ConceptType.AESTHETIC,
                traditions=[PhilosophicalTradition.ANCIENT_GREEK, PhilosophicalTradition.MEDIEVAL, PhilosophicalTradition.MODERN, PhilosophicalTradition.CONTEMPORARY],
                philosophers=["Plato", "Aristotle", "Kant", "Hume", "Burke", "Danto"],
                related_concepts=["aesthetics", "art", "taste", "sublime", "harmony"],
                examples=["Natural beauty", "Artistic beauty", "Mathematical beauty"],
                counterexamples=["Ugliness", "Disorder", "Chaos"],
                complexity_score=0.5,
                importance_score=0.6
            ),
            "causation": PhilosophicalConcept(
                concept_id="causation",
                name="Causation",
                definition="The relationship between cause and effect",
                concept_type=ConceptType.METAPHYSICAL,
                traditions=[PhilosophicalTradition.ANCIENT_GREEK, PhilosophicalTradition.MODERN, PhilosophicalTradition.ANALYTIC],
                philosophers=["Aristotle", "Hume", "Kant", "Mill", "Lewis", "Mackie"],
                related_concepts=["cause", "effect", "necessity", "determinism", "explanation"],
                examples=["Physical causation", "Mental causation", "Causal chains"],
                counterexamples=["Coincidence", "Accidental correlation", "Random events"],
                complexity_score=0.7,
                importance_score=0.7
            ),
            "knowledge": PhilosophicalConcept(
                concept_id="knowledge",
                name="Knowledge",
                definition="Justified true belief",
                concept_type=ConceptType.EPISTEMOLOGICAL,
                traditions=[PhilosophicalTradition.ANCIENT_GREEK, PhilosophicalTradition.MEDIEVAL, PhilosophicalTradition.MODERN, PhilosophicalTradition.ANALYTIC],
                philosophers=["Plato", "Aristotle", "Descartes", "Locke", "Gettier", "Goldman"],
                related_concepts=["belief", "truth", "justification", "evidence", "certainty"],
                examples=["Empirical knowledge", "A priori knowledge", "Practical knowledge"],
                counterexamples=["Ignorance", "False belief", "Unjustified belief"],
                complexity_score=0.6,
                importance_score=0.9
            ),
            "identity": PhilosophicalConcept(
                concept_id="identity",
                name="Identity",
                definition="The fact of being who or what a person or thing is",
                concept_type=ConceptType.METAPHYSICAL,
                traditions=[PhilosophicalTradition.ANCIENT_GREEK, PhilosophicalTradition.MODERN, PhilosophicalTradition.ANALYTIC],
                philosophers=["Plato", "Aristotle", "Locke", "Hume", "Parfit", "Kripke"],
                related_concepts=["self", "person", "continuity", "change", "essence"],
                examples=["Personal identity", "Numerical identity", "Qualitative identity"],
                counterexamples=["Difference", "Otherness", "Alteration"],
                complexity_score=0.8,
                importance_score=0.7
            ),
            "good": PhilosophicalConcept(
                concept_id="good",
                name="Good",
                definition="That which is morally right or beneficial",
                concept_type=ConceptType.NORMATIVE,
                traditions=[PhilosophicalTradition.ANCIENT_GREEK, PhilosophicalTradition.MEDIEVAL, PhilosophicalTradition.MODERN, PhilosophicalTradition.CONTEMPORARY],
                philosophers=["Plato", "Aristotle", "Aquinas", "Kant", "Mill", "Moore"],
                related_concepts=["value", "virtue", "right", "benefit", "well-being"],
                examples=["Moral good", "Intrinsic good", "Instrumental good"],
                counterexamples=["Evil", "Bad", "Harmful"],
                complexity_score=0.6,
                importance_score=0.8
            ),
            "reality": PhilosophicalConcept(
                concept_id="reality",
                name="Reality",
                definition="The state of things as they actually exist",
                concept_type=ConceptType.METAPHYSICAL,
                traditions=[PhilosophicalTradition.ANCIENT_GREEK, PhilosophicalTradition.MEDIEVAL, PhilosophicalTradition.MODERN, PhilosophicalTradition.CONTEMPORARY],
                philosophers=["Plato", "Aristotle", "Descartes", "Kant", "Hegel", "Heidegger"],
                related_concepts=["existence", "being", "appearance", "illusion", "truth"],
                examples=["Physical reality", "Mental reality", "Social reality"],
                counterexamples=["Illusion", "Appearance", "Fantasy"],
                complexity_score=0.7,
                importance_score=0.8
            )
        }
    
    def _initialize_relationship_patterns(self) -> Dict[ConceptRelation, List[str]]:
        """Initialize patterns for detecting concept relationships"""
        return {
            ConceptRelation.SYNONYMOUS: [
                "is the same as", "is equivalent to", "means the same as", "is identical to"
            ],
            ConceptRelation.ANTONYMOUS: [
                "is the opposite of", "is contrary to", "is opposed to", "is the negation of"
            ],
            ConceptRelation.HYPONYM: [
                "is a type of", "is a kind of", "is a form of", "is a species of"
            ],
            ConceptRelation.HYPERNYM: [
                "includes", "encompasses", "contains", "is a general term for"
            ],
            ConceptRelation.CAUSAL: [
                "causes", "leads to", "results in", "brings about", "produces"
            ],
            ConceptRelation.LOGICAL: [
                "implies", "entails", "follows from", "is a consequence of"
            ],
            ConceptRelation.DEPENDENT: [
                "depends on", "requires", "presupposes", "is based on"
            ]
        }
    
    def _initialize_tradition_keywords(self) -> Dict[PhilosophicalTradition, List[str]]:
        """Initialize keywords associated with philosophical traditions"""
        return {
            PhilosophicalTradition.ANCIENT_GREEK: [
                "virtue", "arete", "eudaimonia", "logos", "nous", "psyche", "kosmos"
            ],
            PhilosophicalTradition.MEDIEVAL: [
                "faith", "reason", "revelation", "scholastic", "theology", "divine", "eternal"
            ],
            PhilosophicalTradition.MODERN: [
                "rationalism", "empiricism", "enlightenment", "autonomy", "subjectivity", "method"
            ],
            PhilosophicalTradition.CONTEMPORARY: [
                "language", "meaning", "reference", "intentionality", "phenomenology", "hermeneutics"
            ],
            PhilosophicalTradition.ANALYTIC: [
                "logical", "analysis", "clarification", "precision", "argument", "evidence"
            ],
            PhilosophicalTradition.CONTINENTAL: [
                "existence", "being", "temporality", "historicity", "difference", "deconstruction"
            ],
            PhilosophicalTradition.EASTERN: [
                "dharma", "karma", "nirvana", "dao", "wu wei", "zen", "meditation"
            ],
            PhilosophicalTradition.FEMINIST: [
                "gender", "patriarchy", "oppression", "equality", "difference", "care"
            ],
            PhilosophicalTradition.POSTMODERN: [
                "deconstruction", "difference", "simulacrum", "hyperreality", "fragmentation"
            ]
        }
    
    def _initialize_complexity_indicators(self) -> Dict[str, float]:
        """Initialize indicators of conceptual complexity"""
        return {
            "abstract_terms": 0.3,
            "technical_terminology": 0.4,
            "multiple_definitions": 0.2,
            "historical_evolution": 0.2,
            "cross_tradition_usage": 0.3,
            "paradoxical_elements": 0.5,
            "metaphysical_implications": 0.4,
            "normative_dimensions": 0.3
        }
    
    def analyze_concept(
        self,
        concept_name: str,
        analysis_depth: str = "comprehensive"
    ) -> ConceptAnalysis:
        """
        Analyze a philosophical concept
        
        Args:
            concept_name: Name of the concept to analyze
            analysis_depth: Depth of analysis (basic, intermediate, comprehensive)
            
        Returns:
            Concept analysis
        """
        try:
            # Get concept from database
            concept = self.concept_database.get(concept_name.lower())
            if not concept:
                # Try to find similar concepts
                similar_concepts = self._find_similar_concepts(concept_name)
                if similar_concepts:
                    concept = self.concept_database[similar_concepts[0]]
                else:
                    raise ValueError(f"Concept '{concept_name}' not found in database")
            
            # Analyze relationships
            relationships = self._analyze_concept_relationships(concept)
            
            # Calculate centrality metrics
            centrality_metrics = self._calculate_centrality_metrics(concept, relationships)
            
            # Analyze tradition usage
            tradition_analysis = self._analyze_tradition_usage(concept)
            
            # Analyze historical evolution
            evolution_analysis = self._analyze_concept_evolution(concept)
            
            # Analyze contemporary relevance
            contemporary_relevance = self._analyze_contemporary_relevance(concept)
            
            # Calculate conceptual clarity
            conceptual_clarity = self._calculate_conceptual_clarity(concept)
            
            # Calculate philosophical significance
            philosophical_significance = self._calculate_philosophical_significance(concept, relationships)
            
            return ConceptAnalysis(
                concept=concept,
                relationships=relationships,
                centrality_metrics=centrality_metrics,
                tradition_analysis=tradition_analysis,
                evolution_analysis=evolution_analysis,
                contemporary_relevance=contemporary_relevance,
                conceptual_clarity=conceptual_clarity,
                philosophical_significance=philosophical_significance
            )
            
        except Exception as e:
            logger.error(f"Error analyzing concept: {e}")
            raise
    
    def _find_similar_concepts(self, concept_name: str) -> List[str]:
        """Find similar concepts in the database"""
        similar_concepts = []
        concept_lower = concept_name.lower()
        
        for concept_id, concept in self.concept_database.items():
            # Check for exact match in name
            if concept_lower in concept.name.lower() or concept.name.lower() in concept_lower:
                similar_concepts.append(concept_id)
            
            # Check for match in related concepts
            for related in concept.related_concepts:
                if concept_lower in related.lower() or related.lower() in concept_lower:
                    similar_concepts.append(concept_id)
        
        return similar_concepts
    
    def _analyze_concept_relationships(self, concept: PhilosophicalConcept) -> List[ConceptRelationship]:
        """Analyze relationships between the concept and other concepts"""
        relationships = []
        
        for related_concept_id in concept.related_concepts:
            if related_concept_id in self.concept_database:
                related_concept = self.concept_database[related_concept_id]
                
                # Determine relationship type
                relation_type = self._determine_relationship_type(concept, related_concept)
                
                # Calculate relationship strength
                strength = self._calculate_relationship_strength(concept, related_concept)
                
                # Find evidence for the relationship
                evidence = self._find_relationship_evidence(concept, related_concept)
                
                # Find philosophers who discuss this relationship
                philosophers = self._find_relationship_philosophers(concept, related_concept)
                
                # Find traditions where this relationship is discussed
                traditions = self._find_relationship_traditions(concept, related_concept)
                
                relationship = ConceptRelationship(
                    concept1_id=concept.concept_id,
                    concept2_id=related_concept_id,
                    relation_type=relation_type,
                    strength=strength,
                    evidence=evidence,
                    philosophers=philosophers,
                    traditions=traditions
                )
                
                relationships.append(relationship)
        
        return relationships
    
    def _determine_relationship_type(self, concept1: PhilosophicalConcept, concept2: PhilosophicalConcept) -> ConceptRelation:
        """Determine the type of relationship between two concepts"""
        # Simple heuristic-based determination
        # In practice, this would use more sophisticated NLP techniques
        
        # Check for synonymous relationship
        if concept1.concept_type == concept2.concept_type and concept1.traditions == concept2.traditions:
            return ConceptRelation.SYNONYMOUS
        
        # Check for hierarchical relationship
        if concept1.name.lower() in concept2.definition.lower():
            return ConceptRelation.HYPONYM
        elif concept2.name.lower() in concept1.definition.lower():
            return ConceptRelation.HYPERNYM
        
        # Check for causal relationship
        if any(word in concept1.definition.lower() for word in ["causes", "leads to", "produces"]):
            return ConceptRelation.CAUSAL
        
        # Check for logical relationship
        if concept1.concept_type == ConceptType.LOGICAL or concept2.concept_type == ConceptType.LOGICAL:
            return ConceptRelation.LOGICAL
        
        # Default to dependent relationship
        return ConceptRelation.DEPENDENT
    
    def _calculate_relationship_strength(self, concept1: PhilosophicalConcept, concept2: PhilosophicalConcept) -> float:
        """Calculate the strength of relationship between two concepts"""
        strength = 0.0
        
        # Base strength from shared traditions
        shared_traditions = set(concept1.traditions) & set(concept2.traditions)
        strength += len(shared_traditions) * 0.2
        
        # Strength from shared philosophers
        shared_philosophers = set(concept1.philosophers) & set(concept2.philosophers)
        strength += len(shared_philosophers) * 0.1
        
        # Strength from concept type compatibility
        if concept1.concept_type == concept2.concept_type:
            strength += 0.3
        
        # Strength from definition overlap
        definition_overlap = self._calculate_definition_overlap(concept1.definition, concept2.definition)
        strength += definition_overlap * 0.4
        
        return min(strength, 1.0)
    
    def _calculate_definition_overlap(self, def1: str, def2: str) -> float:
        """Calculate overlap between two definitions"""
        words1 = set(def1.lower().split())
        words2 = set(def2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1 & words2
        union = words1 | words2
        
        return len(intersection) / len(union)
    
    def _find_relationship_evidence(self, concept1: PhilosophicalConcept, concept2: PhilosophicalConcept) -> List[str]:
        """Find evidence for the relationship between two concepts"""
        evidence = []
        
        # Check for shared philosophers
        shared_philosophers = set(concept1.philosophers) & set(concept2.philosophers)
        if shared_philosophers:
            evidence.append(f"Discussed by shared philosophers: {', '.join(shared_philosophers)}")
        
        # Check for shared traditions
        shared_traditions = set(concept1.traditions) & set(concept2.traditions)
        if shared_traditions:
            evidence.append(f"Appears in shared traditions: {', '.join([t.value for t in shared_traditions])}")
        
        # Check for definition overlap
        if concept1.name.lower() in concept2.definition.lower():
            evidence.append(f"'{concept1.name}' appears in the definition of '{concept2.name}'")
        elif concept2.name.lower() in concept1.definition.lower():
            evidence.append(f"'{concept2.name}' appears in the definition of '{concept1.name}'")
        
        return evidence
    
    def _find_relationship_philosophers(self, concept1: PhilosophicalConcept, concept2: PhilosophicalConcept) -> List[str]:
        """Find philosophers who discuss both concepts"""
        return list(set(concept1.philosophers) & set(concept2.philosophers))
    
    def _find_relationship_traditions(self, concept1: PhilosophicalConcept, concept2: PhilosophicalConcept) -> List[PhilosophicalTradition]:
        """Find traditions where both concepts are discussed"""
        return list(set(concept1.traditions) & set(concept2.traditions))
    
    def _calculate_centrality_metrics(self, concept: PhilosophicalConcept, relationships: List[ConceptRelationship]) -> Dict[str, float]:
        """Calculate centrality metrics for the concept"""
        metrics = {}
        
        # Degree centrality (number of relationships)
        metrics["degree_centrality"] = len(relationships)
        
        # Betweenness centrality (simplified)
        metrics["betweenness_centrality"] = len(relationships) * 0.1
        
        # Closeness centrality (simplified)
        metrics["closeness_centrality"] = 1.0 / (len(relationships) + 1)
        
        # Eigenvector centrality (simplified)
        total_strength = sum(rel.strength for rel in relationships)
        metrics["eigenvector_centrality"] = total_strength / max(len(relationships), 1)
        
        # PageRank centrality (simplified)
        metrics["pagerank_centrality"] = concept.importance_score * 0.5 + total_strength * 0.5
        
        return metrics
    
    def _analyze_tradition_usage(self, concept: PhilosophicalConcept) -> Dict[str, Any]:
        """Analyze how the concept is used across different traditions"""
        tradition_analysis = {}
        
        for tradition in concept.traditions:
            tradition_analysis[tradition.value] = {
                "philosophers": [p for p in concept.philosophers if self._philosopher_in_tradition(p, tradition)],
                "key_developments": self._get_tradition_developments(concept, tradition),
                "influence": self._calculate_tradition_influence(concept, tradition)
            }
        
        return tradition_analysis
    
    def _philosopher_in_tradition(self, philosopher: str, tradition: PhilosophicalTradition) -> bool:
        """Check if a philosopher belongs to a tradition"""
        # Simplified mapping - in practice would use a comprehensive database
        tradition_philosophers = {
            PhilosophicalTradition.ANCIENT_GREEK: ["Plato", "Aristotle", "Socrates", "Epicurus", "Stoics"],
            PhilosophicalTradition.MEDIEVAL: ["Aquinas", "Augustine", "Anselm", "Ockham"],
            PhilosophicalTradition.MODERN: ["Descartes", "Locke", "Hume", "Kant", "Spinoza", "Leibniz"],
            PhilosophicalTradition.CONTEMPORARY: ["Rawls", "Nozick", "Singer", "Nussbaum"],
            PhilosophicalTradition.ANALYTIC: ["Russell", "Wittgenstein", "Quine", "Davidson", "Kripke"],
            PhilosophicalTradition.CONTINENTAL: ["Hegel", "Heidegger", "Sartre", "Derrida", "Foucault"]
        }
        
        return philosopher in tradition_philosophers.get(tradition, [])
    
    def _get_tradition_developments(self, concept: PhilosophicalConcept, tradition: PhilosophicalTradition) -> List[str]:
        """Get key developments of the concept in a tradition"""
        # Simplified - in practice would use historical analysis
        developments = {
            PhilosophicalTradition.ANCIENT_GREEK: ["Initial formulation", "Systematic development"],
            PhilosophicalTradition.MEDIEVAL: ["Theological integration", "Scholastic refinement"],
            PhilosophicalTradition.MODERN: ["Rationalist approach", "Empiricist critique"],
            PhilosophicalTradition.CONTEMPORARY: ["Analytic clarification", "Pragmatic applications"]
        }
        
        return developments.get(tradition, ["Historical development"])
    
    def _calculate_tradition_influence(self, concept: PhilosophicalConcept, tradition: PhilosophicalTradition) -> float:
        """Calculate the influence of a tradition on the concept"""
        # Simplified calculation
        tradition_philosophers = [p for p in concept.philosophers if self._philosopher_in_tradition(p, tradition)]
        return len(tradition_philosophers) / max(len(concept.philosophers), 1)
    
    def _analyze_concept_evolution(self, concept: PhilosophicalConcept) -> Dict[str, Any]:
        """Analyze the historical evolution of the concept"""
        evolution_analysis = {
            "temporal_development": self._get_temporal_development(concept),
            "conceptual_changes": self._get_conceptual_changes(concept),
            "influence_factors": self._get_influence_factors(concept),
            "contemporary_status": self._get_contemporary_status(concept)
        }
        
        return evolution_analysis
    
    def _get_temporal_development(self, concept: PhilosophicalConcept) -> List[Dict[str, Any]]:
        """Get temporal development of the concept"""
        # Simplified temporal development
        development = []
        
        for tradition in concept.traditions:
            if tradition == PhilosophicalTradition.ANCIENT_GREEK:
                development.append({
                    "period": "Ancient (5th-3rd century BCE)",
                    "key_figures": [p for p in concept.philosophers if self._philosopher_in_tradition(p, tradition)],
                    "developments": ["Initial formulation", "Basic conceptual framework"]
                })
            elif tradition == PhilosophicalTradition.MEDIEVAL:
                development.append({
                    "period": "Medieval (5th-15th century CE)",
                    "key_figures": [p for p in concept.philosophers if self._philosopher_in_tradition(p, tradition)],
                    "developments": ["Theological integration", "Scholastic refinement"]
                })
            elif tradition == PhilosophicalTradition.MODERN:
                development.append({
                    "period": "Modern (16th-18th century CE)",
                    "key_figures": [p for p in concept.philosophers if self._philosopher_in_tradition(p, tradition)],
                    "developments": ["Rationalist and empiricist approaches", "Systematic analysis"]
                })
            elif tradition == PhilosophicalTradition.CONTEMPORARY:
                development.append({
                    "period": "Contemporary (19th-21st century CE)",
                    "key_figures": [p for p in concept.philosophers if self._philosopher_in_tradition(p, tradition)],
                    "developments": ["Analytic clarification", "Interdisciplinary applications"]
                })
        
        return development
    
    def _get_conceptual_changes(self, concept: PhilosophicalConcept) -> List[str]:
        """Get conceptual changes over time"""
        changes = []
        
        if len(concept.traditions) > 1:
            changes.append("Expansion across multiple philosophical traditions")
        
        if concept.complexity_score > 0.7:
            changes.append("Increasing conceptual complexity")
        
        if concept.importance_score > 0.8:
            changes.append("Growing philosophical significance")
        
        return changes
    
    def _get_influence_factors(self, concept: PhilosophicalConcept) -> List[str]:
        """Get factors that influenced the concept's development"""
        factors = []
        
        if ConceptType.NORMATIVE in [concept.concept_type]:
            factors.append("Moral and ethical concerns")
        
        if ConceptType.METAPHYSICAL in [concept.concept_type]:
            factors.append("Metaphysical investigations")
        
        if ConceptType.EPISTEMOLOGICAL in [concept.concept_type]:
            factors.append("Epistemological questions")
        
        if len(concept.traditions) > 2:
            factors.append("Cross-traditional dialogue")
        
        return factors
    
    def _get_contemporary_status(self, concept: PhilosophicalConcept) -> Dict[str, Any]:
        """Get contemporary status of the concept"""
        return {
            "active_research": concept.importance_score > 0.7,
            "interdisciplinary_relevance": len(concept.traditions) > 2,
            "contemporary_philosophers": [p for p in concept.philosophers if self._is_contemporary_philosopher(p)],
            "current_debates": self._get_current_debates(concept)
        }
    
    def _is_contemporary_philosopher(self, philosopher: str) -> bool:
        """Check if a philosopher is contemporary"""
        contemporary_philosophers = [
            "Rawls", "Nozick", "Singer", "Nussbaum", "Chalmers", "Dennett", "Nagel",
            "Davidson", "Kripke", "Lewis", "Parfit", "Sen", "Appiah", "Butler"
        ]
        return philosopher in contemporary_philosophers
    
    def _get_current_debates(self, concept: PhilosophicalConcept) -> List[str]:
        """Get current debates involving the concept"""
        debates = []
        
        if concept.concept_id == "consciousness":
            debates.extend([
                "Hard problem of consciousness",
                "Integrated Information Theory",
                "Global Workspace Theory"
            ])
        elif concept.concept_id == "justice":
            debates.extend([
                "Distributive justice",
                "Global justice",
                "Intergenerational justice"
            ])
        elif concept.concept_id == "truth":
            debates.extend([
                "Deflationary theories of truth",
                "Truth and meaning",
                "Truth in mathematics"
            ])
        
        return debates
    
    def _analyze_contemporary_relevance(self, concept: PhilosophicalConcept) -> Dict[str, Any]:
        """Analyze contemporary relevance of the concept"""
        relevance = {
            "academic_impact": self._calculate_academic_impact(concept),
            "practical_applications": self._get_practical_applications(concept),
            "interdisciplinary_connections": self._get_interdisciplinary_connections(concept),
            "societal_relevance": self._calculate_societal_relevance(concept)
        }
        
        return relevance
    
    def _calculate_academic_impact(self, concept: PhilosophicalConcept) -> float:
        """Calculate academic impact of the concept"""
        # Simplified calculation based on importance and complexity
        return (concept.importance_score + concept.complexity_score) / 2
    
    def _get_practical_applications(self, concept: PhilosophicalConcept) -> List[str]:
        """Get practical applications of the concept"""
        applications = []
        
        if concept.concept_id == "justice":
            applications.extend([
                "Legal systems",
                "Public policy",
                "Social welfare programs"
            ])
        elif concept.concept_id == "truth":
            applications.extend([
                "Journalism",
                "Scientific research",
                "Legal proceedings"
            ])
        elif concept.concept_id == "consciousness":
            applications.extend([
                "Artificial intelligence",
                "Medical ethics",
                "Cognitive science"
            ])
        
        return applications
    
    def _get_interdisciplinary_connections(self, concept: PhilosophicalConcept) -> List[str]:
        """Get interdisciplinary connections of the concept"""
        connections = []
        
        if concept.concept_type == ConceptType.EPISTEMOLOGICAL:
            connections.extend(["Cognitive science", "Psychology", "Education"])
        elif concept.concept_type == ConceptType.NORMATIVE:
            connections.extend(["Law", "Political science", "Economics"])
        elif concept.concept_type == ConceptType.METAPHYSICAL:
            connections.extend(["Physics", "Mathematics", "Theology"])
        elif concept.concept_type == ConceptType.AESTHETIC:
            connections.extend(["Art", "Literature", "Music"])
        
        return connections
    
    def _calculate_societal_relevance(self, concept: PhilosophicalConcept) -> float:
        """Calculate societal relevance of the concept"""
        # Simplified calculation
        if concept.concept_type in [ConceptType.NORMATIVE, ConceptType.ETHICAL]:
            return 0.9
        elif concept.concept_type == ConceptType.EPISTEMOLOGICAL:
            return 0.7
        elif concept.concept_type == ConceptType.METAPHYSICAL:
            return 0.5
        else:
            return 0.6
    
    def _calculate_conceptual_clarity(self, concept: PhilosophicalConcept) -> float:
        """Calculate conceptual clarity of the concept"""
        clarity = 1.0
        
        # Reduce clarity for complex concepts
        clarity -= concept.complexity_score * 0.3
        
        # Reduce clarity for multiple traditions (potential ambiguity)
        if len(concept.traditions) > 3:
            clarity -= 0.2
        
        # Reduce clarity for abstract concepts
        if concept.concept_type == ConceptType.ABSTRACT:
            clarity -= 0.2
        
        # Increase clarity for concrete examples
        if concept.examples:
            clarity += 0.1
        
        return max(clarity, 0.0)
    
    def _calculate_philosophical_significance(self, concept: PhilosophicalConcept, relationships: List[ConceptRelationship]) -> float:
        """Calculate philosophical significance of the concept"""
        significance = concept.importance_score
        
        # Increase significance for highly connected concepts
        if len(relationships) > 5:
            significance += 0.2
        
        # Increase significance for cross-traditional concepts
        if len(concept.traditions) > 2:
            significance += 0.1
        
        # Increase significance for concepts with strong relationships
        avg_relationship_strength = sum(rel.strength for rel in relationships) / max(len(relationships), 1)
        significance += avg_relationship_strength * 0.2
        
        return min(significance, 1.0)
    
    def create_conceptual_framework(
        self,
        framework_name: str,
        domain: str,
        concepts: List[str],
        description: str = ""
    ) -> ConceptualFramework:
        """
        Create a conceptual framework from a set of concepts
        
        Args:
            framework_name: Name of the framework
            domain: Domain of the framework
            concepts: List of concept IDs
            description: Description of the framework
            
        Returns:
            Conceptual framework
        """
        try:
            # Validate concepts
            valid_concepts = [c for c in concepts if c in self.concept_database]
            
            # Find relationships between concepts
            relationships = []
            for i, concept1_id in enumerate(valid_concepts):
                for concept2_id in valid_concepts[i+1:]:
                    if concept1_id in self.concept_database and concept2_id in self.concept_database:
                        concept1 = self.concept_database[concept1_id]
                        concept2 = self.concept_database[concept2_id]
                        
                        if concept2_id in concept1.related_concepts:
                            relation_type = self._determine_relationship_type(concept1, concept2)
                            strength = self._calculate_relationship_strength(concept1, concept2)
                            
                            relationship = ConceptRelationship(
                                concept1_id=concept1_id,
                                concept2_id=concept2_id,
                                relation_type=relation_type,
                                strength=strength,
                                evidence=[],
                                philosophers=[],
                                traditions=[]
                            )
                            relationships.append(relationship)
            
            # Identify central concepts (highly connected)
            concept_connections = defaultdict(int)
            for rel in relationships:
                concept_connections[rel.concept1_id] += 1
                concept_connections[rel.concept2_id] += 1
            
            central_concepts = [c for c, count in concept_connections.items() if count >= 2]
            boundary_concepts = [c for c, count in concept_connections.items() if count == 1]
            
            # Calculate coherence score
            coherence_score = self._calculate_framework_coherence(valid_concepts, relationships)
            
            # Calculate completeness score
            completeness_score = self._calculate_framework_completeness(valid_concepts, domain)
            
            return ConceptualFramework(
                framework_id=f"framework_{framework_name.lower().replace(' ', '_')}",
                name=framework_name,
                description=description,
                domain=domain,
                concepts=valid_concepts,
                relationships=relationships,
                central_concepts=central_concepts,
                boundary_concepts=boundary_concepts,
                coherence_score=coherence_score,
                completeness_score=completeness_score
            )
            
        except Exception as e:
            logger.error(f"Error creating conceptual framework: {e}")
            raise
    
    def _calculate_framework_coherence(self, concepts: List[str], relationships: List[ConceptRelationship]) -> float:
        """Calculate coherence score for a conceptual framework"""
        if not concepts:
            return 0.0
        
        # Calculate average relationship strength
        if relationships:
            avg_strength = sum(rel.strength for rel in relationships) / len(relationships)
        else:
            avg_strength = 0.0
        
        # Calculate connectivity ratio
        max_possible_relationships = len(concepts) * (len(concepts) - 1) // 2
        connectivity_ratio = len(relationships) / max_possible_relationships if max_possible_relationships > 0 else 0.0
        
        # Combine metrics
        coherence = (avg_strength * 0.6 + connectivity_ratio * 0.4)
        
        return min(coherence, 1.0)
    
    def _calculate_framework_completeness(self, concepts: List[str], domain: str) -> float:
        """Calculate completeness score for a conceptual framework"""
        # Simplified calculation - in practice would use domain-specific completeness criteria
        if not concepts:
            return 0.0
        
        # Base completeness on number of concepts
        base_completeness = min(len(concepts) / 10, 1.0)
        
        # Adjust based on domain
        domain_adjustments = {
            "ethics": 0.1,
            "epistemology": 0.1,
            "metaphysics": 0.1,
            "logic": 0.1,
            "aesthetics": 0.1
        }
        
        adjustment = domain_adjustments.get(domain.lower(), 0.0)
        completeness = base_completeness + adjustment
        
        return min(completeness, 1.0)
    
    def get_available_concepts(self) -> List[Dict[str, Any]]:
        """Get list of available concepts"""
        return [
            {
                "concept_id": concept.concept_id,
                "name": concept.name,
                "definition": concept.definition,
                "type": concept.concept_type.value,
                "traditions": [t.value for t in concept.traditions],
                "philosophers": concept.philosophers,
                "complexity_score": concept.complexity_score,
                "importance_score": concept.importance_score
            }
            for concept in self.concept_database.values()
        ]
    
    def search_concepts(self, query: str, search_type: str = "name") -> List[Dict[str, Any]]:
        """Search for concepts based on query"""
        results = []
        query_lower = query.lower()
        
        for concept in self.concept_database.values():
            match = False
            
            if search_type == "name" and query_lower in concept.name.lower():
                match = True
            elif search_type == "definition" and query_lower in concept.definition.lower():
                match = True
            elif search_type == "philosopher" and any(query_lower in p.lower() for p in concept.philosophers):
                match = True
            elif search_type == "tradition" and any(query_lower in t.value.lower() for t in concept.traditions):
                match = True
            
            if match:
                results.append({
                    "concept_id": concept.concept_id,
                    "name": concept.name,
                    "definition": concept.definition,
                    "type": concept.concept_type.value,
                    "traditions": [t.value for t in concept.traditions],
                    "philosophers": concept.philosophers,
                    "relevance_score": self._calculate_search_relevance(concept, query, search_type)
                })
        
        # Sort by relevance score
        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        
        return results
    
    def _calculate_search_relevance(self, concept: PhilosophicalConcept, query: str, search_type: str) -> float:
        """Calculate relevance score for search results"""
        query_lower = query.lower()
        relevance = 0.0
        
        if search_type == "name":
            if concept.name.lower() == query_lower:
                relevance = 1.0
            elif concept.name.lower().startswith(query_lower):
                relevance = 0.8
            elif query_lower in concept.name.lower():
                relevance = 0.6
        
        elif search_type == "definition":
            if query_lower in concept.definition.lower():
                relevance = 0.7
        
        elif search_type == "philosopher":
            for philosopher in concept.philosophers:
                if query_lower in philosopher.lower():
                    relevance = 0.8
                    break
        
        elif search_type == "tradition":
            for tradition in concept.traditions:
                if query_lower in tradition.value.lower():
                    relevance = 0.7
                    break
        
        return relevance



