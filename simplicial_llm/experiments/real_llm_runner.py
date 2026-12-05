"""
Real LLM Experiment Runner
==========================

Infrastructure for running real LLM experiments with cost tracking,
result logging, and comprehensive metrics.

This module orchestrates Week 4 experiments:
- MultiHopQA: Multi-hop question answering
- Code Generation: Requirement consistency checking
- Planning: Circular dependency detection
"""

import asyncio
import json
import time
import logging
from dataclasses import dataclass, asdict, field
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import statistics

from ..core.belief import Belief
from ..core.complex_optimized import OptimizedSimplicialComplex
from ..agents.base import MultiAgentOrchestrator
from ..integration.liara_client import LiaraAgent

logger = logging.getLogger(__name__)


@dataclass
class ExperimentResult:
    """Results from a single experiment run"""
    experiment_id: str
    task_name: str
    timestamp: str
    n_agents: int
    model: str
    
    # Beliefs and inconsistencies
    total_beliefs: int
    detected_inconsistencies: List[Dict[str, Any]]
    
    # Performance metrics
    runtime_ms: float
    api_calls: int
    total_tokens: int
    total_cost_usd: float
    
    # Detection metrics (if ground truth available)
    true_inconsistencies: Optional[int] = None
    false_positives: Optional[int] = None
    false_negatives: Optional[int] = None
    precision: Optional[float] = None
    recall: Optional[float] = None
    f1_score: Optional[float] = None
    
    # Additional metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)
    
    def compute_metrics(self):
        """Compute precision, recall, F1 if ground truth is available"""
        if self.true_inconsistencies is None:
            return
        
        detected = len(self.detected_inconsistencies)
        true_pos = detected - (self.false_positives or 0)
        
        # Precision: TP / (TP + FP)
        if detected > 0:
            self.precision = true_pos / detected
        else:
            self.precision = 0.0
        
        # Recall: TP / (TP + FN)
        if self.true_inconsistencies > 0:
            self.recall = true_pos / self.true_inconsistencies
        else:
            self.recall = 1.0  # No inconsistencies to find
        
        # F1 Score: Harmonic mean
        if self.precision + self.recall > 0:
            self.f1_score = 2 * (self.precision * self.recall) / (self.precision + self.recall)
        else:
            self.f1_score = 0.0


@dataclass
class CostTracker:
    """Track API costs across experiments"""
    total_tokens: int = 0
    total_calls: int = 0
    total_cost_usd: float = 0.0
    
    # Model pricing (tokens per USD)
    PRICING = {
        "gpt-4": {"input": 0.03, "output": 0.06},  # per 1K tokens
        "gpt-3.5-turbo": {"input": 0.0015, "output": 0.002},
        "gpt-4-turbo": {"input": 0.01, "output": 0.03},
        "gemini-pro": {"input": 0.00025, "output": 0.0005},
        "gemini-flash": {"input": 0.000075, "output": 0.0003},
    }
    
    def add_call(self, model: str, input_tokens: int, output_tokens: int):
        """Record an API call"""
        self.total_calls += 1
        self.total_tokens += input_tokens + output_tokens
        
        # Estimate cost (assuming 50/50 input/output for simplicity)
        pricing = self.PRICING.get(model, {"input": 0.01, "output": 0.03})
        cost = (input_tokens * pricing["input"] + output_tokens * pricing["output"]) / 1000
        self.total_cost_usd += cost
    
    def estimate_tokens(self, text: str) -> int:
        """Rough estimate: ~4 chars per token"""
        return len(text) // 4
    
    def get_summary(self) -> Dict[str, Any]:
        """Get cost summary"""
        return {
            "total_calls": self.total_calls,
            "total_tokens": self.total_tokens,
            "total_cost_usd": round(self.total_cost_usd, 4),
            "avg_tokens_per_call": self.total_tokens // max(1, self.total_calls),
        }


class RealLLMExperiment:
    """
    Orchestrator for real LLM experiments
    
    Example:
        >>> experiment = RealLLMExperiment(
        ...     task_name="multihop_qa",
        ...     model="gpt-4",
        ...     n_runs=50
        ... )
        >>> results = await experiment.run()
        >>> experiment.export_results("results/multihop_qa.json")
    """
    
    def __init__(
        self,
        task_name: str,
        model: str = "gpt-4",
        api_key: Optional[str] = None,
        n_runs: int = 50,
        n_agents: int = 4,
        output_dir: str = "results/real_experiments",
        rate_limit_delay: float = 1.0,
    ):
        """
        Initialize experiment runner
        
        Args:
            task_name: Name of the task (multihop_qa, code_gen, planning)
            model: LLM model to use
            api_key: Liara API key (or from environment)
            n_runs: Number of experiment runs
            n_agents: Number of agents per run
            output_dir: Directory for saving results
            rate_limit_delay: Delay between API calls (seconds)
        """
        self.task_name = task_name
        self.model = model
        self.n_runs = n_runs
        self.n_agents = n_agents
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.results: List[ExperimentResult] = []
        self.cost_tracker = CostTracker()
        
        # Create agents
        self.agents = [
            LiaraAgent(
                model=model,
                api_key=api_key,
                agent_id=f"agent_{i}",
                rate_limit_delay=rate_limit_delay,
            )
            for i in range(n_agents)
        ]
        
        logger.info(
            f"Initialized RealLLMExperiment: task={task_name}, "
            f"model={model}, n_runs={n_runs}, n_agents={n_agents}"
        )
    
    async def run_single_experiment(
        self,
        experiment_id: str,
        prompt: str,
        ground_truth_inconsistencies: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> ExperimentResult:
        """
        Run a single experiment
        
        Args:
            experiment_id: Unique identifier
            prompt: Prompt for all agents
            ground_truth_inconsistencies: Expected number of inconsistencies (optional)
            metadata: Additional metadata
        
        Returns:
            ExperimentResult with metrics
        """
        start_time = time.time()
        
        # Get beliefs from all agents
        all_beliefs: List[Belief] = []
        api_calls = 0
        
        for agent in self.agents:
            try:
                beliefs = await agent.get_beliefs(prompt)
                all_beliefs.extend(beliefs)
                api_calls += 1
                
                # Track cost (rough estimate)
                input_tokens = self.cost_tracker.estimate_tokens(prompt)
                output_tokens = sum(
                    self.cost_tracker.estimate_tokens(str(b))
                    for b in beliefs
                )
                self.cost_tracker.add_call(self.model, input_tokens, output_tokens)
                
            except Exception as e:
                logger.error(f"Agent {agent.agent_id} failed: {e}")
                continue
        
        # Check consistency with simplicial complex
        complex = OptimizedSimplicialComplex()
        for belief in all_beliefs:
            complex.add_belief(belief)
        
        inconsistencies = complex.find_inconsistencies()
        
        # Calculate runtime
        runtime_ms = (time.time() - start_time) * 1000
        
        # Create result
        result = ExperimentResult(
            experiment_id=experiment_id,
            task_name=self.task_name,
            timestamp=datetime.now().isoformat(),
            n_agents=self.n_agents,
            model=self.model,
            total_beliefs=len(all_beliefs),
            detected_inconsistencies=[
                {
                    "simplex": [str(b) for b in simplex],
                    "size": len(simplex)
                }
                for simplex in inconsistencies
            ],
            runtime_ms=runtime_ms,
            api_calls=api_calls,
            total_tokens=self.cost_tracker.total_tokens,
            total_cost_usd=self.cost_tracker.total_cost_usd,
            true_inconsistencies=ground_truth_inconsistencies,
            metadata=metadata or {},
        )
        
        # Compute metrics if ground truth available
        if ground_truth_inconsistencies is not None:
            result.compute_metrics()
        
        return result
    
    async def run(
        self,
        test_cases: List[Dict[str, Any]],
        progress_callback: Optional[callable] = None,
    ) -> List[ExperimentResult]:
        """
        Run multiple experiments
        
        Args:
            test_cases: List of test cases, each with:
                - prompt: str
                - ground_truth_inconsistencies: int (optional)
                - metadata: dict (optional)
            progress_callback: Optional callback(current, total)
        
        Returns:
            List of ExperimentResult objects
        """
        logger.info(f"Starting {len(test_cases)} experiments...")
        
        for i, test_case in enumerate(test_cases):
            experiment_id = f"{self.task_name}_run_{i+1:03d}"
            
            result = await self.run_single_experiment(
                experiment_id=experiment_id,
                prompt=test_case["prompt"],
                ground_truth_inconsistencies=test_case.get("ground_truth_inconsistencies"),
                metadata=test_case.get("metadata"),
            )
            
            self.results.append(result)
            
            if progress_callback:
                progress_callback(i + 1, len(test_cases))
            
            logger.info(
                f"[{i+1}/{len(test_cases)}] {experiment_id}: "
                f"{len(result.detected_inconsistencies)} inconsistencies detected, "
                f"runtime={result.runtime_ms:.2f}ms"
            )
        
        return self.results
    
    def compute_aggregate_metrics(self) -> Dict[str, Any]:
        """Compute aggregate statistics across all runs"""
        if not self.results:
            return {}
        
        # Runtime statistics
        runtimes = [r.runtime_ms for r in self.results]
        
        # Detection statistics
        detected_counts = [len(r.detected_inconsistencies) for r in self.results]
        
        # Metrics (only for results with ground truth)
        precisions = [r.precision for r in self.results if r.precision is not None]
        recalls = [r.recall for r in self.results if r.recall is not None]
        f1_scores = [r.f1_score for r in self.results if r.f1_score is not None]
        
        return {
            "total_runs": len(self.results),
            "runtime": {
                "mean_ms": statistics.mean(runtimes),
                "median_ms": statistics.median(runtimes),
                "std_ms": statistics.stdev(runtimes) if len(runtimes) > 1 else 0.0,
                "min_ms": min(runtimes),
                "max_ms": max(runtimes),
            },
            "detection": {
                "mean_inconsistencies": statistics.mean(detected_counts),
                "median_inconsistencies": statistics.median(detected_counts),
                "total_detected": sum(detected_counts),
            },
            "metrics": {
                "mean_precision": statistics.mean(precisions) if precisions else None,
                "mean_recall": statistics.mean(recalls) if recalls else None,
                "mean_f1": statistics.mean(f1_scores) if f1_scores else None,
            },
            "cost": self.cost_tracker.get_summary(),
        }
    
    def export_results(self, filename: Optional[str] = None):
        """
        Export results to JSON
        
        Args:
            filename: Output filename (auto-generated if None)
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{self.task_name}_{self.model}_{timestamp}.json"
        
        output_path = self.output_dir / filename
        
        data = {
            "experiment_config": {
                "task_name": self.task_name,
                "model": self.model,
                "n_runs": self.n_runs,
                "n_agents": self.n_agents,
                "timestamp": datetime.now().isoformat(),
            },
            "results": [r.to_dict() for r in self.results],
            "aggregate_metrics": self.compute_aggregate_metrics(),
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Results exported to {output_path}")
        return output_path
    
    def print_summary(self):
        """Print summary statistics"""
        metrics = self.compute_aggregate_metrics()
        
        print(f"\n{'='*60}")
        print(f"Experiment Summary: {self.task_name}")
        print(f"{'='*60}")
        print(f"Model: {self.model}")
        print(f"Total runs: {metrics['total_runs']}")
        print(f"\nRuntime:")
        print(f"  Mean: {metrics['runtime']['mean_ms']:.2f}ms")
        print(f"  Median: {metrics['runtime']['median_ms']:.2f}ms")
        print(f"  Range: {metrics['runtime']['min_ms']:.2f} - {metrics['runtime']['max_ms']:.2f}ms")
        print(f"\nDetection:")
        print(f"  Total inconsistencies: {metrics['detection']['total_detected']}")
        print(f"  Mean per run: {metrics['detection']['mean_inconsistencies']:.2f}")
        
        if metrics['metrics']['mean_precision'] is not None:
            print(f"\nMetrics:")
            print(f"  Precision: {metrics['metrics']['mean_precision']:.3f}")
            print(f"  Recall: {metrics['metrics']['mean_recall']:.3f}")
            print(f"  F1 Score: {metrics['metrics']['mean_f1']:.3f}")
        
        print(f"\nCost:")
        cost = metrics['cost']
        print(f"  Total API calls: {cost['total_calls']}")
        print(f"  Total tokens: {cost['total_tokens']}")
        print(f"  Total cost: ${cost['total_cost_usd']:.4f}")
        print(f"{'='*60}\n")


# Example usage
if __name__ == "__main__":
    
    async def demo():
        """Demo experiment"""
        
        # Create experiment
        experiment = RealLLMExperiment(
            task_name="demo",
            model="gpt-4",
            n_runs=5,
            n_agents=3,
        )
        
        # Create test cases
        test_cases = [
            {
                "prompt": "What is the capital of France? State your belief clearly.",
                "ground_truth_inconsistencies": 0,
                "metadata": {"question": "Paris capital"},
            },
            {
                "prompt": (
                    "Consider these statements:\n"
                    "- The sky is blue during daytime\n"
                    "- The sky is never blue\n"
                    "State your beliefs about these statements."
                ),
                "ground_truth_inconsistencies": 1,
                "metadata": {"question": "Sky color contradiction"},
            },
        ]
        
        # Run experiments
        def progress(current, total):
            print(f"Progress: {current}/{total}")
        
        results = await experiment.run(test_cases, progress_callback=progress)
        
        # Print summary
        experiment.print_summary()
        
        # Export results
        experiment.export_results()
    
    # Run demo
    asyncio.run(demo())
