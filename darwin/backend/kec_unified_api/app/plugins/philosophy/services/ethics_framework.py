"""
Philosophy Plugin - Ethics Framework Service
Implements ethical reasoning and evaluation
"""

import logging
import re
from typing import List, Dict, Any, Optional, Tuple
from ..models.philosophy_models import (
    EthicalReasoning, EthicalDilemma, EthicalEvaluationResult,
    EthicalFramework, EthicalPrinciple, EthicalValue, EthicalConflict,
    EthicalDecision, EthicalJustification, EthicalConsequence, EthicalStakeholder
)

logger = logging.getLogger(__name__)


class EthicsFramework:
    """Service for ethical reasoning and evaluation"""
    
    def __init__(self):
        # Ethical frameworks
        self.frameworks = {
            "utilitarianism": EthicalFramework(
                framework_id="utilitarianism",
                name="Utilitarianism",
                description="Maximize overall happiness and minimize suffering",
                key_principles=[
                    "Greatest good for the greatest number",
                    "Consequences matter most",
                    "Equal consideration of interests"
                ],
                strengths=[
                    "Clear decision criterion",
                    "Considers all affected parties",
                    "Practical for policy decisions"
                ],
                weaknesses=[
                    "Difficult to measure happiness",
                    "May justify harmful actions",
                    "Ignores individual rights"
                ]
            ),
            "deontology": EthicalFramework(
                framework_id="deontology",
                name="Deontological Ethics",
                description="Focus on duties and rules, not consequences",
                key_principles=[
                    "Act according to moral rules",
                    "Respect for persons",
                    "Categorical imperative"
                ],
                strengths=[
                    "Protects individual rights",
                    "Clear moral rules",
                    "Respects human dignity"
                ],
                weaknesses=[
                    "Rigid application of rules",
                    "May lead to bad outcomes",
                    "Conflicting duties"
                ]
            ),
            "virtue_ethics": EthicalFramework(
                framework_id="virtue_ethics",
                name="Virtue Ethics",
                description="Focus on character and virtues",
                key_principles=[
                    "Develop virtuous character",
                    "Act as a virtuous person would",
                    "Balance between extremes"
                ],
                strengths=[
                    "Focuses on character development",
                    "Flexible application",
                    "Considers context"
                ],
                weaknesses=[
                    "Vague guidance",
                    "Cultural relativism",
                    "Difficult to apply consistently"
                ]
            ),
            "care_ethics": EthicalFramework(
                framework_id="care_ethics",
                name="Care Ethics",
                description="Focus on relationships and care",
                key_principles=[
                    "Maintain relationships",
                    "Show care and compassion",
                    "Consider context and relationships"
                ],
                strengths=[
                    "Values relationships",
                    "Considers emotions",
                    "Practical for personal decisions"
                ],
                weaknesses=[
                    "May favor partiality",
                    "Difficult to generalize",
                    "May ignore justice"
                ]
            ),
            "justice_ethics": EthicalFramework(
                framework_id="justice_ethics",
                name="Justice Ethics",
                description="Focus on fairness and equality",
                key_principles=[
                    "Treat equals equally",
                    "Distribute benefits and burdens fairly",
                    "Respect human rights"
                ],
                strengths=[
                    "Promotes fairness",
                    "Protects vulnerable groups",
                    "Clear principles"
                ],
                weaknesses=[
                    "May conflict with efficiency",
                    "Difficult to define fairness",
                    "May ignore individual needs"
                ]
            )
        }
        
        # Ethical principles
        self.principles = {
            "autonomy": EthicalPrinciple(
                principle_id="autonomy",
                name="Autonomy",
                description="Respect for individual self-determination",
                importance=0.9,
                conflicts_with=["paternalism", "coercion"]
            ),
            "beneficence": EthicalPrinciple(
                principle_id="beneficence",
                name="Beneficence",
                description="Do good and promote well-being",
                importance=0.8,
                conflicts_with=["maleficence", "harm"]
            ),
            "non_maleficence": EthicalPrinciple(
                principle_id="non_maleficence",
                name="Non-maleficence",
                description="Do no harm",
                importance=0.9,
                conflicts_with=["harm", "maleficence"]
            ),
            "justice": EthicalPrinciple(
                principle_id="justice",
                name="Justice",
                description="Fairness and equality",
                importance=0.8,
                conflicts_with=["discrimination", "unfairness"]
            ),
            "fidelity": EthicalPrinciple(
                principle_id="fidelity",
                name="Fidelity",
                description="Keep promises and maintain trust",
                importance=0.7,
                conflicts_with=["betrayal", "deception"]
            ),
            "veracity": EthicalPrinciple(
                principle_id="veracity",
                name="Veracity",
                description="Truthfulness and honesty",
                importance=0.8,
                conflicts_with=["lying", "deception"]
            )
        }
        
        # Ethical values
        self.values = {
            "human_dignity": EthicalValue(
                value_id="human_dignity",
                name="Human Dignity",
                description="Inherent worth of all human beings",
                importance=0.95,
                universal=True
            ),
            "freedom": EthicalValue(
                value_id="freedom",
                name="Freedom",
                description="Individual liberty and choice",
                importance=0.8,
                universal=True
            ),
            "equality": EthicalValue(
                value_id="equality",
                name="Equality",
                description="Equal treatment and opportunity",
                importance=0.8,
                universal=True
            ),
            "compassion": EthicalValue(
                value_id="compassion",
                name="Compassion",
                description="Empathy and care for others",
                importance=0.7,
                universal=True
            ),
            "honesty": EthicalValue(
                value_id="honesty",
                name="Honesty",
                description="Truthfulness and integrity",
                importance=0.8,
                universal=True
            ),
            "responsibility": EthicalValue(
                value_id="responsibility",
                name="Responsibility",
                description="Accountability for actions",
                importance=0.7,
                universal=True
            )
        }

    def analyze_ethical_dilemma(self, dilemma: EthicalDilemma) -> EthicalReasoning:
        """Analyze an ethical dilemma using multiple frameworks"""
        try:
            # Identify stakeholders
            stakeholders = self._identify_stakeholders(dilemma)
            
            # Analyze from different ethical frameworks
            framework_analyses = {}
            for framework_id, framework in self.frameworks.items():
                analysis = self._analyze_with_framework(dilemma, framework, stakeholders)
                framework_analyses[framework_id] = analysis
            
            # Identify ethical conflicts
            conflicts = self._identify_ethical_conflicts(dilemma, stakeholders)
            
            # Generate recommendations
            recommendations = self._generate_ethical_recommendations(framework_analyses, conflicts)
            
            # Assess overall ethical complexity
            complexity_score = self._assess_ethical_complexity(dilemma, conflicts, stakeholders)
            
            return EthicalReasoning(
                dilemma=dilemma,
                stakeholders=stakeholders,
                framework_analyses=framework_analyses,
                conflicts=conflicts,
                recommendations=recommendations,
                complexity_score=complexity_score
            )
            
        except Exception as e:
            logger.error(f"Error analyzing ethical dilemma: {e}")
            raise

    def evaluate_ethical_decision(self, decision: str, context: str, 
                                framework: str = "utilitarianism") -> EthicalEvaluationResult:
        """Evaluate an ethical decision using a specific framework"""
        try:
            # Get the framework
            if framework not in self.frameworks:
                framework = "utilitarianism"  # Default
            
            ethical_framework = self.frameworks[framework]
            
            # Analyze the decision
            analysis = self._analyze_decision(decision, context, ethical_framework)
            
            # Calculate ethical score
            ethical_score = self._calculate_ethical_score(analysis, ethical_framework)
            
            # Generate justification
            justification = self._generate_justification(analysis, ethical_framework, ethical_score)
            
            # Identify consequences
            consequences = self._identify_consequences(decision, context, ethical_framework)
            
            return EthicalEvaluationResult(
                dilemma_summary=context,
                evaluated_option=decision,
                framework_applied=framework,
                ethical_score=ethical_score,
                justification=justification,
                consequences=consequences
            )
            
        except Exception as e:
            logger.error(f"Error evaluating ethical decision: {e}")
            raise

    def _identify_stakeholders(self, dilemma: EthicalDilemma) -> List[EthicalStakeholder]:
        """Identify stakeholders affected by the dilemma"""
        try:
            stakeholders = []
            
            # Extract stakeholders from scenario
            scenario_lower = dilemma.scenario.lower()
            
            # Common stakeholder patterns
            stakeholder_patterns = {
                "patients": ["patient", "patients", "sick", "ill", "medical"],
                "doctors": ["doctor", "physician", "medical professional", "healthcare provider"],
                "family": ["family", "relatives", "loved ones", "spouse", "children"],
                "society": ["society", "public", "community", "citizens"],
                "employers": ["employer", "company", "organization", "business"],
                "employees": ["employee", "worker", "staff", "personnel"],
                "government": ["government", "state", "authorities", "officials"],
                "environment": ["environment", "nature", "ecosystem", "wildlife"]
            }
            
            for stakeholder_type, keywords in stakeholder_patterns.items():
                if any(keyword in scenario_lower for keyword in keywords):
                    stakeholders.append(EthicalStakeholder(
                        stakeholder_id=stakeholder_type,
                        name=stakeholder_type.title(),
                        description=f"Affected {stakeholder_type}",
                        interests=self._get_stakeholder_interests(stakeholder_type),
                        power_level=self._get_stakeholder_power(stakeholder_type),
                        vulnerability_level=self._get_stakeholder_vulnerability(stakeholder_type)
                    ))
            
            # If no stakeholders identified, add generic ones
            if not stakeholders:
                stakeholders.extend([
                    EthicalStakeholder(
                        stakeholder_id="decision_maker",
                        name="Decision Maker",
                        description="Person making the decision",
                        interests=["Making the right choice"],
                        power_level=0.8,
                        vulnerability_level=0.3
                    ),
                    EthicalStakeholder(
                        stakeholder_id="affected_party",
                        name="Affected Party",
                        description="Person affected by the decision",
                        interests=["Fair treatment"],
                        power_level=0.3,
                        vulnerability_level=0.7
                    )
                ])
            
            return stakeholders
            
        except Exception as e:
            logger.error(f"Error identifying stakeholders: {e}")
            return []

    def _analyze_with_framework(self, dilemma: EthicalDilemma, 
                              framework: EthicalFramework, 
                              stakeholders: List[EthicalStakeholder]) -> Dict[str, Any]:
        """Analyze dilemma using a specific ethical framework"""
        try:
            analysis = {
                "framework": framework.name,
                "principles_applied": [],
                "recommendation": "",
                "reasoning": "",
                "strengths": [],
                "weaknesses": []
            }
            
            # Apply framework-specific analysis
            if framework.framework_id == "utilitarianism":
                analysis.update(self._analyze_utilitarian(dilemma, stakeholders))
            elif framework.framework_id == "deontology":
                analysis.update(self._analyze_deontological(dilemma, stakeholders))
            elif framework.framework_id == "virtue_ethics":
                analysis.update(self._analyze_virtue_ethics(dilemma, stakeholders))
            elif framework.framework_id == "care_ethics":
                analysis.update(self._analyze_care_ethics(dilemma, stakeholders))
            elif framework.framework_id == "justice_ethics":
                analysis.update(self._analyze_justice_ethics(dilemma, stakeholders))
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing with framework: {e}")
            return {}

    def _analyze_utilitarian(self, dilemma: EthicalDilemma, 
                           stakeholders: List[EthicalStakeholder]) -> Dict[str, Any]:
        """Analyze using utilitarian framework"""
        try:
            # Count stakeholders and their interests
            total_stakeholders = len(stakeholders)
            high_power_stakeholders = [s for s in stakeholders if s.power_level > 0.6]
            vulnerable_stakeholders = [s for s in stakeholders if s.vulnerability_level > 0.6]
            
            # Utilitarian recommendation
            if total_stakeholders > 2:
                recommendation = "Consider the option that benefits the greatest number of stakeholders"
            else:
                recommendation = "Weigh the benefits and harms for each stakeholder"
            
            reasoning = f"Utilitarian analysis considers {total_stakeholders} stakeholders. "
            if vulnerable_stakeholders:
                reasoning += f"Special attention to {len(vulnerable_stakeholders)} vulnerable stakeholders. "
            if high_power_stakeholders:
                reasoning += f"Consider impact on {len(high_power_stakeholders)} high-power stakeholders."
            
            return {
                "principles_applied": ["Greatest good for greatest number", "Consequence-based reasoning"],
                "recommendation": recommendation,
                "reasoning": reasoning,
                "strengths": ["Considers all affected parties", "Practical decision-making"],
                "weaknesses": ["Difficult to measure happiness", "May ignore individual rights"]
            }
            
        except Exception as e:
            logger.error(f"Error in utilitarian analysis: {e}")
            return {}

    def _analyze_deontological(self, dilemma: EthicalDilemma, 
                             stakeholders: List[EthicalStakeholder]) -> Dict[str, Any]:
        """Analyze using deontological framework"""
        try:
            # Focus on duties and rules
            recommendation = "Follow moral rules and duties regardless of consequences"
            reasoning = "Deontological analysis focuses on the rightness of actions based on moral rules, not outcomes."
            
            # Check for duty conflicts
            duty_conflicts = []
            if len(stakeholders) > 1:
                duty_conflicts.append("Conflicting duties to different stakeholders")
            
            if duty_conflicts:
                reasoning += f" Potential conflicts: {', '.join(duty_conflicts)}."
            
            return {
                "principles_applied": ["Respect for persons", "Categorical imperative", "Duty-based reasoning"],
                "recommendation": recommendation,
                "reasoning": reasoning,
                "strengths": ["Protects individual rights", "Clear moral guidance"],
                "weaknesses": ["May lead to bad outcomes", "Rigid application"]
            }
            
        except Exception as e:
            logger.error(f"Error in deontological analysis: {e}")
            return {}

    def _analyze_virtue_ethics(self, dilemma: EthicalDilemma, 
                             stakeholders: List[EthicalStakeholder]) -> Dict[str, Any]:
        """Analyze using virtue ethics framework"""
        try:
            # Focus on character and virtues
            recommendation = "Act as a virtuous person would in this situation"
            reasoning = "Virtue ethics focuses on developing good character and acting virtuously."
            
            # Identify relevant virtues
            relevant_virtues = []
            if any(s.vulnerability_level > 0.6 for s in stakeholders):
                relevant_virtues.append("compassion")
            if len(stakeholders) > 1:
                relevant_virtues.append("justice")
            relevant_virtues.extend(["honesty", "courage", "wisdom"])
            
            reasoning += f" Relevant virtues: {', '.join(relevant_virtues)}."
            
            return {
                "principles_applied": ["Virtue-based reasoning", "Character development", "Contextual decision-making"],
                "recommendation": recommendation,
                "reasoning": reasoning,
                "strengths": ["Flexible application", "Considers context"],
                "weaknesses": ["Vague guidance", "Cultural relativism"]
            }
            
        except Exception as e:
            logger.error(f"Error in virtue ethics analysis: {e}")
            return {}

    def _analyze_care_ethics(self, dilemma: EthicalDilemma, 
                           stakeholders: List[EthicalStakeholder]) -> Dict[str, Any]:
        """Analyze using care ethics framework"""
        try:
            # Focus on relationships and care
            recommendation = "Maintain relationships and show care for all stakeholders"
            reasoning = "Care ethics emphasizes maintaining relationships and showing compassion."
            
            # Identify relationship dynamics
            relationship_notes = []
            if len(stakeholders) > 2:
                relationship_notes.append("Complex relationship network")
            if any(s.vulnerability_level > 0.6 for s in stakeholders):
                relationship_notes.append("Vulnerable stakeholders need special care")
            
            if relationship_notes:
                reasoning += f" Relationship considerations: {', '.join(relationship_notes)}."
            
            return {
                "principles_applied": ["Relationship maintenance", "Care and compassion", "Contextual sensitivity"],
                "recommendation": recommendation,
                "reasoning": reasoning,
                "strengths": ["Values relationships", "Considers emotions"],
                "weaknesses": ["May favor partiality", "Difficult to generalize"]
            }
            
        except Exception as e:
            logger.error(f"Error in care ethics analysis: {e}")
            return {}

    def _analyze_justice_ethics(self, dilemma: EthicalDilemma, 
                              stakeholders: List[EthicalStakeholder]) -> Dict[str, Any]:
        """Analyze using justice ethics framework"""
        try:
            # Focus on fairness and equality
            recommendation = "Ensure fair treatment and equal consideration for all stakeholders"
            reasoning = "Justice ethics focuses on fairness, equality, and respect for rights."
            
            # Check for inequality issues
            inequality_issues = []
            power_levels = [s.power_level for s in stakeholders]
            if max(power_levels) - min(power_levels) > 0.5:
                inequality_issues.append("Significant power disparities")
            
            vulnerability_levels = [s.vulnerability_level for s in stakeholders]
            if max(vulnerability_levels) - min(vulnerability_levels) > 0.5:
                inequality_issues.append("Unequal vulnerability levels")
            
            if inequality_issues:
                reasoning += f" Justice concerns: {', '.join(inequality_issues)}."
            
            return {
                "principles_applied": ["Fairness", "Equality", "Respect for rights"],
                "recommendation": recommendation,
                "reasoning": reasoning,
                "strengths": ["Promotes fairness", "Protects vulnerable groups"],
                "weaknesses": ["May conflict with efficiency", "Difficult to define fairness"]
            }
            
        except Exception as e:
            logger.error(f"Error in justice ethics analysis: {e}")
            return {}

    def _identify_ethical_conflicts(self, dilemma: EthicalDilemma, 
                                  stakeholders: List[EthicalStakeholder]) -> List[EthicalConflict]:
        """Identify ethical conflicts in the dilemma"""
        try:
            conflicts = []
            
            # Check for principle conflicts
            if len(stakeholders) > 1:
                conflicts.append(EthicalConflict(
                    conflict_id="stakeholder_interests",
                    conflict_type="stakeholder_interests",
                    description="Conflicting interests between stakeholders",
                    severity="moderate",
                    affected_principles=["autonomy", "beneficence"],
                    resolution_suggestions=["Seek compromise", "Prioritize most vulnerable"]
                ))
            
            # Check for power imbalances
            power_levels = [s.power_level for s in stakeholders]
            if max(power_levels) - min(power_levels) > 0.6:
                conflicts.append(EthicalConflict(
                    conflict_id="power_imbalance",
                    conflict_type="power_imbalance",
                    description="Significant power imbalance between stakeholders",
                    severity="high",
                    affected_principles=["justice", "autonomy"],
                    resolution_suggestions=["Protect vulnerable stakeholders", "Ensure fair representation"]
                ))
            
            # Check for vulnerability issues
            vulnerable_stakeholders = [s for s in stakeholders if s.vulnerability_level > 0.7]
            if vulnerable_stakeholders:
                conflicts.append(EthicalConflict(
                    conflict_id="vulnerability_protection",
                    conflict_type="vulnerability_protection",
                    description="Need to protect vulnerable stakeholders",
                    severity="high",
                    affected_principles=["non_maleficence", "beneficence"],
                    resolution_suggestions=["Extra protection for vulnerable", "Consider their needs first"]
                ))
            
            return conflicts
            
        except Exception as e:
            logger.error(f"Error identifying ethical conflicts: {e}")
            return []

    def _generate_ethical_recommendations(self, framework_analyses: Dict[str, Any], 
                                        conflicts: List[EthicalConflict]) -> List[str]:
        """Generate ethical recommendations based on analysis"""
        try:
            recommendations = []
            
            # Framework-based recommendations
            for framework_id, analysis in framework_analyses.items():
                if "recommendation" in analysis:
                    recommendations.append(f"{analysis['framework']}: {analysis['recommendation']}")
            
            # Conflict-based recommendations
            for conflict in conflicts:
                recommendations.extend(conflict.resolution_suggestions)
            
            # General recommendations
            recommendations.extend([
                "Consider all stakeholders' perspectives",
                "Evaluate both short-term and long-term consequences",
                "Ensure transparency in decision-making",
                "Document the reasoning process",
                "Seek input from relevant experts"
            ])
            
            return list(set(recommendations))  # Remove duplicates
            
        except Exception as e:
            logger.error(f"Error generating ethical recommendations: {e}")
            return ["Consider all ethical implications carefully"]

    def _assess_ethical_complexity(self, dilemma: EthicalDilemma, 
                                 conflicts: List[EthicalConflict], 
                                 stakeholders: List[EthicalStakeholder]) -> float:
        """Assess the complexity of the ethical dilemma"""
        try:
            complexity = 0.0
            
            # Base complexity from number of stakeholders
            complexity += min(len(stakeholders) / 10.0, 0.3)
            
            # Complexity from conflicts
            complexity += min(len(conflicts) / 5.0, 0.3)
            
            # Complexity from scenario length (proxy for complexity)
            complexity += min(len(dilemma.scenario.split()) / 100.0, 0.2)
            
            # Complexity from number of options
            complexity += min(len(dilemma.options) / 5.0, 0.2)
            
            return min(complexity, 1.0)
            
        except Exception as e:
            logger.error(f"Error assessing ethical complexity: {e}")
            return 0.5

    def _analyze_decision(self, decision: str, context: str, 
                         framework: EthicalFramework) -> Dict[str, Any]:
        """Analyze a specific decision using a framework"""
        try:
            analysis = {
                "decision": decision,
                "context": context,
                "framework": framework.name,
                "principles_considered": [],
                "stakeholders_affected": [],
                "consequences": [],
                "ethical_concerns": []
            }
            
            # Framework-specific analysis
            if framework.framework_id == "utilitarianism":
                analysis["principles_considered"] = ["Greatest good", "Consequence evaluation"]
                analysis["ethical_concerns"] = ["Outcome measurement", "Stakeholder counting"]
            elif framework.framework_id == "deontology":
                analysis["principles_considered"] = ["Duty fulfillment", "Rule following"]
                analysis["ethical_concerns"] = ["Rule conflicts", "Duty prioritization"]
            elif framework.framework_id == "virtue_ethics":
                analysis["principles_considered"] = ["Virtue demonstration", "Character development"]
                analysis["ethical_concerns"] = ["Virtue identification", "Contextual application"]
            elif framework.framework_id == "care_ethics":
                analysis["principles_considered"] = ["Relationship maintenance", "Care provision"]
                analysis["ethical_concerns"] = ["Relationship balance", "Care prioritization"]
            elif framework.framework_id == "justice_ethics":
                analysis["principles_considered"] = ["Fairness", "Equality"]
                analysis["ethical_concerns"] = ["Fairness definition", "Equality measurement"]
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing decision: {e}")
            return {}

    def _calculate_ethical_score(self, analysis: Dict[str, Any], 
                               framework: EthicalFramework) -> float:
        """Calculate ethical score for a decision"""
        try:
            score = 0.5  # Base score
            
            # Adjust based on framework
            if framework.framework_id == "utilitarianism":
                # Higher score for decisions that consider consequences
                if "consequence" in analysis.get("principles_considered", []):
                    score += 0.2
            elif framework.framework_id == "deontology":
                # Higher score for decisions that follow rules
                if "rule" in analysis.get("principles_considered", []):
                    score += 0.2
            elif framework.framework_id == "virtue_ethics":
                # Higher score for decisions that demonstrate virtue
                if "virtue" in analysis.get("principles_considered", []):
                    score += 0.2
            elif framework.framework_id == "care_ethics":
                # Higher score for decisions that show care
                if "care" in analysis.get("principles_considered", []):
                    score += 0.2
            elif framework.framework_id == "justice_ethics":
                # Higher score for decisions that promote justice
                if "justice" in analysis.get("principles_considered", []):
                    score += 0.2
            
            # Adjust based on ethical concerns
            concerns = analysis.get("ethical_concerns", [])
            if len(concerns) > 0:
                score -= len(concerns) * 0.1
            
            return max(0.0, min(1.0, score))
            
        except Exception as e:
            logger.error(f"Error calculating ethical score: {e}")
            return 0.5

    def _generate_justification(self, analysis: Dict[str, Any], 
                              framework: EthicalFramework, 
                              ethical_score: float) -> str:
        """Generate justification for the ethical evaluation"""
        try:
            justification_parts = []
            
            # Framework-based justification
            justification_parts.append(f"From a {framework.name} perspective:")
            
            # Score-based justification
            if ethical_score > 0.7:
                justification_parts.append("This decision is ethically sound")
            elif ethical_score > 0.4:
                justification_parts.append("This decision has mixed ethical implications")
            else:
                justification_parts.append("This decision raises ethical concerns")
            
            # Principle-based justification
            principles = analysis.get("principles_considered", [])
            if principles:
                justification_parts.append(f"Key principles: {', '.join(principles)}")
            
            # Concern-based justification
            concerns = analysis.get("ethical_concerns", [])
            if concerns:
                justification_parts.append(f"Ethical concerns: {', '.join(concerns)}")
            
            return ". ".join(justification_parts) + "."
            
        except Exception as e:
            logger.error(f"Error generating justification: {e}")
            return "Unable to generate justification."

    def _identify_consequences(self, decision: str, context: str, 
                             framework: EthicalFramework) -> Dict[str, Any]:
        """Identify consequences of the decision"""
        try:
            consequences = {
                "short_term": [],
                "long_term": [],
                "intended": [],
                "unintended": [],
                "stakeholder_impact": {}
            }
            
            # Framework-specific consequences
            if framework.framework_id == "utilitarianism":
                consequences["intended"].append("Maximize overall happiness")
                consequences["unintended"].append("May harm some individuals")
            elif framework.framework_id == "deontology":
                consequences["intended"].append("Fulfill moral duties")
                consequences["unintended"].append("May lead to bad outcomes")
            elif framework.framework_id == "virtue_ethics":
                consequences["intended"].append("Demonstrate virtue")
                consequences["unintended"].append("May be inconsistent")
            elif framework.framework_id == "care_ethics":
                consequences["intended"].append("Maintain relationships")
                consequences["unintended"].append("May favor some over others")
            elif framework.framework_id == "justice_ethics":
                consequences["intended"].append("Promote fairness")
                consequences["unintended"].append("May conflict with efficiency")
            
            # General consequences
            consequences["short_term"].extend([
                "Immediate impact on stakeholders",
                "Decision implementation effects"
            ])
            
            consequences["long_term"].extend([
                "Long-term relationship effects",
                "Precedent setting implications"
            ])
            
            return consequences
            
        except Exception as e:
            logger.error(f"Error identifying consequences: {e}")
            return {}

    def _get_stakeholder_interests(self, stakeholder_type: str) -> List[str]:
        """Get typical interests for a stakeholder type"""
        interests_map = {
            "patients": ["Health", "Safety", "Autonomy", "Quality care"],
            "doctors": ["Patient care", "Professional standards", "Ethics", "Safety"],
            "family": ["Loved one's welfare", "Information", "Involvement", "Support"],
            "society": ["Public health", "Safety", "Justice", "Resource allocation"],
            "employers": ["Efficiency", "Profit", "Compliance", "Reputation"],
            "employees": ["Job security", "Fair treatment", "Safety", "Rights"],
            "government": ["Public interest", "Compliance", "Justice", "Order"],
            "environment": ["Protection", "Sustainability", "Biodiversity", "Health"]
        }
        return interests_map.get(stakeholder_type, ["General welfare"])

    def _get_stakeholder_power(self, stakeholder_type: str) -> float:
        """Get power level for a stakeholder type"""
        power_map = {
            "patients": 0.3,
            "doctors": 0.7,
            "family": 0.4,
            "society": 0.6,
            "employers": 0.8,
            "employees": 0.4,
            "government": 0.9,
            "environment": 0.2
        }
        return power_map.get(stakeholder_type, 0.5)

    def _get_stakeholder_vulnerability(self, stakeholder_type: str) -> float:
        """Get vulnerability level for a stakeholder type"""
        vulnerability_map = {
            "patients": 0.8,
            "doctors": 0.3,
            "family": 0.6,
            "society": 0.4,
            "employers": 0.2,
            "employees": 0.6,
            "government": 0.1,
            "environment": 0.9
        }
        return vulnerability_map.get(stakeholder_type, 0.5)
