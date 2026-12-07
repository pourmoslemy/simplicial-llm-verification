"""
Experiments Module
==================

Benchmarking, evaluation, and analysis tools
"""

from .benchmarks import (
    BenchmarkResult,
    PairwiseChecker,
    DatasetGenerator,
    BenchmarkRunner,
)

from .real_llm_runner import (
    RealLLMExperiment,
    ExperimentResult,
    CostTracker,
)

from .tasks import (
    MultiHopQATask,
    CodeGenerationTask,
    PlanningTask,
    TASKS,
    get_task,
    generate_all_tasks,
)

__all__ = [
    # Benchmarks
    'BenchmarkResult',
    'PairwiseChecker',
    'DatasetGenerator',
    'BenchmarkRunner',
    
    # Real LLM experiments
    'RealLLMExperiment',
    'ExperimentResult',
    'CostTracker',
    
    # Tasks
    'MultiHopQATask',
    'CodeGenerationTask',
    'PlanningTask',
    'TASKS',
    'get_task',
    'generate_all_tasks',
]
