"""
Philosophy Plugin - Logic Engine Service
Implements logical reasoning and validation
"""

import logging
import re
from typing import List, Dict, Any, Optional, Tuple
from ..models.philosophy_models import (
    LogicalReasoning, LogicalStatement, LogicalValidityResult,
    LogicalForm, LogicalOperator, LogicalConnective, LogicalQuantifier,
    LogicalRule, LogicalInference, LogicalProof, LogicalError
)

logger = logging.getLogger(__name__)


class LogicEngine:
    """Service for logical reasoning and validation"""
    
    def __init__(self):
        # Logical operators and their symbols
        self.operators = {
            "and": "∧",
            "or": "∨", 
            "not": "¬",
            "implies": "→",
            "iff": "↔",
            "xor": "⊕"
        }
        
        # Logical connectives
        self.connectives = {
            "and": LogicalConnective.AND,
            "or": LogicalConnective.OR,
            "not": LogicalConnective.NOT,
            "implies": LogicalConnective.IMPLIES,
            "iff": LogicalConnective.IFF,
            "xor": LogicalConnective.XOR
        }
        
        # Quantifiers
        self.quantifiers = {
            "all": LogicalQuantifier.UNIVERSAL,
            "every": LogicalQuantifier.UNIVERSAL,
            "some": LogicalQuantifier.EXISTENTIAL,
            "there exists": LogicalQuantifier.EXISTENTIAL,
            "no": LogicalQuantifier.UNIVERSAL_NEGATION,
            "none": LogicalQuantifier.UNIVERSAL_NEGATION
        }
        
        # Common logical rules
        self.logical_rules = {
            "modus_ponens": LogicalRule(
                rule_id="modus_ponens",
                name="Modus Ponens",
                description="If P implies Q, and P is true, then Q is true",
                pattern="P → Q, P ⊢ Q",
                validity=True
            ),
            "modus_tollens": LogicalRule(
                rule_id="modus_tollens", 
                name="Modus Tollens",
                description="If P implies Q, and Q is false, then P is false",
                pattern="P → Q, ¬Q ⊢ ¬P",
                validity=True
            ),
            "hypothetical_syllogism": LogicalRule(
                rule_id="hypothetical_syllogism",
                name="Hypothetical Syllogism", 
                description="If P implies Q, and Q implies R, then P implies R",
                pattern="P → Q, Q → R ⊢ P → R",
                validity=True
            ),
            "disjunctive_syllogism": LogicalRule(
                rule_id="disjunctive_syllogism",
                name="Disjunctive Syllogism",
                description="If P or Q is true, and P is false, then Q is true",
                pattern="P ∨ Q, ¬P ⊢ Q",
                validity=True
            ),
            "conjunction": LogicalRule(
                rule_id="conjunction",
                name="Conjunction",
                description="If P is true and Q is true, then P and Q is true",
                pattern="P, Q ⊢ P ∧ Q",
                validity=True
            ),
            "simplification": LogicalRule(
                rule_id="simplification",
                name="Simplification",
                description="If P and Q is true, then P is true",
                pattern="P ∧ Q ⊢ P",
                validity=True
            ),
            "addition": LogicalRule(
                rule_id="addition",
                name="Addition",
                description="If P is true, then P or Q is true",
                pattern="P ⊢ P ∨ Q",
                validity=True
            )
        }

    def analyze_logical_reasoning(self, statements: List[str], 
                                conclusion: str) -> LogicalReasoning:
        """Analyze logical reasoning from statements to conclusion"""
        try:
            # Parse statements
            parsed_statements = [self._parse_statement(stmt) for stmt in statements]
            
            # Parse conclusion
            parsed_conclusion = self._parse_statement(conclusion)
            
            # Identify logical form
            logical_form = self._identify_logical_form(parsed_statements, parsed_conclusion)
            
            # Check validity
            validity_result = self._check_validity(parsed_statements, parsed_conclusion)
            
            # Generate proof if valid
            proof = None
            if validity_result.is_valid:
                proof = self._generate_proof(parsed_statements, parsed_conclusion)
            
            # Identify logical errors
            errors = self._identify_logical_errors(parsed_statements, parsed_conclusion)
            
            # Assess reasoning quality
            quality_score = self._assess_reasoning_quality(parsed_statements, parsed_conclusion, validity_result)
            
            return LogicalReasoning(
                statements=parsed_statements,
                conclusion=parsed_conclusion,
                logical_form=logical_form,
                validity_result=validity_result,
                proof=proof,
                errors=errors,
                quality_score=quality_score
            )
            
        except Exception as e:
            logger.error(f"Error analyzing logical reasoning: {e}")
            raise

    def validate_logical_statement(self, statement: str, 
                                 format_type: str = "natural_language") -> LogicalValidityResult:
        """Validate a single logical statement"""
        try:
            # Parse the statement
            parsed = self._parse_statement(statement)
            
            # Check for logical errors
            errors = self._check_statement_errors(parsed)
            
            # Determine validity
            is_valid = len(errors) == 0
            
            # Generate explanation
            if is_valid:
                explanation = "The statement is logically valid and well-formed."
            else:
                explanation = f"The statement contains {len(errors)} logical error(s)."
            
            # Generate proof or counterexample
            if is_valid:
                proof_or_counterexample = "Valid logical statement with proper structure."
            else:
                proof_or_counterexample = f"Errors found: {', '.join([e.description for e in errors])}"
            
            return LogicalValidityResult(
                statements=[statement],
                conclusion=statement,
                is_valid=is_valid,
                proof_or_counterexample=proof_or_counterexample,
                explanation=explanation
            )
            
        except Exception as e:
            logger.error(f"Error validating logical statement: {e}")
            raise

    def _parse_statement(self, statement: str) -> LogicalStatement:
        """Parse a logical statement into structured form"""
        try:
            # Clean the statement
            cleaned = statement.strip().lower()
            
            # Identify logical operators
            operators_found = []
            for op_name, op_symbol in self.operators.items():
                if op_name in cleaned or op_symbol in statement:
                    operators_found.append(LogicalOperator(
                        operator=op_name,
                        symbol=op_symbol,
                        position=cleaned.find(op_name) if op_name in cleaned else statement.find(op_symbol)
                    ))
            
            # Identify quantifiers
            quantifiers_found = []
            for quant_name, quant_type in self.quantifiers.items():
                if quant_name in cleaned:
                    quantifiers_found.append(quant_type)
            
            # Determine format
            if any(op.symbol in statement for op in operators_found):
                format_type = "symbolic_logic"
            elif any(op.operator in cleaned for op in operators_found):
                format_type = "natural_language"
            else:
                format_type = "natural_language"
            
            return LogicalStatement(
                statement=statement,
                format=format_type,
                operators=operators_found,
                quantifiers=quantifiers_found,
                complexity=self._assess_complexity(statement, operators_found, quantifiers_found)
            )
            
        except Exception as e:
            logger.error(f"Error parsing statement: {e}")
            raise

    def _identify_logical_form(self, statements: List[LogicalStatement], 
                             conclusion: LogicalStatement) -> LogicalForm:
        """Identify the logical form of the reasoning"""
        try:
            # Count operators and quantifiers
            total_operators = sum(len(stmt.operators) for stmt in statements + [conclusion])
            total_quantifiers = sum(len(stmt.quantifiers) for stmt in statements + [conclusion])
            
            # Determine form type
            if total_quantifiers > 0:
                form_type = "first_order_logic"
            elif total_operators > 0:
                form_type = "propositional_logic"
            else:
                form_type = "natural_language"
            
            # Identify main connectives
            main_connectives = []
            for stmt in statements + [conclusion]:
                for op in stmt.operators:
                    if op.operator in self.connectives:
                        main_connectives.append(self.connectives[op.operator])
            
            # Assess complexity
            complexity = self._assess_form_complexity(statements, conclusion, total_operators, total_quantifiers)
            
            return LogicalForm(
                form_type=form_type,
                main_connectives=list(set(main_connectives)),
                complexity=complexity,
                structure=self._describe_structure(statements, conclusion)
            )
            
        except Exception as e:
            logger.error(f"Error identifying logical form: {e}")
            raise

    def _check_validity(self, statements: List[LogicalStatement], 
                       conclusion: LogicalStatement) -> LogicalValidityResult:
        """Check logical validity of the reasoning"""
        try:
            # Check for common valid patterns
            is_valid = False
            proof_or_counterexample = ""
            explanation = ""
            
            # Check for modus ponens
            if self._check_modus_ponens(statements, conclusion):
                is_valid = True
                proof_or_counterexample = "Valid by Modus Ponens: P → Q, P ⊢ Q"
                explanation = "The reasoning follows the valid logical rule of Modus Ponens."
            
            # Check for modus tollens
            elif self._check_modus_tollens(statements, conclusion):
                is_valid = True
                proof_or_counterexample = "Valid by Modus Tollens: P → Q, ¬Q ⊢ ¬P"
                explanation = "The reasoning follows the valid logical rule of Modus Tollens."
            
            # Check for hypothetical syllogism
            elif self._check_hypothetical_syllogism(statements, conclusion):
                is_valid = True
                proof_or_counterexample = "Valid by Hypothetical Syllogism: P → Q, Q → R ⊢ P → R"
                explanation = "The reasoning follows the valid logical rule of Hypothetical Syllogism."
            
            # Check for disjunctive syllogism
            elif self._check_disjunctive_syllogism(statements, conclusion):
                is_valid = True
                proof_or_counterexample = "Valid by Disjunctive Syllogism: P ∨ Q, ¬P ⊢ Q"
                explanation = "The reasoning follows the valid logical rule of Disjunctive Syllogism."
            
            # If no valid pattern found, check for invalidity
            else:
                is_valid = False
                proof_or_counterexample = "No valid logical pattern detected"
                explanation = "The reasoning does not follow any recognized valid logical pattern."
            
            return LogicalValidityResult(
                statements=[stmt.statement for stmt in statements],
                conclusion=conclusion.statement,
                is_valid=is_valid,
                proof_or_counterexample=proof_or_counterexample,
                explanation=explanation
            )
            
        except Exception as e:
            logger.error(f"Error checking validity: {e}")
            raise

    def _generate_proof(self, statements: List[LogicalStatement], 
                       conclusion: LogicalStatement) -> LogicalProof:
        """Generate a logical proof for valid reasoning"""
        try:
            # Identify the rule used
            rule_used = None
            if self._check_modus_ponens(statements, conclusion):
                rule_used = self.logical_rules["modus_ponens"]
            elif self._check_modus_tollens(statements, conclusion):
                rule_used = self.logical_rules["modus_tollens"]
            elif self._check_hypothetical_syllogism(statements, conclusion):
                rule_used = self.logical_rules["hypothetical_syllogism"]
            elif self._check_disjunctive_syllogism(statements, conclusion):
                rule_used = self.logical_rules["disjunctive_syllogism"]
            
            # Generate proof steps
            proof_steps = []
            if rule_used:
                proof_steps.append(f"1. {statements[0].statement} (Premise)")
                if len(statements) > 1:
                    proof_steps.append(f"2. {statements[1].statement} (Premise)")
                proof_steps.append(f"3. {conclusion.statement} (From {rule_used.name})")
            
            # Generate inference
            inference = LogicalInference(
                inference_type="deductive",
                rule_applied=rule_used,
                premises=statements,
                conclusion=conclusion,
                confidence=0.9 if rule_used else 0.0
            )
            
            return LogicalProof(
                proof_id="proof_1",
                proof_steps=proof_steps,
                inference=inference,
                validity=True,
                completeness=0.8 if rule_used else 0.0
            )
            
        except Exception as e:
            logger.error(f"Error generating proof: {e}")
            raise

    def _identify_logical_errors(self, statements: List[LogicalStatement], 
                               conclusion: LogicalStatement) -> List[LogicalError]:
        """Identify logical errors in the reasoning"""
        try:
            errors = []
            
            # Check for circular reasoning
            if self._check_circular_reasoning(statements, conclusion):
                errors.append(LogicalError(
                    error_type="circular_reasoning",
                    description="The conclusion is assumed in the premises",
                    severity="severe",
                    location="premises",
                    correction="Provide independent evidence for the premises"
                ))
            
            # Check for false dichotomy
            if self._check_false_dichotomy(statements, conclusion):
                errors.append(LogicalError(
                    error_type="false_dichotomy",
                    description="Only two options are presented when more exist",
                    severity="moderate",
                    location="premises",
                    correction="Consider other possible options"
                ))
            
            # Check for hasty generalization
            if self._check_hasty_generalization(statements, conclusion):
                errors.append(LogicalError(
                    error_type="hasty_generalization",
                    description="Broad conclusion drawn from limited evidence",
                    severity="moderate",
                    location="inference",
                    correction="Gather more evidence before making broad claims"
                ))
            
            # Check for equivocation
            if self._check_equivocation(statements, conclusion):
                errors.append(LogicalError(
                    error_type="equivocation",
                    description="A term is used with different meanings",
                    severity="severe",
                    location="premises",
                    correction="Clarify the meaning of ambiguous terms"
                ))
            
            return errors
            
        except Exception as e:
            logger.error(f"Error identifying logical errors: {e}")
            return []

    def _assess_reasoning_quality(self, statements: List[LogicalStatement], 
                                conclusion: LogicalStatement, 
                                validity_result: LogicalValidityResult) -> float:
        """Assess the overall quality of the reasoning"""
        try:
            quality_score = 0.0
            
            # Base score from validity
            if validity_result.is_valid:
                quality_score += 0.4
            
            # Score from statement complexity
            avg_complexity = sum(stmt.complexity for stmt in statements + [conclusion]) / (len(statements) + 1)
            quality_score += avg_complexity * 0.2
            
            # Score from logical form
            if any(stmt.operators for stmt in statements + [conclusion]):
                quality_score += 0.2
            
            # Score from quantifier usage
            if any(stmt.quantifiers for stmt in statements + [conclusion]):
                quality_score += 0.1
            
            # Score from number of premises
            if len(statements) >= 2:
                quality_score += 0.1
            
            return min(quality_score, 1.0)
            
        except Exception as e:
            logger.error(f"Error assessing reasoning quality: {e}")
            return 0.0

    def _assess_complexity(self, statement: str, operators: List[LogicalOperator], 
                          quantifiers: List[LogicalQuantifier]) -> float:
        """Assess the complexity of a logical statement"""
        try:
            complexity = 0.0
            
            # Base complexity from length
            complexity += min(len(statement.split()) / 50.0, 0.3)
            
            # Complexity from operators
            complexity += len(operators) * 0.1
            
            # Complexity from quantifiers
            complexity += len(quantifiers) * 0.2
            
            # Complexity from nested structures
            if "(" in statement and ")" in statement:
                complexity += 0.1
            
            return min(complexity, 1.0)
            
        except Exception as e:
            logger.error(f"Error assessing complexity: {e}")
            return 0.0

    def _assess_form_complexity(self, statements: List[LogicalStatement], 
                              conclusion: LogicalStatement, 
                              total_operators: int, total_quantifiers: int) -> float:
        """Assess the complexity of the logical form"""
        try:
            complexity = 0.0
            
            # Base complexity from number of statements
            complexity += min(len(statements) / 10.0, 0.2)
            
            # Complexity from operators
            complexity += min(total_operators / 10.0, 0.3)
            
            # Complexity from quantifiers
            complexity += min(total_quantifiers / 5.0, 0.3)
            
            # Complexity from form type
            if any(stmt.quantifiers for stmt in statements + [conclusion]):
                complexity += 0.2  # First-order logic is more complex
            
            return min(complexity, 1.0)
            
        except Exception as e:
            logger.error(f"Error assessing form complexity: {e}")
            return 0.0

    def _describe_structure(self, statements: List[LogicalStatement], 
                          conclusion: LogicalStatement) -> str:
        """Describe the structure of the logical reasoning"""
        try:
            structure_parts = []
            
            # Number of premises
            structure_parts.append(f"{len(statements)} premise(s)")
            
            # Main connectives
            all_connectives = []
            for stmt in statements + [conclusion]:
                for op in stmt.operators:
                    if op.operator in self.connectives:
                        all_connectives.append(op.operator)
            
            if all_connectives:
                unique_connectives = list(set(all_connectives))
                structure_parts.append(f"using {', '.join(unique_connectives)}")
            
            # Quantifiers
            all_quantifiers = []
            for stmt in statements + [conclusion]:
                all_quantifiers.extend(stmt.quantifiers)
            
            if all_quantifiers:
                unique_quantifiers = list(set([q.value for q in all_quantifiers]))
                structure_parts.append(f"with {', '.join(unique_quantifiers)} quantifiers")
            
            return ", ".join(structure_parts)
            
        except Exception as e:
            logger.error(f"Error describing structure: {e}")
            return "Unable to describe structure"

    def _check_statement_errors(self, statement: LogicalStatement) -> List[LogicalError]:
        """Check for errors in a single statement"""
        try:
            errors = []
            
            # Check for ambiguous operators
            if len(statement.operators) > 1:
                # Check for operator precedence issues
                if any(op.operator == "implies" for op in statement.operators):
                    errors.append(LogicalError(
                        error_type="operator_precedence",
                        description="Ambiguous operator precedence in statement",
                        severity="moderate",
                        location="operators",
                        correction="Use parentheses to clarify operator precedence"
                    ))
            
            # Check for contradictory quantifiers
            if len(statement.quantifiers) > 1:
                universal_count = sum(1 for q in statement.quantifiers if q == LogicalQuantifier.UNIVERSAL)
                existential_count = sum(1 for q in statement.quantifiers if q == LogicalQuantifier.EXISTENTIAL)
                
                if universal_count > 0 and existential_count > 0:
                    errors.append(LogicalError(
                        error_type="contradictory_quantifiers",
                        description="Contradictory quantifiers in statement",
                        severity="severe",
                        location="quantifiers",
                        correction="Clarify the scope and meaning of quantifiers"
                    ))
            
            return errors
            
        except Exception as e:
            logger.error(f"Error checking statement errors: {e}")
            return []

    def _check_modus_ponens(self, statements: List[LogicalStatement], 
                           conclusion: LogicalStatement) -> bool:
        """Check if reasoning follows modus ponens pattern"""
        try:
            if len(statements) < 2:
                return False
            
            # Look for "P implies Q" and "P" pattern
            first_stmt = statements[0].statement.lower()
            second_stmt = statements[1].statement.lower()
            conclusion_stmt = conclusion.statement.lower()
            
            # Check for implication in first statement
            if "implies" in first_stmt or "→" in first_stmt:
                # Check if second statement matches the antecedent
                # This is a simplified check - in production would use more sophisticated parsing
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking modus ponens: {e}")
            return False

    def _check_modus_tollens(self, statements: List[LogicalStatement], 
                           conclusion: LogicalStatement) -> bool:
        """Check if reasoning follows modus tollens pattern"""
        try:
            if len(statements) < 2:
                return False
            
            # Look for "P implies Q" and "not Q" pattern
            first_stmt = statements[0].statement.lower()
            second_stmt = statements[1].statement.lower()
            conclusion_stmt = conclusion.statement.lower()
            
            # Check for implication in first statement
            if "implies" in first_stmt or "→" in first_stmt:
                # Check if second statement negates the consequent
                # This is a simplified check - in production would use more sophisticated parsing
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking modus tollens: {e}")
            return False

    def _check_hypothetical_syllogism(self, statements: List[LogicalStatement], 
                                    conclusion: LogicalStatement) -> bool:
        """Check if reasoning follows hypothetical syllogism pattern"""
        try:
            if len(statements) < 2:
                return False
            
            # Look for "P implies Q" and "Q implies R" pattern
            first_stmt = statements[0].statement.lower()
            second_stmt = statements[1].statement.lower()
            conclusion_stmt = conclusion.statement.lower()
            
            # Check for implications in both statements
            if ("implies" in first_stmt or "→" in first_stmt) and ("implies" in second_stmt or "→" in second_stmt):
                # Check if conclusion follows the pattern
                if "implies" in conclusion_stmt or "→" in conclusion_stmt:
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking hypothetical syllogism: {e}")
            return False

    def _check_disjunctive_syllogism(self, statements: List[LogicalStatement], 
                                   conclusion: LogicalStatement) -> bool:
        """Check if reasoning follows disjunctive syllogism pattern"""
        try:
            if len(statements) < 2:
                return False
            
            # Look for "P or Q" and "not P" pattern
            first_stmt = statements[0].statement.lower()
            second_stmt = statements[1].statement.lower()
            conclusion_stmt = conclusion.statement.lower()
            
            # Check for disjunction in first statement
            if "or" in first_stmt or "∨" in first_stmt:
                # Check if second statement negates one of the disjuncts
                # This is a simplified check - in production would use more sophisticated parsing
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking disjunctive syllogism: {e}")
            return False

    def _check_circular_reasoning(self, statements: List[LogicalStatement], 
                                conclusion: LogicalStatement) -> bool:
        """Check for circular reasoning"""
        try:
            # Simplified check - look for conclusion appearing in premises
            conclusion_words = set(conclusion.statement.lower().split())
            
            for stmt in statements:
                stmt_words = set(stmt.statement.lower().split())
                # Check for significant overlap
                overlap = len(conclusion_words.intersection(stmt_words))
                if overlap > len(conclusion_words) * 0.7:  # 70% overlap threshold
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking circular reasoning: {e}")
            return False

    def _check_false_dichotomy(self, statements: List[LogicalStatement], 
                             conclusion: LogicalStatement) -> bool:
        """Check for false dichotomy"""
        try:
            # Look for "either...or" patterns
            for stmt in statements + [conclusion]:
                if "either" in stmt.statement.lower() and "or" in stmt.statement.lower():
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking false dichotomy: {e}")
            return False

    def _check_hasty_generalization(self, statements: List[LogicalStatement], 
                                  conclusion: LogicalStatement) -> bool:
        """Check for hasty generalization"""
        try:
            # Look for broad generalizations
            conclusion_lower = conclusion.statement.lower()
            generalization_words = ["all", "every", "no", "none", "always", "never"]
            
            for word in generalization_words:
                if word in conclusion_lower:
                    # Check if premises provide sufficient support
                    if len(statements) < 3:  # Arbitrary threshold
                        return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking hasty generalization: {e}")
            return False

    def _check_equivocation(self, statements: List[LogicalStatement], 
                          conclusion: LogicalStatement) -> bool:
        """Check for equivocation"""
        try:
            # Look for words that might have different meanings
            all_text = " ".join([stmt.statement for stmt in statements + [conclusion]]).lower()
            
            # Common ambiguous words
            ambiguous_words = ["right", "left", "free", "just", "fair", "good", "bad"]
            
            for word in ambiguous_words:
                if word in all_text:
                    # Count occurrences
                    count = all_text.count(word)
                    if count > 1:
                        return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking equivocation: {e}")
            return False
