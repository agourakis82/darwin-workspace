"""
Ollama LLM Executor for Real Language Model Integration
"""

import asyncio
import logging
import time
import json
from typing import Dict, Any, List, Optional
import requests
import numpy as np

from .base_executor import BaseExecutor
from ..models import ExecutionResult

logger = logging.getLogger(__name__)


class OllamaLLMExecutor(BaseExecutor):
    """Execute real LLM tasks using Ollama local inference"""
    
    def __init__(self, model_name: str = "llama3.1:70b", base_url: str = "http://localhost:11434"):
        super().__init__("ollama_executor")
        self.model_name = model_name
        self.base_url = base_url
        self.client = requests.Session()
        self.client.timeout = 300  # 5 minutes timeout
        
        # Test connection on initialization
        self._test_connection()
    
    def _test_connection(self):
        """Test connection to Ollama server"""
        try:
            response = self.client.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                models = response.json().get("models", [])
                model_names = [model["name"] for model in models]
                
                if self.model_name not in model_names:
                    logger.warning(f"Model {self.model_name} not found. Available models: {model_names}")
                    # Try to use the first available model
                    if model_names:
                        self.model_name = model_names[0]
                        logger.info(f"Using available model: {self.model_name}")
                    else:
                        raise ConnectionError("No models available in Ollama")
                
                logger.info(f"✅ Connected to Ollama with model: {self.model_name}")
            else:
                raise ConnectionError(f"Ollama server returned status {response.status_code}")
                
        except Exception as e:
            logger.error(f"❌ Failed to connect to Ollama: {str(e)}")
            raise ConnectionError(f"Cannot connect to Ollama server at {self.base_url}")
    
    async def execute(self, task: Dict[str, Any], params: Dict[str, Any]) -> ExecutionResult:
        """
        Execute LLM task using Ollama.
        
        Args:
            task: Task definition with type and parameters
            params: Task parameters
            
        Returns:
            ExecutionResult with LLM response
        """
        start_time = time.time()
        
        try:
            # Validate inputs
            self.validate_inputs(params)
            
            task_type = task.get("type")
            
            if task_type == "text_generation":
                result = await self._text_generation(params)
            elif task_type == "hypothesis_generation":
                result = await self._hypothesis_generation(params)
            elif task_type == "experiment_design":
                result = await self._experiment_design(params)
            elif task_type == "data_analysis":
                result = await self._data_analysis(params)
            elif task_type == "literature_review":
                result = await self._literature_review(params)
            elif task_type == "code_generation":
                result = await self._code_generation(params)
            else:
                raise ValueError(f"Unsupported task type: {task_type}")
            
            execution_time = time.time() - start_time
            self._update_stats(execution_time)
            
            return ExecutionResult(
                experiment_id=task.get("id", f"ollama_{int(time.time())}"),
                success=True,
                results=result,
                metrics={
                    "model": self.model_name,
                    "tokens_generated": result.get("tokens_generated", 0),
                    "response_time": execution_time
                },
                duration_seconds=execution_time,
                cost=self.estimate_cost(task)
            )
            
        except Exception as e:
            logger.error(f"Ollama execution failed: {str(e)}")
            return ExecutionResult(
                experiment_id=task.get("id", f"ollama_{int(time.time())}"),
                success=False,
                error_message=str(e),
                duration_seconds=time.time() - start_time
            )
    
    async def _text_generation(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate text using Ollama"""
        prompt = params.get("prompt", "")
        max_tokens = params.get("max_tokens", 2048)
        temperature = params.get("temperature", 0.7)
        system_prompt = params.get("system_prompt", "")
        
        # Prepare messages
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        # Call Ollama API
        response = await self._call_ollama(
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature
        )
        
        return {
            "generated_text": response["content"],
            "tokens_generated": response.get("tokens_generated", 0),
            "model": self.model_name,
            "prompt": prompt,
            "system_prompt": system_prompt
        }
    
    async def _hypothesis_generation(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate scientific hypotheses using Ollama"""
        domain = params.get("domain", "general")
        context = params.get("context", "")
        num_hypotheses = params.get("num_hypotheses", 3)
        
        system_prompt = f"""You are a scientific hypothesis generator specializing in {domain}.
        Generate testable, falsifiable hypotheses based on the provided context.
        Each hypothesis should be:
        1. Specific and measurable
        2. Testable with experiments
        3. Grounded in existing scientific knowledge
        4. Novel but not implausible
        
        Format your response as JSON with the following structure:
        {{
            "hypotheses": [
                {{
                    "statement": "Clear hypothesis statement",
                    "type": "causal|correlational|mechanistic",
                    "testability": "high|medium|low",
                    "novelty": "high|medium|low",
                    "rationale": "Scientific reasoning"
                }}
            ]
        }}"""
        
        user_prompt = f"""Based on the following context in {domain}, generate {num_hypotheses} testable hypotheses:

Context: {context}

Please provide hypotheses that are scientifically sound and testable."""
        
        response = await self._call_ollama(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.8  # Higher creativity for hypothesis generation
        )
        
        # Parse JSON response
        try:
            hypotheses_data = json.loads(response["content"])
            return {
                "hypotheses": hypotheses_data.get("hypotheses", []),
                "domain": domain,
                "context": context,
                "model": self.model_name
            }
        except json.JSONDecodeError:
            # Fallback: extract hypotheses from text
            return {
                "hypotheses": [{"statement": response["content"], "type": "general"}],
                "domain": domain,
                "context": context,
                "model": self.model_name,
                "note": "Response was not in expected JSON format"
            }
    
    async def _experiment_design(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Design experiments using Ollama"""
        hypothesis = params.get("hypothesis", "")
        domain = params.get("domain", "general")
        constraints = params.get("constraints", {})
        
        system_prompt = f"""You are an experimental design expert in {domain}.
        Design rigorous experiments to test the given hypothesis.
        Consider:
        1. Appropriate experimental design (RCT, observational, etc.)
        2. Sample size calculations
        3. Control groups and randomization
        4. Measurement methods
        5. Statistical analysis plan
        6. Potential confounders and how to control them
        
        Format your response as JSON:
        {{
            "experiment_design": {{
                "type": "experimental_type",
                "sample_size": "calculated_size",
                "groups": ["control", "treatment"],
                "measurements": ["measurement1", "measurement2"],
                "statistical_analysis": "analysis_plan",
                "controls": ["confounder1", "confounder2"],
                "timeline": "experimental_timeline"
            }}
        }}"""
        
        user_prompt = f"""Design an experiment to test this hypothesis: {hypothesis}

Constraints: {json.dumps(constraints, indent=2)}

Provide a detailed experimental design."""
        
        response = await self._call_ollama(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.6
        )
        
        try:
            design_data = json.loads(response["content"])
            return {
                "experiment_design": design_data.get("experiment_design", {}),
                "hypothesis": hypothesis,
                "domain": domain,
                "constraints": constraints,
                "model": self.model_name
            }
        except json.JSONDecodeError:
            return {
                "experiment_design": {"description": response["content"]},
                "hypothesis": hypothesis,
                "domain": domain,
                "constraints": constraints,
                "model": self.model_name,
                "note": "Response was not in expected JSON format"
            }
    
    async def _data_analysis(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze data and provide insights using Ollama"""
        data_summary = params.get("data_summary", "")
        analysis_type = params.get("analysis_type", "exploratory")
        domain = params.get("domain", "general")
        
        system_prompt = f"""You are a data analysis expert in {domain}.
        Analyze the provided data and provide insights, patterns, and recommendations.
        Consider:
        1. Statistical significance of findings
        2. Effect sizes and practical significance
        3. Potential biases or limitations
        4. Alternative explanations
        5. Next steps for research
        
        Format your response as JSON:
        {{
            "analysis": {{
                "key_findings": ["finding1", "finding2"],
                "statistical_significance": "assessment",
                "effect_sizes": "assessment",
                "limitations": ["limitation1", "limitation2"],
                "recommendations": ["recommendation1", "recommendation2"]
            }}
        }}"""
        
        user_prompt = f"""Analyze the following data summary for {analysis_type} analysis:

{data_summary}

Provide detailed analysis and insights."""
        
        response = await self._call_ollama(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.5
        )
        
        try:
            analysis_data = json.loads(response["content"])
            return {
                "analysis": analysis_data.get("analysis", {}),
                "data_summary": data_summary,
                "analysis_type": analysis_type,
                "domain": domain,
                "model": self.model_name
            }
        except json.JSONDecodeError:
            return {
                "analysis": {"description": response["content"]},
                "data_summary": data_summary,
                "analysis_type": analysis_type,
                "domain": domain,
                "model": self.model_name,
                "note": "Response was not in expected JSON format"
            }
    
    async def _literature_review(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Perform literature review using Ollama"""
        topic = params.get("topic", "")
        domain = params.get("domain", "general")
        focus_areas = params.get("focus_areas", [])
        
        system_prompt = f"""You are a literature review expert in {domain}.
        Provide a comprehensive literature review on the given topic.
        Include:
        1. Key findings from major studies
        2. Gaps in current research
        3. Conflicting evidence
        4. Emerging trends
        5. Future research directions
        
        Format your response as JSON:
        {{
            "literature_review": {{
                "key_studies": ["study1", "study2"],
                "major_findings": ["finding1", "finding2"],
                "research_gaps": ["gap1", "gap2"],
                "conflicting_evidence": ["conflict1", "conflict2"],
                "future_directions": ["direction1", "direction2"]
            }}
        }}"""
        
        focus_text = f"Focus areas: {', '.join(focus_areas)}" if focus_areas else ""
        user_prompt = f"""Provide a literature review on: {topic}

{focus_text}

Include recent developments and research gaps."""
        
        response = await self._call_ollama(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.4
        )
        
        try:
            review_data = json.loads(response["content"])
            return {
                "literature_review": review_data.get("literature_review", {}),
                "topic": topic,
                "domain": domain,
                "focus_areas": focus_areas,
                "model": self.model_name
            }
        except json.JSONDecodeError:
            return {
                "literature_review": {"description": response["content"]},
                "topic": topic,
                "domain": domain,
                "focus_areas": focus_areas,
                "model": self.model_name,
                "note": "Response was not in expected JSON format"
            }
    
    async def _code_generation(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate code using Ollama"""
        task_description = params.get("task_description", "")
        language = params.get("language", "python")
        domain = params.get("domain", "general")
        
        system_prompt = f"""You are a code generation expert specializing in {language} for {domain}.
        Generate clean, well-documented, and efficient code.
        Include:
        1. Clear comments and docstrings
        2. Error handling
        3. Type hints (for Python)
        4. Example usage
        5. Testing considerations
        
        Format your response as JSON:
        {{
            "code": "generated_code_here",
            "explanation": "code_explanation",
            "usage_example": "example_usage",
            "dependencies": ["dependency1", "dependency2"]
        }}"""
        
        user_prompt = f"""Generate {language} code for: {task_description}

Make sure the code is production-ready and well-documented."""
        
        response = await self._call_ollama(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3  # Lower temperature for code generation
        )
        
        try:
            code_data = json.loads(response["content"])
            return {
                "code": code_data.get("code", ""),
                "explanation": code_data.get("explanation", ""),
                "usage_example": code_data.get("usage_example", ""),
                "dependencies": code_data.get("dependencies", []),
                "language": language,
                "domain": domain,
                "model": self.model_name
            }
        except json.JSONDecodeError:
            return {
                "code": response["content"],
                "language": language,
                "domain": domain,
                "model": self.model_name,
                "note": "Response was not in expected JSON format"
            }
    
    async def _call_ollama(self, messages: List[Dict[str, str]], 
                          max_tokens: int = 2048, 
                          temperature: float = 0.7) -> Dict[str, Any]:
        """Call Ollama API with proper error handling"""
        
        payload = {
            "model": self.model_name,
            "messages": messages,
            "stream": False,
            "options": {
                "num_predict": max_tokens,
                "temperature": temperature,
                "top_p": 0.9,
                "repeat_penalty": 1.1
            }
        }
        
        try:
            response = self.client.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=300
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "content": result["message"]["content"],
                    "tokens_generated": result.get("eval_count", 0),
                    "prompt_tokens": result.get("prompt_eval_count", 0)
                }
            else:
                raise Exception(f"Ollama API error: {response.status_code} - {response.text}")
                
        except requests.exceptions.Timeout:
            raise Exception("Ollama request timed out")
        except requests.exceptions.ConnectionError:
            raise Exception("Cannot connect to Ollama server")
        except Exception as e:
            raise Exception(f"Ollama API call failed: {str(e)}")
    
    def estimate_cost(self, task: Dict[str, Any]) -> float:
        """Estimate computational cost for Ollama tasks"""
        task_type = task.get("type", "text_generation")
        base_costs = {
            "text_generation": 2.0,
            "hypothesis_generation": 5.0,
            "experiment_design": 8.0,
            "data_analysis": 6.0,
            "literature_review": 10.0,
            "code_generation": 4.0
        }
        return base_costs.get(task_type, 5.0)
