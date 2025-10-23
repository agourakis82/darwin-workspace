"""
Philosophy Plugin - Argument Analysis Service
Implements argument structure analysis and fallacy detection
"""

import logging
import re
from typing import List, Dict, Any, Optional, Tuple
from ..models.philosophy_models import (
    ArgumentAnalysis, LogicalStructure, ArgumentPremise, ArgumentConclusion,
    FallacyDetection, ArgumentType, FallacyType, PhilosophicalDomain
)

logger = logging.getLogger(__name__)


class ArgumentAnalyzer:
    """Service for philosophical argument analysis"""
    
    def __init__(self):
        # Common argument indicators
        self.premise_indicators = [
            "because", "since", "given that", "as", "for", "in view of",
            "considering", "taking into account", "on the grounds that",
            "the reason is", "it follows that", "this is because"
        ]
        
        self.conclusion_indicators = [
            "therefore", "thus", "hence", "so", "consequently", "as a result",
            "it follows that", "we can conclude", "this shows that",
            "this proves that", "this demonstrates", "in conclusion"
        ]
        
        # Fallacy patterns
        self.fallacy_patterns = {
            FallacyType.AD_HOMINEM: [
                r"you're just (?:a|an) \w+",
                r"that's what (?:a|an) \w+ would say",
                r"you can't trust \w+ because",
                r"typical \w+ response"
            ],
            FallacyType.STRAW_MAN: [
                r"so you're saying",
                r"what you really mean is",
                r"in other words",
                r"you're arguing that"
            ],
            FallacyType.FALSE_DILEMMA: [
                r"either \w+ or \w+",
                r"you're either with us or against us",
                r"there are only two options",
                r"it's either \w+ or nothing"
            ],
            FallacyType.SLIPPERY_SLOPE: [
                r"if we allow \w+, then \w+",
                r"this will lead to",
                r"the next thing you know",
                r"before long"
            ],
            FallacyType.APPEAL_TO_AUTHORITY: [
                r"experts say",
                r"studies show",
                r"research proves",
                r"according to \w+"
            ],
            FallacyType.APPEAL_TO_EMOTION: [
                r"think of the children",
                r"how would you feel if",
                r"this is outrageous",
                r"we can't let this happen"
            ],
            FallacyType.BEGGING_THE_QUESTION: [
                r"it's obvious that",
                r"clearly",
                r"everyone knows that",
                r"it's a fact that"
            ],
            FallacyType.HASTY_GENERALIZATION: [
                r"all \w+ are",
                r"every \w+ does",
                r"no \w+ ever",
                r"typical \w+"
            ],
            FallacyType.POST_HOC: [
                r"after \w+, then \w+",
                r"since \w+ happened, \w+ must have caused it",
                r"correlation means causation"
            ],
            FallacyType.RED_HERRING: [
                r"but what about",
                r"that's not the real issue",
                r"you're missing the point",
                r"that's irrelevant"
            ]
        }
        
        # Domain keywords
        self.domain_keywords = {
            PhilosophicalDomain.ETHICS: [
                "moral", "ethical", "right", "wrong", "good", "bad", "virtue", "duty",
                "justice", "fairness", "responsibility", "obligation", "value"
            ],
            PhilosophicalDomain.EPISTEMOLOGY: [
                "knowledge", "belief", "truth", "justification", "evidence", "certainty",
                "doubt", "skepticism", "perception", "reason", "intuition"
            ],
            PhilosophicalDomain.METAPHYSICS: [
                "reality", "existence", "being", "substance", "causation", "free will",
                "determinism", "mind", "body", "identity", "time", "space"
            ],
            PhilosophicalDomain.LOGIC: [
                "argument", "premise", "conclusion", "valid", "invalid", "sound",
                "logical", "reasoning", "inference", "deduction", "induction"
            ],
            PhilosophicalDomain.POLITICAL_PHILOSOPHY: [
                "government", "state", "power", "authority", "liberty", "equality",
                "democracy", "rights", "law", "justice", "society"
            ],
            PhilosophicalDomain.PHILOSOPHY_OF_MIND: [
                "consciousness", "mind", "mental", "brain", "cognition", "perception",
                "intentionality", "qualia", "dualism", "materialism"
            ]
        }

    def analyze_argument(self, argument_text: str, analysis_type: str = "comprehensive") -> ArgumentAnalysis:
        """Analyze a philosophical argument"""
        try:
            # Extract logical structure
            logical_structure = self._extract_logical_structure(argument_text)
            
            # Detect fallacies
            fallacies = self._detect_fallacies(argument_text)
            
            # Determine philosophical domain
            domain = self._identify_philosophical_domain(argument_text)
            
            # Assess argument strengths and weaknesses
            strengths, weaknesses = self._assess_argument_quality(logical_structure, fallacies)
            
            # Generate overall assessment
            overall_assessment = self._generate_overall_assessment(logical_structure, fallacies, strengths, weaknesses)
            
            # Generate improvement suggestions
            improvement_suggestions = self._generate_improvement_suggestions(fallacies, weaknesses)
            
            return ArgumentAnalysis(
                argument_text=argument_text,
                logical_structure=logical_structure,
                fallacies=fallacies,
                strengths=strengths,
                weaknesses=weaknesses,
                philosophical_domain=domain,
                overall_assessment=overall_assessment,
                improvement_suggestions=improvement_suggestions
            )
            
        except Exception as e:
            logger.error(f"Error analyzing argument: {e}")
            raise

    def _extract_logical_structure(self, argument_text: str) -> LogicalStructure:
        """Extract logical structure from argument text"""
        try:
            # Split into sentences
            sentences = self._split_into_sentences(argument_text)
            
            # Identify premises and conclusion
            premises = []
            conclusion = None
            
            for i, sentence in enumerate(sentences):
                if self._is_conclusion_indicator(sentence):
                    conclusion = ArgumentConclusion(
                        conclusion_id=f"conclusion_{i}",
                        text=sentence,
                        strength=0.8,  # Default strength
                        type="main_conclusion",
                        implications=[]
                    )
                elif self._is_premise_indicator(sentence):
                    premises.append(ArgumentPremise(
                        premise_id=f"premise_{i}",
                        text=sentence,
                        type="supporting_premise",
                        confidence=0.7,  # Default confidence
                        source=None,
                        assumptions=[]
                    ))
            
            # If no explicit conclusion found, use last sentence
            if not conclusion and sentences:
                conclusion = ArgumentConclusion(
                    conclusion_id="conclusion_final",
                    text=sentences[-1],
                    strength=0.6,
                    type="implicit_conclusion",
                    implications=[]
                )
            
            # If no premises found, use all sentences except conclusion
            if not premises and sentences:
                for i, sentence in enumerate(sentences[:-1]):
                    premises.append(ArgumentPremise(
                        premise_id=f"premise_{i}",
                        text=sentence,
                        type="implicit_premise",
                        confidence=0.5,
                        source=None,
                        assumptions=[]
                    ))
            
            # Determine argument type
            argument_type = self._determine_argument_type(premises, conclusion)
            
            # Assess validity and soundness
            validity = self._assess_validity(premises, conclusion, argument_type)
            soundness = self._assess_soundness(premises, conclusion, validity)
            
            # Calculate overall strength
            strength = self._calculate_argument_strength(premises, conclusion, validity, soundness)
            
            return LogicalStructure(
                premises=premises,
                conclusion=conclusion,
                logical_form=self._generate_logical_form(premises, conclusion),
                argument_type=argument_type,
                validity=validity,
                soundness=soundness,
                strength=strength
            )
            
        except Exception as e:
            logger.error(f"Error extracting logical structure: {e}")
            raise

    def _detect_fallacies(self, argument_text: str) -> List[FallacyDetection]:
        """Detect logical fallacies in the argument"""
        try:
            fallacies = []
            text_lower = argument_text.lower()
            
            for fallacy_type, patterns in self.fallacy_patterns.items():
                for pattern in patterns:
                    matches = re.finditer(pattern, text_lower)
                    for match in matches:
                        fallacies.append(FallacyDetection(
                            fallacy_type=fallacy_type,
                            description=self._get_fallacy_description(fallacy_type),
                            location=f"Position {match.start()}-{match.end()}",
                            severity=self._get_fallacy_severity(fallacy_type),
                            explanation=self._get_fallacy_explanation(fallacy_type),
                            correction_suggestion=self._get_correction_suggestion(fallacy_type)
                        ))
            
            return fallacies
            
        except Exception as e:
            logger.error(f"Error detecting fallacies: {e}")
            return []

    def _identify_philosophical_domain(self, argument_text: str) -> PhilosophicalDomain:
        """Identify the philosophical domain of the argument"""
        try:
            text_lower = argument_text.lower()
            domain_scores = {}
            
            for domain, keywords in self.domain_keywords.items():
                score = sum(1 for keyword in keywords if keyword in text_lower)
                domain_scores[domain] = score
            
            # Return domain with highest score, default to LOGIC
            if domain_scores:
                return max(domain_scores, key=domain_scores.get)
            else:
                return PhilosophicalDomain.LOGIC
                
        except Exception as e:
            logger.error(f"Error identifying philosophical domain: {e}")
            return PhilosophicalDomain.LOGIC

    def _assess_argument_quality(self, logical_structure: LogicalStructure, 
                               fallacies: List[FallacyDetection]) -> Tuple[List[str], List[str]]:
        """Assess argument strengths and weaknesses"""
        try:
            strengths = []
            weaknesses = []
            
            # Assess logical structure
            if logical_structure.validity:
                strengths.append("Logically valid argument structure")
            else:
                weaknesses.append("Logically invalid argument structure")
            
            if logical_structure.soundness:
                strengths.append("Sound argument with true premises")
            else:
                weaknesses.append("Unsound argument - premises may be false")
            
            # Assess premise quality
            if len(logical_structure.premises) >= 2:
                strengths.append("Multiple premises supporting conclusion")
            else:
                weaknesses.append("Insufficient premises to support conclusion")
            
            # Assess fallacy presence
            if not fallacies:
                strengths.append("No obvious logical fallacies detected")
            else:
                weaknesses.append(f"{len(fallacies)} logical fallacies detected")
            
            # Assess argument type
            if logical_structure.argument_type in [ArgumentType.DEDUCTIVE, ArgumentType.INDUCTIVE]:
                strengths.append(f"Clear {logical_structure.argument_type.value} reasoning")
            
            return strengths, weaknesses
            
        except Exception as e:
            logger.error(f"Error assessing argument quality: {e}")
            return [], []

    def _generate_overall_assessment(self, logical_structure: LogicalStructure, 
                                   fallacies: List[FallacyDetection], 
                                   strengths: List[str], weaknesses: List[str]) -> str:
        """Generate overall assessment of the argument"""
        try:
            assessment_parts = []
            
            # Overall quality
            if logical_structure.strength > 0.7:
                assessment_parts.append("This is a strong argument")
            elif logical_structure.strength > 0.4:
                assessment_parts.append("This is a moderately strong argument")
            else:
                assessment_parts.append("This is a weak argument")
            
            # Validity assessment
            if logical_structure.validity:
                assessment_parts.append("with a valid logical structure")
            else:
                assessment_parts.append("with logical flaws")
            
            # Fallacy assessment
            if fallacies:
                assessment_parts.append(f"that contains {len(fallacies)} logical fallacies")
            
            # Domain assessment
            assessment_parts.append(f"in the domain of {logical_structure.argument_type.value} reasoning")
            
            return ". ".join(assessment_parts) + "."
            
        except Exception as e:
            logger.error(f"Error generating overall assessment: {e}")
            return "Unable to assess argument quality."

    def _generate_improvement_suggestions(self, fallacies: List[FallacyDetection], 
                                        weaknesses: List[str]) -> List[str]:
        """Generate suggestions for improving the argument"""
        try:
            suggestions = []
            
            # Address fallacies
            for fallacy in fallacies:
                suggestions.append(fallacy.correction_suggestion)
            
            # Address weaknesses
            for weakness in weaknesses:
                if "invalid" in weakness.lower():
                    suggestions.append("Review the logical structure and ensure premises properly support the conclusion")
                elif "insufficient" in weakness.lower():
                    suggestions.append("Add more supporting premises to strengthen the argument")
                elif "fallacies" in weakness.lower():
                    suggestions.append("Remove logical fallacies and use sound reasoning")
            
            # General suggestions
            suggestions.extend([
                "Ensure all premises are clearly stated and supported",
                "Use precise language to avoid ambiguity",
                "Consider counterarguments and address them",
                "Provide evidence for factual claims"
            ])
            
            return list(set(suggestions))  # Remove duplicates
            
        except Exception as e:
            logger.error(f"Error generating improvement suggestions: {e}")
            return ["Review the argument structure and reasoning"]

    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Simple sentence splitting - in production would use more sophisticated NLP
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]

    def _is_conclusion_indicator(self, sentence: str) -> bool:
        """Check if sentence contains conclusion indicators"""
        sentence_lower = sentence.lower()
        return any(indicator in sentence_lower for indicator in self.conclusion_indicators)

    def _is_premise_indicator(self, sentence: str) -> bool:
        """Check if sentence contains premise indicators"""
        sentence_lower = sentence.lower()
        return any(indicator in sentence_lower for indicator in self.premise_indicators)

    def _determine_argument_type(self, premises: List[ArgumentPremise], 
                               conclusion: ArgumentConclusion) -> ArgumentType:
        """Determine the type of argument"""
        # Simplified determination - in production would use more sophisticated analysis
        if len(premises) == 1:
            return ArgumentType.DEDUCTIVE
        elif len(premises) > 1:
            return ArgumentType.INDUCTIVE
        else:
            return ArgumentType.DEDUCTIVE

    def _assess_validity(self, premises: List[ArgumentPremise], 
                        conclusion: ArgumentConclusion, 
                        argument_type: ArgumentType) -> bool:
        """Assess logical validity"""
        # Simplified validity assessment
        if argument_type == ArgumentType.DEDUCTIVE:
            return len(premises) > 0 and conclusion is not None
        else:
            return True  # Inductive arguments can be valid even with weak support

    def _assess_soundness(self, premises: List[ArgumentPremise], 
                         conclusion: ArgumentConclusion, 
                         validity: bool) -> bool:
        """Assess logical soundness"""
        # Simplified soundness assessment
        if not validity:
            return False
        
        # Check if premises seem reasonable (simplified heuristic)
        reasonable_premises = all(premise.confidence > 0.5 for premise in premises)
        return reasonable_premises

    def _calculate_argument_strength(self, premises: List[ArgumentPremise], 
                                   conclusion: ArgumentConclusion, 
                                   validity: bool, soundness: bool) -> float:
        """Calculate overall argument strength"""
        try:
            strength = 0.0
            
            # Base strength from validity and soundness
            if validity:
                strength += 0.4
            if soundness:
                strength += 0.3
            
            # Strength from premise quality
            if premises:
                avg_premise_confidence = sum(p.confidence for p in premises) / len(premises)
                strength += avg_premise_confidence * 0.2
            
            # Strength from conclusion quality
            if conclusion:
                strength += conclusion.strength * 0.1
            
            return min(strength, 1.0)
            
        except Exception as e:
            logger.error(f"Error calculating argument strength: {e}")
            return 0.0

    def _generate_logical_form(self, premises: List[ArgumentPremise], 
                             conclusion: ArgumentConclusion) -> str:
        """Generate logical form of the argument"""
        try:
            premise_texts = [f"P{i+1}: {p.text}" for i, p in enumerate(premises)]
            conclusion_text = f"C: {conclusion.text}" if conclusion else "C: [No conclusion found]"
            
            return "\n".join(premise_texts + [conclusion_text])
            
        except Exception as e:
            logger.error(f"Error generating logical form: {e}")
            return "Unable to generate logical form"

    def _get_fallacy_description(self, fallacy_type: FallacyType) -> str:
        """Get description of fallacy type"""
        descriptions = {
            FallacyType.AD_HOMINEM: "Attacking the person instead of the argument",
            FallacyType.STRAW_MAN: "Misrepresenting someone's argument to make it easier to attack",
            FallacyType.FALSE_DILEMMA: "Presenting only two options when more exist",
            FallacyType.SLIPPERY_SLOPE: "Claiming one event will lead to extreme consequences",
            FallacyType.APPEAL_TO_AUTHORITY: "Using authority as evidence without proper justification",
            FallacyType.APPEAL_TO_EMOTION: "Using emotional manipulation instead of logical reasoning",
            FallacyType.BEGGING_THE_QUESTION: "Assuming what you're trying to prove",
            FallacyType.HASTY_GENERALIZATION: "Making broad generalizations from limited evidence",
            FallacyType.POST_HOC: "Assuming causation from correlation",
            FallacyType.RED_HERRING: "Introducing irrelevant information to distract from the main issue"
        }
        return descriptions.get(fallacy_type, "Unknown fallacy type")

    def _get_fallacy_severity(self, fallacy_type: FallacyType) -> str:
        """Get severity of fallacy type"""
        severe_fallacies = [FallacyType.BEGGING_THE_QUESTION, FallacyType.FALSE_DILEMMA]
        moderate_fallacies = [FallacyType.AD_HOMINEM, FallacyType.STRAW_MAN, FallacyType.SLIPPERY_SLOPE]
        
        if fallacy_type in severe_fallacies:
            return "severe"
        elif fallacy_type in moderate_fallacies:
            return "moderate"
        else:
            return "mild"

    def _get_fallacy_explanation(self, fallacy_type: FallacyType) -> str:
        """Get explanation of why it's a fallacy"""
        explanations = {
            FallacyType.AD_HOMINEM: "This attacks the person making the argument rather than addressing the argument itself, which is irrelevant to the truth of the claim.",
            FallacyType.STRAW_MAN: "This misrepresents the opponent's position, making it easier to refute but failing to address the actual argument.",
            FallacyType.FALSE_DILEMMA: "This artificially limits options when other possibilities exist, creating a false choice.",
            FallacyType.SLIPPERY_SLOPE: "This assumes a chain of events without sufficient evidence that each step will actually occur.",
            FallacyType.APPEAL_TO_AUTHORITY: "Authority alone doesn't guarantee truth, especially when the authority isn't relevant to the specific claim.",
            FallacyType.APPEAL_TO_EMOTION: "Emotional responses don't provide logical support for claims and can cloud rational judgment.",
            FallacyType.BEGGING_THE_QUESTION: "This assumes the conclusion in the premises, making the argument circular and uninformative.",
            FallacyType.HASTY_GENERALIZATION: "This draws broad conclusions from insufficient or unrepresentative evidence.",
            FallacyType.POST_HOC: "Correlation doesn't imply causation; other factors may be responsible for the observed relationship.",
            FallacyType.RED_HERRING: "This introduces irrelevant information that distracts from the main issue being discussed."
        }
        return explanations.get(fallacy_type, "This is a logical fallacy that undermines the argument.")

    def _get_correction_suggestion(self, fallacy_type: FallacyType) -> str:
        """Get suggestion for correcting the fallacy"""
        suggestions = {
            FallacyType.AD_HOMINEM: "Focus on the argument itself rather than attacking the person making it.",
            FallacyType.STRAW_MAN: "Address the actual argument being made, not a distorted version of it.",
            FallacyType.FALSE_DILEMMA: "Consider other options and avoid artificially limiting choices.",
            FallacyType.SLIPPERY_SLOPE: "Provide evidence for each step in the chain of events you're predicting.",
            FallacyType.APPEAL_TO_AUTHORITY: "Use relevant expertise and provide specific evidence, not just authority claims.",
            FallacyType.APPEAL_TO_EMOTION: "Support your claims with logical reasoning and evidence rather than emotional appeals.",
            FallacyType.BEGGING_THE_QUESTION: "Provide independent evidence for your premises rather than assuming your conclusion.",
            FallacyType.HASTY_GENERALIZATION: "Gather more evidence and ensure your sample is representative before making broad claims.",
            FallacyType.POST_HOC: "Look for other possible causes and provide evidence for causal relationships.",
            FallacyType.RED_HERRING: "Stay focused on the main issue and avoid introducing irrelevant topics."
        }
        return suggestions.get(fallacy_type, "Review the reasoning and ensure it's logically sound.")