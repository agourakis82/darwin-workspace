"""
Philosophy Core Service

Main orchestration service for the Philosophy plugin, integrating
argument analysis, concept analysis, and ethics analysis.
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
import json
from datetime import datetime

from ..services.argument_analyzer import ArgumentAnalyzerService, ArgumentAnalysis
from ..services.philosophical_concepts import PhilosophicalConceptsService, ConceptAnalysis
from ..services.ethics_analyzer import EthicsAnalyzerService, EthicalAnalysis, EthicalDilemmaType

logger = logging.getLogger(__name__)

@dataclass
class PhilosophyAnalysis:
    """Comprehensive philosophy analysis"""
    analysis_id: str
    timestamp: datetime
    analysis_type: str
    input_text: str
    argument_analysis: Optional[ArgumentAnalysis] = None
    concept_analysis: Optional[ConceptAnalysis] = None
    ethics_analysis: Optional[EthicalAnalysis] = None
    cross_analysis_insights: List[str] = None
    philosophical_significance: float = 0.0
    recommendations: List[str] = None

class PhilosophyCoreService:
    """Core service for philosophy analysis and reasoning"""
    
    def __init__(self):
        self.argument_analyzer = ArgumentAnalyzerService()
        self.concept_analyzer = PhilosophicalConceptsService()
        self.ethics_analyzer = EthicsAnalyzerService()
        
    def analyze_philosophical_text(
        self,
        text: str,
        analysis_types: List[str] = None,
        context: Dict[str, Any] = None
    ) -> PhilosophyAnalysis:
        """
        Perform comprehensive philosophical analysis of text
        
        Args:
            text: Text to analyze
            analysis_types: Types of analysis to perform (argument, concept, ethics)
            context: Additional context information
            
        Returns:
            Comprehensive philosophy analysis
        """
        try:
            analysis_id = f"philosophy_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            analysis_types = analysis_types or ["argument", "concept", "ethics"]
            
            # Initialize analysis
            analysis = PhilosophyAnalysis(
                analysis_id=analysis_id,
                timestamp=datetime.now(),
                analysis_type="comprehensive",
                input_text=text,
                cross_analysis_insights=[],
                recommendations=[]
            )
            
            # Perform argument analysis
            if "argument" in analysis_types:
                try:
                    analysis.argument_analysis = self.argument_analyzer.analyze_argument(text)
                    logger.info("Argument analysis completed")
                except Exception as e:
                    logger.error(f"Error in argument analysis: {e}")
            
            # Perform concept analysis
            if "concept" in analysis_types:
                try:
                    # Extract concepts from text
                    concepts = self._extract_concepts_from_text(text)
                    if concepts:
                        # Analyze the first concept found
                        concept_analysis = self.concept_analyzer.analyze_concept(concepts[0])
                        analysis.concept_analysis = concept_analysis
                        logger.info("Concept analysis completed")
                except Exception as e:
                    logger.error(f"Error in concept analysis: {e}")
            
            # Perform ethics analysis
            if "ethics" in analysis_types:
                try:
                    # Determine if text contains ethical content
                    if self._contains_ethical_content(text):
                        dilemma_type = self._identify_ethical_dilemma_type(text)
                        ethics_analysis = self.ethics_analyzer.analyze_ethical_dilemma(
                            text, dilemma_type, context or {}
                        )
                        analysis.ethics_analysis = ethics_analysis
                        logger.info("Ethics analysis completed")
                except Exception as e:
                    logger.error(f"Error in ethics analysis: {e}")
            
            # Generate cross-analysis insights
            analysis.cross_analysis_insights = self._generate_cross_analysis_insights(analysis)
            
            # Calculate philosophical significance
            analysis.philosophical_significance = self._calculate_philosophical_significance(analysis)
            
            # Generate recommendations
            analysis.recommendations = self._generate_recommendations(analysis)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error in philosophical analysis: {e}")
            raise
    
    def _extract_concepts_from_text(self, text: str) -> List[str]:
        """Extract philosophical concepts from text"""
        concepts = []
        text_lower = text.lower()
        
        # Get available concepts
        available_concepts = self.concept_analyzer.get_available_concepts()
        
        for concept_info in available_concepts:
            concept_name = concept_info["name"].lower()
            if concept_name in text_lower:
                concepts.append(concept_info["concept_id"])
        
        return concepts
    
    def _contains_ethical_content(self, text: str) -> bool:
        """Check if text contains ethical content"""
        ethical_keywords = [
            "ethical", "moral", "right", "wrong", "good", "bad", "justice", "fairness",
            "duty", "obligation", "responsibility", "virtue", "vice", "autonomy",
            "beneficence", "non-maleficence", "dilemma", "conflict", "stakeholder"
        ]
        
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in ethical_keywords)
    
    def _identify_ethical_dilemma_type(self, text: str) -> EthicalDilemmaType:
        """Identify the type of ethical dilemma"""
        text_lower = text.lower()
        
        # Check for specific dilemma types
        if any(word in text_lower for word in ["resource", "allocation", "triage", "funding"]):
            return EthicalDilemmaType.RESOURCE_ALLOCATION
        elif any(word in text_lower for word in ["research", "study", "experiment", "participant"]):
            return EthicalDilemmaType.RESEARCH_ETHICS
        elif any(word in text_lower for word in ["death", "dying", "euthanasia", "end of life"]):
            return EthicalDilemmaType.END_OF_LIFE
        elif any(word in text_lower for word in ["technology", "ai", "artificial", "digital"]):
            return EthicalDilemmaType.TECHNOLOGY_ETHICS
        elif any(word in text_lower for word in ["professional", "workplace", "business", "corporate"]):
            return EthicalDilemmaType.PROFESSIONAL_ETHICS
        else:
            return EthicalDilemmaType.CONFLICT_OF_VALUES
    
    def _generate_cross_analysis_insights(self, analysis: PhilosophyAnalysis) -> List[str]:
        """Generate insights from cross-analysis of different components"""
        insights = []
        
        # Argument-Concept insights
        if analysis.argument_analysis and analysis.concept_analysis:
            if analysis.argument_analysis.argument_type == "deductive":
                insights.append("Deductive argument structure suggests formal logical analysis of the concept")
            elif analysis.argument_analysis.argument_type == "inductive":
                insights.append("Inductive argument structure suggests empirical or experiential analysis of the concept")
            
            if analysis.concept_analysis.conceptual_clarity < 0.5:
                insights.append("Low conceptual clarity may contribute to argument weaknesses")
        
        # Argument-Ethics insights
        if analysis.argument_analysis and analysis.ethics_analysis:
            if analysis.argument_analysis.overall_quality < 0.5:
                insights.append("Weak argument structure may undermine ethical reasoning")
            
            if analysis.ethics_analysis.dilemma.complexity_score > 0.7:
                insights.append("High ethical complexity requires careful argument construction")
        
        # Concept-Ethics insights
        if analysis.concept_analysis and analysis.ethics_analysis:
            if analysis.concept_analysis.concept.concept_type.value == "normative":
                insights.append("Normative concept analysis directly relevant to ethical considerations")
            
            if analysis.concept_analysis.philosophical_significance > 0.8:
                insights.append("High philosophical significance of concept amplifies ethical implications")
        
        # General insights
        if analysis.argument_analysis and analysis.concept_analysis and analysis.ethics_analysis:
            insights.append("Comprehensive analysis reveals multiple philosophical dimensions")
        
        return insights
    
    def _calculate_philosophical_significance(self, analysis: PhilosophyAnalysis) -> float:
        """Calculate overall philosophical significance"""
        significance = 0.0
        components = 0
        
        if analysis.argument_analysis:
            significance += analysis.argument_analysis.overall_quality * 0.3
            components += 1
        
        if analysis.concept_analysis:
            significance += analysis.concept_analysis.philosophical_significance * 0.4
            components += 1
        
        if analysis.ethics_analysis:
            # Use complexity as proxy for significance
            significance += analysis.ethics_analysis.dilemma.complexity_score * 0.3
            components += 1
        
        if components > 0:
            significance = significance / components
        
        return significance
    
    def _generate_recommendations(self, analysis: PhilosophyAnalysis) -> List[str]:
        """Generate recommendations based on analysis"""
        recommendations = []
        
        # Argument-based recommendations
        if analysis.argument_analysis:
            if analysis.argument_analysis.overall_quality < 0.5:
                recommendations.append("Strengthen argument structure and logical reasoning")
            
            if analysis.argument_analysis.fallacies_detected:
                recommendations.append("Address detected logical fallacies")
            
            if analysis.argument_analysis.argument_strength < 0.5:
                recommendations.append("Provide stronger evidence and support for claims")
        
        # Concept-based recommendations
        if analysis.concept_analysis:
            if analysis.concept_analysis.conceptual_clarity < 0.5:
                recommendations.append("Clarify concept definitions and usage")
            
            if analysis.concept_analysis.philosophical_significance > 0.8:
                recommendations.append("Consider broader philosophical implications")
        
        # Ethics-based recommendations
        if analysis.ethics_analysis:
            recommendations.extend(analysis.ethics_analysis.recommendations)
        
        # General recommendations
        if analysis.philosophical_significance > 0.7:
            recommendations.append("High philosophical significance warrants careful consideration")
        
        return recommendations
    
    def analyze_argument_structure(
        self,
        text: str,
        analysis_depth: str = "comprehensive"
    ) -> ArgumentAnalysis:
        """
        Analyze argument structure in text
        
        Args:
            text: Text containing arguments
            analysis_depth: Depth of analysis (basic, intermediate, comprehensive)
            
        Returns:
            Argument analysis
        """
        return self.argument_analyzer.analyze_argument(text)
    
    def analyze_philosophical_concept(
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
        return self.concept_analyzer.analyze_concept(concept_name, analysis_depth)
    
    def analyze_ethical_dilemma(
        self,
        dilemma_description: str,
        dilemma_type: EthicalDilemmaType,
        context: Dict[str, Any] = None
    ) -> EthicalAnalysis:
        """
        Analyze an ethical dilemma
        
        Args:
            dilemma_description: Description of the ethical dilemma
            dilemma_type: Type of ethical dilemma
            context: Additional context information
            
        Returns:
            Ethical analysis
        """
        return self.ethics_analyzer.analyze_ethical_dilemma(dilemma_description, dilemma_type, context)
    
    def create_conceptual_framework(
        self,
        framework_name: str,
        domain: str,
        concepts: List[str],
        description: str = ""
    ):
        """
        Create a conceptual framework
        
        Args:
            framework_name: Name of the framework
            domain: Domain of the framework
            concepts: List of concept IDs
            description: Description of the framework
            
        Returns:
            Conceptual framework
        """
        return self.concept_analyzer.create_conceptual_framework(
            framework_name, domain, concepts, description
        )
    
    def search_philosophical_concepts(
        self,
        query: str,
        search_type: str = "name"
    ) -> List[Dict[str, Any]]:
        """
        Search for philosophical concepts
        
        Args:
            query: Search query
            search_type: Type of search (name, definition, philosopher, tradition)
            
        Returns:
            List of matching concepts
        """
        return self.concept_analyzer.search_concepts(query, search_type)
    
    def get_available_ethical_frameworks(self) -> List[Dict[str, Any]]:
        """Get available ethical frameworks"""
        return self.ethics_analyzer.get_ethical_frameworks()
    
    def get_available_ethical_principles(self) -> List[Dict[str, Any]]:
        """Get available ethical principles"""
        return self.ethics_analyzer.get_ethical_principles()
    
    def get_available_dilemma_types(self) -> List[Dict[str, Any]]:
        """Get available dilemma types"""
        return self.ethics_analyzer.get_dilemma_types()
    
    def get_philosophical_domains(self) -> List[Dict[str, Any]]:
        """Get available philosophical domains"""
        return [
            {
                "domain": "epistemology",
                "name": "Epistemology",
                "description": "Study of knowledge, belief, and justification",
                "key_concepts": ["knowledge", "truth", "belief", "justification", "evidence"],
                "key_philosophers": ["Plato", "Descartes", "Locke", "Kant", "Gettier"]
            },
            {
                "domain": "metaphysics",
                "name": "Metaphysics",
                "description": "Study of fundamental nature of reality",
                "key_concepts": ["being", "existence", "reality", "identity", "causation"],
                "key_philosophers": ["Aristotle", "Descartes", "Leibniz", "Kant", "Heidegger"]
            },
            {
                "domain": "ethics",
                "name": "Ethics",
                "description": "Study of moral values and principles",
                "key_concepts": ["good", "right", "virtue", "duty", "justice"],
                "key_philosophers": ["Aristotle", "Kant", "Mill", "Rawls", "Singer"]
            },
            {
                "domain": "logic",
                "name": "Logic",
                "description": "Study of valid reasoning and argumentation",
                "key_concepts": ["argument", "validity", "soundness", "fallacy", "inference"],
                "key_philosophers": ["Aristotle", "Frege", "Russell", "Wittgenstein", "Quine"]
            },
            {
                "domain": "aesthetics",
                "name": "Aesthetics",
                "description": "Study of beauty, art, and taste",
                "key_concepts": ["beauty", "art", "taste", "sublime", "aesthetic experience"],
                "key_philosophers": ["Plato", "Kant", "Hume", "Burke", "Danto"]
            },
            {
                "domain": "political_philosophy",
                "name": "Political Philosophy",
                "description": "Study of government, justice, and political systems",
                "key_concepts": ["justice", "freedom", "equality", "authority", "democracy"],
                "key_philosophers": ["Plato", "Hobbes", "Locke", "Rousseau", "Rawls"]
            }
        ]
    
    def get_philosophical_traditions(self) -> List[Dict[str, Any]]:
        """Get available philosophical traditions"""
        return [
            {
                "tradition": "ancient_greek",
                "name": "Ancient Greek Philosophy",
                "period": "6th-3rd century BCE",
                "key_philosophers": ["Socrates", "Plato", "Aristotle", "Epicurus", "Stoics"],
                "characteristics": ["Rational inquiry", "Systematic thinking", "Foundational concepts"]
            },
            {
                "tradition": "medieval",
                "name": "Medieval Philosophy",
                "period": "5th-15th century CE",
                "key_philosophers": ["Augustine", "Aquinas", "Anselm", "Ockham"],
                "characteristics": ["Theological integration", "Scholastic method", "Faith and reason"]
            },
            {
                "tradition": "modern",
                "name": "Modern Philosophy",
                "period": "16th-18th century CE",
                "key_philosophers": ["Descartes", "Locke", "Hume", "Kant", "Spinoza"],
                "characteristics": ["Rationalism vs. empiricism", "Enlightenment", "Systematic philosophy"]
            },
            {
                "tradition": "contemporary",
                "name": "Contemporary Philosophy",
                "period": "19th-21st century CE",
                "key_philosophers": ["Rawls", "Nozick", "Singer", "Nussbaum", "Chalmers"],
                "characteristics": ["Analytic and continental", "Interdisciplinary", "Applied philosophy"]
            },
            {
                "tradition": "analytic",
                "name": "Analytic Philosophy",
                "period": "20th-21st century CE",
                "key_philosophers": ["Russell", "Wittgenstein", "Quine", "Davidson", "Kripke"],
                "characteristics": ["Logical analysis", "Clarity", "Scientific method"]
            },
            {
                "tradition": "continental",
                "name": "Continental Philosophy",
                "period": "19th-21st century CE",
                "key_philosophers": ["Hegel", "Heidegger", "Sartre", "Derrida", "Foucault"],
                "characteristics": ["Historical approach", "Existential themes", "Critical theory"]
            }
        ]
    
    def generate_philosophical_summary(self, analysis: PhilosophyAnalysis) -> Dict[str, Any]:
        """Generate a summary of philosophical analysis"""
        summary = {
            "analysis_id": analysis.analysis_id,
            "timestamp": analysis.timestamp.isoformat(),
            "input_length": len(analysis.input_text),
            "analysis_components": [],
            "key_findings": [],
            "philosophical_significance": analysis.philosophical_significance,
            "recommendations": analysis.recommendations
        }
        
        # Add component summaries
        if analysis.argument_analysis:
            summary["analysis_components"].append("argument_analysis")
            summary["key_findings"].append({
                "type": "argument",
                "quality": analysis.argument_analysis.overall_quality,
                "strength": analysis.argument_analysis.argument_strength,
                "fallacies": len(analysis.argument_analysis.fallacies_detected)
            })
        
        if analysis.concept_analysis:
            summary["analysis_components"].append("concept_analysis")
            summary["key_findings"].append({
                "type": "concept",
                "concept": analysis.concept_analysis.concept.name,
                "clarity": analysis.concept_analysis.conceptual_clarity,
                "significance": analysis.concept_analysis.philosophical_significance
            })
        
        if analysis.ethics_analysis:
            summary["analysis_components"].append("ethics_analysis")
            summary["key_findings"].append({
                "type": "ethics",
                "dilemma_type": analysis.ethics_analysis.dilemma.dilemma_type.value,
                "complexity": analysis.ethics_analysis.dilemma.complexity_score,
                "stakeholders": len(analysis.ethics_analysis.dilemma.stakeholders)
            })
        
        # Add cross-analysis insights
        summary["cross_analysis_insights"] = analysis.cross_analysis_insights
        
        return summary



