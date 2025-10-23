"""
CALM Reflective Loop
Corrective Adaptation with Lightweight Modification
"""

import logging
import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone

from .models import CALMOutput, ErrorAnalysis, CorrectionType, CorrectionRecord

logger = logging.getLogger(__name__)


class SelfEvaluator:
    """Self-evaluation component for CALM"""
    
    def __init__(self):
        self.evaluation_history = []
        self.evaluation_rules = self._initialize_evaluation_rules()
    
    async def evaluate(self, query: str, output: str) -> Dict[str, Any]:
        """
        Evaluate model output for quality and consistency.
        
        Args:
            query: Input query
            output: Model output
            
        Returns:
            Evaluation results with confidence and issues
        """
        try:
            evaluation = {
                "confidence": 0.5,  # Base confidence
                "consistency_score": 0.0,
                "completeness_score": 0.0,
                "accuracy_score": 0.0,
                "issues": [],
                "suggestions": []
            }
            
            # Check consistency
            evaluation["consistency_score"] = self._check_consistency(output)
            
            # Check completeness
            evaluation["completeness_score"] = self._check_completeness(query, output)
            
            # Check accuracy (simplified)
            evaluation["accuracy_score"] = self._check_accuracy(output)
            
            # Calculate overall confidence
            evaluation["confidence"] = (
                evaluation["consistency_score"] * 0.4 +
                evaluation["completeness_score"] * 0.3 +
                evaluation["accuracy_score"] * 0.3
            )
            
            # Identify issues
            evaluation["issues"] = self._identify_issues(output)
            
            # Generate suggestions
            evaluation["suggestions"] = self._generate_suggestions(evaluation)
            
            # Record evaluation
            self.evaluation_history.append({
                "query": query,
                "output": output,
                "evaluation": evaluation,
                "timestamp": datetime.now(timezone.utc)
            })
            
            return evaluation
            
        except Exception as e:
            logger.error(f"❌ Self-evaluation failed: {e}")
            return {
                "confidence": 0.3,
                "consistency_score": 0.0,
                "completeness_score": 0.0,
                "accuracy_score": 0.0,
                "issues": ["evaluation_failed"],
                "suggestions": ["retry_evaluation"]
            }
    
    def identify_error(self, output: str, evaluation: Dict[str, Any]) -> ErrorAnalysis:
        """Identify specific errors in output"""
        try:
            issues = evaluation.get("issues", [])
            
            if not issues:
                return ErrorAnalysis(
                    error_type=CorrectionType.CONSISTENCY,
                    error_description="No specific errors identified",
                    input_context="",
                    model_output=output,
                    confidence=0.0,
                    correction_strategy="no_correction_needed"
                )
            
            # Determine primary error type
            primary_issue = issues[0]
            
            if "inconsistent" in primary_issue:
                error_type = CorrectionType.CONSISTENCY
                correction_strategy = "improve_consistency"
            elif "incomplete" in primary_issue:
                error_type = CorrectionType.LOGICAL
                correction_strategy = "add_missing_information"
            elif "inaccurate" in primary_issue:
                error_type = CorrectionType.FACTUAL
                correction_strategy = "correct_factual_errors"
            else:
                error_type = CorrectionType.CONSISTENCY
                correction_strategy = "general_improvement"
            
            return ErrorAnalysis(
                error_type=error_type,
                error_description=primary_issue,
                input_context="",
                model_output=output,
                confidence=evaluation.get("confidence", 0.5),
                correction_strategy=correction_strategy
            )
            
        except Exception as e:
            logger.error(f"❌ Error identification failed: {e}")
            return ErrorAnalysis(
                error_type=CorrectionType.CONSISTENCY,
                error_description="Error identification failed",
                input_context="",
                model_output=output,
                confidence=0.0,
                correction_strategy="retry_analysis"
            )
    
    def _initialize_evaluation_rules(self) -> Dict[str, List[str]]:
        """Initialize evaluation rules"""
        return {
            "consistency_indicators": [
                "contradicts", "inconsistent", "conflicting", "opposite"
            ],
            "completeness_indicators": [
                "incomplete", "missing", "unclear", "vague"
            ],
            "accuracy_indicators": [
                "incorrect", "wrong", "false", "inaccurate"
            ]
        }
    
    def _check_consistency(self, output: str) -> float:
        """Check output consistency"""
        output_lower = output.lower()
        
        # Check for contradictory statements
        contradictions = 0
        for indicator in self.evaluation_rules["consistency_indicators"]:
            if indicator in output_lower:
                contradictions += 1
        
        # Check for logical consistency
        if "yes" in output_lower and "no" in output_lower:
            contradictions += 1
        
        # Calculate consistency score
        consistency_score = max(0.0, 1.0 - (contradictions * 0.3))
        return consistency_score
    
    def _check_completeness(self, query: str, output: str) -> float:
        """Check output completeness"""
        query_words = set(query.lower().split())
        output_words = set(output.lower().split())
        
        # Check if output addresses query terms
        addressed_terms = len(query_words.intersection(output_words))
        completeness_score = addressed_terms / max(len(query_words), 1)
        
        # Check for completeness indicators
        output_lower = output.lower()
        for indicator in self.evaluation_rules["completeness_indicators"]:
            if indicator in output_lower:
                completeness_score *= 0.7
        
        return min(1.0, completeness_score)
    
    def _check_accuracy(self, output: str) -> float:
        """Check output accuracy (simplified)"""
        output_lower = output.lower()
        
        # Check for accuracy indicators
        accuracy_issues = 0
        for indicator in self.evaluation_rules["accuracy_indicators"]:
            if indicator in output_lower:
                accuracy_issues += 1
        
        # Check for obviously wrong statements
        if "2 + 2 = 5" in output_lower:
            accuracy_issues += 1
        
        accuracy_score = max(0.0, 1.0 - (accuracy_issues * 0.4))
        return accuracy_score
    
    def _identify_issues(self, output: str) -> List[str]:
        """Identify specific issues in output"""
        issues = []
        output_lower = output.lower()
        
        # Check for consistency issues
        for indicator in self.evaluation_rules["consistency_indicators"]:
            if indicator in output_lower:
                issues.append(f"inconsistent: {indicator}")
        
        # Check for completeness issues
        for indicator in self.evaluation_rules["completeness_indicators"]:
            if indicator in output_lower:
                issues.append(f"incomplete: {indicator}")
        
        # Check for accuracy issues
        for indicator in self.evaluation_rules["accuracy_indicators"]:
            if indicator in output_lower:
                issues.append(f"inaccurate: {indicator}")
        
        return issues
    
    def _generate_suggestions(self, evaluation: Dict[str, Any]) -> List[str]:
        """Generate improvement suggestions"""
        suggestions = []
        
        if evaluation["consistency_score"] < 0.7:
            suggestions.append("Improve logical consistency")
        
        if evaluation["completeness_score"] < 0.7:
            suggestions.append("Provide more complete information")
        
        if evaluation["accuracy_score"] < 0.7:
            suggestions.append("Verify factual accuracy")
        
        if evaluation["confidence"] < 0.6:
            suggestions.append("Overall improvement needed")
        
        return suggestions


class LoRAAdapter:
    """LoRA adapter for lightweight model modification"""
    
    def __init__(self, base_model: Any, rank: int = 8):
        self.base_model = base_model
        self.rank = rank
        self.adapters = {}
        self.update_history = []
        
        logger.info(f"🔧 LoRA adapter initialized with rank: {rank}")
    
    async def update_online(self, training_example: Dict[str, Any]):
        """
        Update adapter with single example (online learning).
        
        Args:
            training_example: Training example with input, output_wrong, output_correct
        """
        try:
            # Simulate LoRA update
            adapter_id = f"adapter_{len(self.adapters)}_{datetime.now().timestamp()}"
            
            # Create adapter update
            adapter_update = {
                "id": adapter_id,
                "input": training_example["input"],
                "output_wrong": training_example["output_wrong"],
                "output_correct": training_example["output_correct"],
                "error_type": training_example["error_type"],
                "rank": self.rank,
                "updated_at": datetime.now(timezone.utc)
            }
            
            self.adapters[adapter_id] = adapter_update
            
            # Record update
            self.update_history.append({
                "adapter_id": adapter_id,
                "error_type": training_example["error_type"],
                "timestamp": datetime.now(timezone.utc)
            })
            
            logger.info(f"🔧 LoRA adapter updated: {adapter_id}")
            
        except Exception as e:
            logger.error(f"❌ LoRA update failed: {e}")
    
    def get_adapter_stats(self) -> Dict[str, Any]:
        """Get adapter statistics"""
        return {
            "total_adapters": len(self.adapters),
            "rank": self.rank,
            "update_history": len(self.update_history),
            "error_types": list(set(update["error_type"] for update in self.update_history))
        }


class CALMReflectiveLoop:
    """
    Corrective Adaptation with Lightweight Modification.
    
    Self-improvement loop:
    1. Generate output
    2. Self-evaluate
    3. Identify errors
    4. Apply lightweight correction (LoRA adapter)
    
    Enables continuous improvement without catastrophic forgetting.
    """
    
    def __init__(
        self,
        base_model: Optional[Any] = None,
        evaluator: Optional[SelfEvaluator] = None,
        adapter_rank: int = 8
    ):
        """
        Initialize CALM reflective loop.
        
        Args:
            base_model: Base model for generation
            evaluator: Self-evaluation component
            adapter_rank: LoRA adapter rank
        """
        self.model = base_model
        self.evaluator = evaluator or SelfEvaluator()
        self.adapter = LoRAAdapter(base_model, adapter_rank)
        self.correction_history = []
        
        logger.info(f"🔄 CALM Reflective Loop initialized with adapter rank: {adapter_rank}")
    
    async def generate_with_correction(
        self,
        query: str,
        max_correction_rounds: int = 3
    ) -> CALMOutput:
        """
        Generate output with self-correction loop.
        
        Workflow:
        1. Generate initial output
        2. Self-evaluate
        3. If confidence < threshold, correct and regenerate
        4. Repeat up to max_correction_rounds
        
        Args:
            query: Input query
            max_correction_rounds: Maximum correction rounds
            
        Returns:
            CALMOutput with final result
        """
        try:
            logger.info(f"🔄 CALM correction loop started for query: {query[:100]}...")
            
            round_num = 0
            current_output = None
            evaluation_scores = {}
            
            while round_num < max_correction_rounds:
                # Generate output
                if round_num == 0:
                    output = await self._generate_output(query)
                else:
                    # Use corrected prompt
                    corrected_query = self._create_corrected_query(query, current_output, round_num)
                    output = await self._generate_output(corrected_query)
                
                # Self-evaluate
                evaluation = await self.evaluator.evaluate(query, output)
                evaluation_scores[f"round_{round_num}"] = evaluation
                
                # Check if correction needed
                if evaluation["confidence"] > 0.9:
                    # Good enough, return
                    logger.info(f"✅ CALM correction completed: confidence {evaluation['confidence']:.3f}")
                    return CALMOutput(
                        content=output,
                        confidence=evaluation["confidence"],
                        corrections_applied=round_num,
                        evaluation_scores=evaluation_scores,
                        correction_history=self.correction_history[-round_num:] if round_num > 0 else []
                    )
                
                # Correction needed
                if round_num < max_correction_rounds - 1:
                    # Identify error
                    error_analysis = self.evaluator.identify_error(output, evaluation)
                    
                    # Apply lightweight correction
                    await self._apply_correction(error_analysis, query, output)
                
                round_num += 1
                current_output = output
            
            # Max rounds reached, return best effort
            final_evaluation = evaluation_scores.get(f"round_{round_num-1}", {})
            logger.warning(f"⚠️ CALM max correction rounds reached: {max_correction_rounds}")
            
            return CALMOutput(
                content=current_output or "CALM correction failed",
                confidence=final_evaluation.get("confidence", 0.3),
                corrections_applied=round_num,
                evaluation_scores=evaluation_scores,
                correction_history=self.correction_history[-round_num:] if round_num > 0 else [],
                warning="Max correction rounds reached"
            )
            
        except Exception as e:
            logger.error(f"❌ CALM correction loop failed: {e}")
            return CALMOutput(
                content="CALM correction failed",
                confidence=0.0,
                corrections_applied=0,
                evaluation_scores={},
                correction_history=[],
                warning=f"CALM error: {str(e)}"
            )
    
    async def _generate_output(self, query: str) -> str:
        """Generate output from model"""
        try:
            if self.model and hasattr(self.model, 'generate'):
                # Use actual model
                return await self.model.generate(query)
            else:
                # Mock generation
                await asyncio.sleep(0.1)  # Simulate generation time
                return f"Generated response for: {query[:100]}..."
                
        except Exception as e:
            logger.error(f"❌ Output generation failed: {e}")
            return f"Generation failed: {str(e)}"
    
    def _create_corrected_query(self, original_query: str, previous_output: str, round_num: int) -> str:
        """Create corrected query for next round"""
        correction_prompt = f"""
        Previous attempt (round {round_num}):
        Query: {original_query}
        Output: {previous_output}
        
        Please provide an improved response that addresses any issues in the previous output.
        Focus on: consistency, completeness, and accuracy.
        """
        return correction_prompt
    
    async def _apply_correction(self, error: ErrorAnalysis, query: str, output: str):
        """
        Apply lightweight correction using LoRA adapter.
        
        Steps:
        1. Create correction training example
        2. Update LoRA adapter (not base model)
        3. Log correction for analysis
        """
        try:
            # Create training example from error
            training_example = {
                "input": query,
                "output_wrong": output,
                "output_correct": self._generate_corrected_output(output, error),
                "error_type": error.error_type
            }
            
            # Update adapter with single example (online learning)
            await self.adapter.update_online(training_example)
            
            # Log correction
            correction_record = CorrectionRecord(
                timestamp=datetime.now(timezone.utc),
                error_type=error.error_type,
                correction_applied=training_example,
                improvement_score=0.7  # Mock improvement score
            )
            
            self.correction_history.append(correction_record)
            
            logger.info(f"🔧 Applied correction: {error.error_type}")
            
        except Exception as e:
            logger.error(f"❌ Correction application failed: {e}")
    
    def _generate_corrected_output(self, original_output: str, error: ErrorAnalysis) -> str:
        """Generate corrected output based on error analysis"""
        # Simple correction strategies
        if error.error_type == CorrectionType.CONSISTENCY:
            return f"Corrected for consistency: {original_output}"
        elif error.error_type == CorrectionType.COMPLETENESS:
            return f"Enhanced for completeness: {original_output}"
        elif error.error_type == CorrectionType.FACTUAL:
            return f"Corrected for accuracy: {original_output}"
        else:
            return f"Improved: {original_output}"
    
    def get_correction_stats(self) -> Dict[str, Any]:
        """Get CALM correction statistics"""
        if not self.correction_history:
            return {"total_corrections": 0}
        
        # Count by error type
        error_types = {}
        for correction in self.correction_history:
            error_type = correction.error_type
            error_types[error_type] = error_types.get(error_type, 0) + 1
        
        # Calculate average improvement
        avg_improvement = sum(c.improvement_score for c in self.correction_history) / len(self.correction_history)
        
        return {
            "total_corrections": len(self.correction_history),
            "error_types": error_types,
            "average_improvement": avg_improvement,
            "adapter_stats": self.adapter.get_adapter_stats(),
            "evaluation_history": len(self.evaluator.evaluation_history)
        }
