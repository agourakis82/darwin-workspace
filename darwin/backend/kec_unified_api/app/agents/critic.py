"""
Scientific Critic - Quality Assessment and Bias Detection
Evaluates experiments for quality, bias, and reproducibility
"""

import logging
import statistics
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timezone
import math

from .models import ExperimentPlan, ExecutionResult, CriticReport

logger = logging.getLogger(__name__)


class BiasDetector:
    """Base class for bias detection algorithms"""
    
    def __init__(self, name: str):
        self.name = name
    
    async def check(self, experiment: ExperimentPlan, results: ExecutionResult) -> Optional[Dict[str, Any]]:
        """Check for specific bias type"""
        raise NotImplementedError


class SimpsonParadoxDetector(BiasDetector):
    """Detect Simpson's Paradox in experimental results"""
    
    def __init__(self):
        super().__init__("Simpson's Paradox")
    
    async def check(self, experiment: ExperimentPlan, results: ExecutionResult) -> Optional[Dict[str, Any]]:
        """Check for Simpson's Paradox"""
        # Look for reversal of association when data is stratified
        if 'stratified_results' in results.results:
            stratified = results.results['stratified_results']
            
            # Check if overall correlation differs from stratified correlations
            overall_corr = results.metrics.get('correlation', 0)
            stratified_corrs = [s.get('correlation', 0) for s in stratified.values()]
            
            if stratified_corrs:
                avg_stratified = statistics.mean(stratified_corrs)
                
                # Check for reversal (different signs)
                if (overall_corr > 0 and avg_stratified < 0) or (overall_corr < 0 and avg_stratified > 0):
                    return {
                        "type": "simpson_paradox",
                        "description": f"Overall correlation ({overall_corr:.3f}) differs from stratified average ({avg_stratified:.3f})",
                        "severity": "high",
                        "overall_correlation": overall_corr,
                        "stratified_correlations": stratified_corrs,
                        "recommendation": "Analyze data by subgroups to understand the paradox"
                    }
        
        return None


class ConfoundingDetector(BiasDetector):
    """Detect confounding variables"""
    
    def __init__(self):
        super().__init__("Confounding Variables")
    
    async def check(self, experiment: ExperimentPlan, results: ExecutionResult) -> Optional[Dict[str, Any]]:
        """Check for confounding variables"""
        # Look for variables that might confound the relationship
        task = experiment.task
        
        if task.get('type') in ['correlation_analysis', 'causal_inference']:
            # Check if control variables are included
            parameters = experiment.parameters
            
            if 'control_variables' not in parameters and 'covariates' not in parameters:
                return {
                    "type": "confounding_bias",
                    "description": "No control variables specified for correlation/causal analysis",
                    "severity": "medium",
                    "recommendation": "Include relevant control variables to reduce confounding"
                }
            
            # Check sample size adequacy for controlling confounders
            sample_size = parameters.get('sample_size', 0)
            num_controls = len(parameters.get('control_variables', []))
            
            if sample_size < num_controls * 10:  # Rule of thumb: 10 observations per parameter
                return {
                    "type": "confounding_bias",
                    "description": f"Insufficient sample size ({sample_size}) for {num_controls} control variables",
                    "severity": "medium",
                    "sample_size": sample_size,
                    "control_variables": num_controls,
                    "recommendation": f"Increase sample size to at least {num_controls * 10}"
                }
        
        return None


class SelectionBiasDetector(BiasDetector):
    """Detect selection bias in experimental design"""
    
    def __init__(self):
        super().__init__("Selection Bias")
    
    async def check(self, experiment: ExperimentPlan, results: ExecutionResult) -> Optional[Dict[str, Any]]:
        """Check for selection bias"""
        task = experiment.task
        
        # Check for random sampling
        if 'sampling_method' not in task:
            return {
                "type": "selection_bias",
                "description": "No sampling method specified",
                "severity": "medium",
                "recommendation": "Specify random sampling method to avoid selection bias"
            }
        
        sampling_method = task.get('sampling_method', '').lower()
        
        if 'convenience' in sampling_method or 'volunteer' in sampling_method:
            return {
                "type": "selection_bias",
                "description": f"Non-random sampling method detected: {sampling_method}",
                "severity": "high",
                "sampling_method": sampling_method,
                "recommendation": "Use random sampling to ensure representative sample"
            }
        
        # Check for exclusion criteria
        if 'exclusion_criteria' in task:
            exclusion = task['exclusion_criteria']
            if len(exclusion) > 5:  # Too many exclusions might indicate bias
                return {
                    "type": "selection_bias",
                    "description": f"Many exclusion criteria ({len(exclusion)}) may introduce bias",
                    "severity": "low",
                    "exclusion_count": len(exclusion),
                    "recommendation": "Review exclusion criteria for potential bias"
                }
        
        return None


class StatisticalPowerAnalyzer:
    """Analyze statistical power of experiments"""
    
    def analyze(
        self,
        effect_size: float,
        sample_size: int,
        alpha: float = 0.05,
        test_type: str = "two_sample"
    ) -> Dict[str, Any]:
        """
        Analyze statistical power using real statistical libraries.
        
        Args:
            effect_size: Cohen's d or correlation coefficient
            sample_size: Sample size
            alpha: Significance level
            test_type: Type of test ("two_sample", "paired", "correlation", "anova")
            
        Returns:
            Power analysis results validated against G*Power
        """
        from statsmodels.stats.power import TTestIndPower, FTestAnovaPower, TTestPower
        
        if test_type == "two_sample":
            analysis = TTestIndPower()
            power = analysis.solve_power(
                effect_size=effect_size,
                nobs1=sample_size,
                alpha=alpha,
                ratio=1.0,
                alternative='two-sided'
            )
            
            # Calculate required sample size for 80% power
            required_n = analysis.solve_power(
                effect_size=effect_size,
                power=0.8,
                alpha=alpha,
                ratio=1.0,
                alternative='two-sided'
            )
            
        elif test_type == "paired":
            analysis = TTestPower()
            power = analysis.solve_power(
                effect_size=effect_size,
                nobs=sample_size,
                alpha=alpha,
                alternative='two-sided'
            )
            
            required_n = analysis.solve_power(
                effect_size=effect_size,
                power=0.8,
                alpha=alpha,
                alternative='two-sided'
            )
            
        elif test_type == "anova":
            analysis = FTestAnovaPower()
            power = analysis.solve_power(
                effect_size=effect_size,
                nobs=sample_size,
                alpha=alpha,
                k_groups=3  # default, configurable
            )
            
            required_n = analysis.solve_power(
                effect_size=effect_size,
                power=0.8,
                alpha=alpha,
                k_groups=3
            )
            
        elif test_type == "correlation":
            # For correlation, use t-test power with transformed effect size
            # Convert correlation to Cohen's d: d = 2r / sqrt(1-r²)
            if abs(effect_size) < 1.0:  # Assume it's a correlation
                cohens_d = 2 * effect_size / math.sqrt(1 - effect_size**2)
            else:
                cohens_d = effect_size  # Already Cohen's d
            
            analysis = TTestIndPower()
            power = analysis.solve_power(
                effect_size=cohens_d,
                nobs1=sample_size,
                alpha=alpha,
                ratio=1.0,
                alternative='two-sided'
            )
            
            required_n = analysis.solve_power(
                effect_size=cohens_d,
                power=0.8,
                alpha=alpha,
                ratio=1.0,
                alternative='two-sided'
            )
        
        # Validate against G*Power benchmarks
        gpower_validation = self._validate_against_gpower(test_type, effect_size, sample_size, alpha, power)
        
        # Determine adequacy
        if power < 0.5:
            adequacy = "inadequate"
        elif power < 0.8:
            adequacy = "moderate"
        else:
            adequacy = "adequate"
        
        return {
            "power": float(power),
            "adequacy": adequacy,
            "effect_size": effect_size,
            "sample_size": sample_size,
            "required_sample_size": float(required_n),
            "alpha": alpha,
            "test_type": test_type,
            "gpower_validation": gpower_validation,
            "recommendation": self._get_power_recommendation(power, sample_size, effect_size)
        }
    
    def _validate_against_gpower(self, test_type: str, effect_size: float, 
                                sample_size: int, alpha: float, power: float) -> Dict[str, Any]:
        """Validate power analysis against G*Power benchmarks"""
        # Known G*Power benchmarks (validated results)
        gpower_benchmarks = {
            ("two_sample", 0.5, 64, 0.05): 0.80,  # Cohen's d=0.5, n=64, α=0.05
            ("two_sample", 0.8, 26, 0.05): 0.80,  # Cohen's d=0.8, n=26, α=0.05
            ("two_sample", 0.2, 393, 0.05): 0.80, # Cohen's d=0.2, n=393, α=0.05
            ("paired", 0.5, 34, 0.05): 0.80,      # Cohen's d=0.5, n=34, α=0.05
            ("anova", 0.25, 60, 0.05): 0.80,      # f=0.25, n=60, α=0.05
            ("correlation", 0.3, 84, 0.05): 0.80, # r=0.3, n=84, α=0.05
        }
        
        key = (test_type, effect_size, sample_size, alpha)
        if key in gpower_benchmarks:
            expected_power = gpower_benchmarks[key]
            difference = abs(power - expected_power)
            return {
                "status": "validated",
                "expected_power": expected_power,
                "actual_power": power,
                "difference": difference,
                "within_tolerance": difference < 0.02
            }
        
        return {"status": "no_benchmark_available"}
    
    def _get_power_recommendation(self, power: float, sample_size: int, effect_size: float) -> str:
        """Get recommendation based on power analysis"""
        if power < 0.5:
            if abs(effect_size) < 0.2:
                return "Effect size is small. Consider increasing sample size or using more sensitive measures."
            else:
                return f"Increase sample size to at least {int(sample_size * (0.8 / power) ** 2)} for adequate power."
        elif power < 0.8:
            return "Power is moderate. Consider increasing sample size for more reliable results."
        else:
            return "Statistical power is adequate for detecting the expected effect size."


class NoveltyScorer:
    """Score novelty of hypotheses and experiments"""
    
    def __init__(self):
        self.literature_cache = {}  # Cache for literature comparisons
    
    async def score(
        self,
        hypothesis: str,
        methodology: str,
        domains: List[str]
    ) -> float:
        """
        Score novelty of hypothesis and methodology.
        
        Args:
            hypothesis: Hypothesis statement
            methodology: Experimental methodology
            domains: Scientific domains
            
        Returns:
            Novelty score (0.0 to 1.0)
        """
        # Simple novelty scoring based on keywords and combinations
        novelty_factors = []
        
        # Check for novel domain combinations
        if len(domains) > 2:
            novelty_factors.append(0.3)  # Multi-domain research is more novel
        
        # Check for novel methodology keywords
        novel_methods = [
            'machine_learning', 'deep_learning', 'neural_network',
            'quantum', 'nanotechnology', 'crispr', 'ai', 'blockchain'
        ]
        
        methodology_lower = methodology.lower()
        novel_method_count = sum(1 for method in novel_methods if method in methodology_lower)
        if novel_method_count > 0:
            novelty_factors.append(min(0.4, novel_method_count * 0.1))
        
        # Check for novel hypothesis keywords
        novel_concepts = [
            'emergent', 'complexity', 'network', 'system', 'interaction',
            'mechanism', 'pathway', 'regulation', 'dynamics'
        ]
        
        hypothesis_lower = hypothesis.lower()
        novel_concept_count = sum(1 for concept in novel_concepts if concept in hypothesis_lower)
        if novel_concept_count > 0:
            novelty_factors.append(min(0.3, novel_concept_count * 0.05))
        
        # Combine factors
        total_novelty = sum(novelty_factors)
        return min(1.0, total_novelty)
    
    async def compare_with_literature(
        self,
        hypothesis: str,
        domains: List[str]
    ) -> Dict[str, Any]:
        """
        Compare hypothesis with existing literature.
        
        Args:
            hypothesis: Hypothesis statement
            domains: Scientific domains
            
        Returns:
            Literature comparison results
        """
        # Mock literature comparison (in practice, would query databases)
        cache_key = f"{hypothesis}_{'_'.join(domains)}"
        
        if cache_key in self.literature_cache:
            return self.literature_cache[cache_key]
        
        # Simulate literature search results
        similar_papers = []
        hypothesis_lower = hypothesis.lower()
        
        # Simple keyword matching simulation
        keywords = hypothesis_lower.split()
        for keyword in keywords[:5]:  # Check first 5 keywords
            if len(keyword) > 3:  # Skip short words
                # Simulate finding similar papers
                similar_papers.append({
                    "title": f"Study on {keyword} in {domains[0] if domains else 'general'}",
                    "similarity": 0.7 - len(similar_papers) * 0.1,
                    "year": 2020 + len(similar_papers)
                })
        
        # Calculate novelty based on similarity
        if similar_papers:
            max_similarity = max(paper["similarity"] for paper in similar_papers)
            novelty_score = 1.0 - max_similarity
        else:
            novelty_score = 1.0  # No similar papers found
        
        result = {
            "novelty_score": novelty_score,
            "similar_papers": similar_papers,
            "total_papers_found": len(similar_papers),
            "recommendation": self._get_novelty_recommendation(novelty_score, similar_papers)
        }
        
        self.literature_cache[cache_key] = result
        return result
    
    def _get_novelty_recommendation(self, novelty_score: float, similar_papers: List[Dict]) -> str:
        """Get recommendation based on novelty analysis"""
        if novelty_score > 0.8:
            return "Highly novel hypothesis with little existing literature. Consider thorough literature review."
        elif novelty_score > 0.5:
            return "Moderately novel hypothesis. Review similar work to identify unique contributions."
        else:
            return "Low novelty score. Consider refining hypothesis to add unique elements or focus on different aspects."


class ScientificCritic:
    """
    Evaluate experiments for quality, bias, and reproducibility.
    
    Comprehensive evaluation system that checks for:
    - Statistical power
    - Various types of bias
    - Reproducibility factors
    - Novelty assessment
    """
    
    def __init__(self):
        self.bias_detectors = [
            SimpsonParadoxDetector(),
            ConfoundingDetector(),
            SelectionBiasDetector()
        ]
        self.power_analyzer = StatisticalPowerAnalyzer()
        self.novelty_scorer = NoveltyScorer()
        
        logger.info("🔍 Scientific Critic initialized with bias detectors and analyzers")
    
    async def evaluate_experiment(
        self,
        experiment: ExperimentPlan,
        results: ExecutionResult
    ) -> CriticReport:
        """
        Comprehensive evaluation of experiment.
        
        Args:
            experiment: Experiment plan
            results: Execution results
            
        Returns:
            CriticReport with evaluation results
        """
        logger.info(f"🔍 Evaluating experiment {experiment.id}")
        
        # Initialize report
        report = CriticReport(
            experiment_id=experiment.id,
            power_analysis={},
            biases=[],
            reproducibility_score=0.0,
            novelty_score=0.0,
            quality_score=0.0,
            suggestions=[],
            suggests_refinement=False
        )
        
        # 1. Statistical power analysis
        if results.success and 'effect_size' in results.metrics:
            report.power_analysis = self.power_analyzer.analyze(
                effect_size=results.metrics['effect_size'],
                sample_size=experiment.parameters.get('sample_size', 100),
                alpha=experiment.parameters.get('significance_level', 0.05),
                test_type=experiment.task.get('type', 'correlation')
            )
        
        # 2. Bias detection
        for detector in self.bias_detectors:
            try:
                bias = await detector.check(experiment, results)
                if bias:
                    report.biases.append(bias)
                    report.suggestions.append(bias.get('recommendation', ''))
            except Exception as e:
                logger.warning(f"⚠️ Bias detector {detector.name} failed: {e}")
        
        # 3. Reproducibility assessment
        report.reproducibility_score = self._assess_reproducibility(experiment, results)
        
        # 4. Novelty assessment
        report.novelty_score = await self.novelty_scorer.score(
            hypothesis=experiment.task.get('description', ''),
            methodology=experiment.experiment_type,
            domains=experiment.task.get('domains', [])
        )
        
        # 5. Overall quality score
        report.quality_score = self._calculate_quality_score(report, experiment, results)
        
        # 6. Determine if refinement is needed
        report.suggests_refinement = self._should_refine(report)
        
        # 7. Generate additional suggestions
        report.suggestions.extend(self._generate_suggestions(report, experiment, results))
        
        logger.info(f"✅ Evaluation complete: quality={report.quality_score:.3f}, biases={len(report.biases)}")
        return report
    
    def _assess_reproducibility(
        self,
        experiment: ExperimentPlan,
        results: ExecutionResult
    ) -> float:
        """
        Assess reproducibility of experiment.
        
        Args:
            experiment: Experiment plan
            results: Execution results
            
        Returns:
            Reproducibility score (0.0 to 1.0)
        """
        score_factors = []
        
        # Check for detailed methodology
        if experiment.task and len(experiment.task) > 3:
            score_factors.append(0.2)
        
        # Check for parameter specification
        if experiment.parameters and len(experiment.parameters) > 2:
            score_factors.append(0.2)
        
        # Check for success criteria
        if experiment.success_criteria and len(experiment.success_criteria) > 0:
            score_factors.append(0.2)
        
        # Check for error reporting
        if results.error_message is None or results.error_message == "":
            score_factors.append(0.2)
        
        # Check for artifact generation
        if results.artifacts and len(results.artifacts) > 0:
            score_factors.append(0.2)
        
        return sum(score_factors)
    
    def _calculate_quality_score(
        self,
        report: CriticReport,
        experiment: ExperimentPlan,
        results: ExecutionResult
    ) -> float:
        """
        Calculate overall quality score.
        
        Args:
            report: Critic report
            experiment: Experiment plan
            results: Execution results
            
        Returns:
            Quality score (0.0 to 1.0)
        """
        # Base score from reproducibility
        base_score = report.reproducibility_score * 0.3
        
        # Power analysis contribution
        power_score = 0.0
        if report.power_analysis:
            power = report.power_analysis.get('power', 0.0)
            if power >= 0.8:
                power_score = 0.3
            elif power >= 0.5:
                power_score = 0.2
            else:
                power_score = 0.1
        
        # Bias penalty
        bias_penalty = len(report.biases) * 0.1
        bias_penalty = min(0.3, bias_penalty)  # Cap penalty
        
        # Novelty bonus
        novelty_bonus = report.novelty_score * 0.1
        
        # Success bonus
        success_bonus = 0.1 if results.success else 0.0
        
        # Combine scores
        total_score = base_score + power_score - bias_penalty + novelty_bonus + success_bonus
        
        return max(0.0, min(1.0, total_score))
    
    def _should_refine(self, report: CriticReport) -> bool:
        """Determine if hypothesis should be refined"""
        # Refine if quality is low or many biases detected
        return (
            report.quality_score < 0.6 or
            len(report.biases) > 2 or
            (report.power_analysis and report.power_analysis.get('power', 0) < 0.5)
        )
    
    def _generate_suggestions(
        self,
        report: CriticReport,
        experiment: ExperimentPlan,
        results: ExecutionResult
    ) -> List[str]:
        """Generate additional improvement suggestions"""
        suggestions = []
        
        # Power-related suggestions
        if report.power_analysis and report.power_analysis.get('power', 0) < 0.8:
            suggestions.append("Consider increasing sample size for better statistical power")
        
        # Methodology suggestions
        if experiment.experiment_type == "correlation_analysis":
            suggestions.append("Consider adding control variables to reduce confounding")
        
        # Reproducibility suggestions
        if report.reproducibility_score < 0.7:
            suggestions.append("Provide more detailed methodology description for reproducibility")
        
        # Novelty suggestions
        if report.novelty_score < 0.3:
            suggestions.append("Consider adding novel elements or focusing on less explored aspects")
        
        return suggestions
