"""
Simplicial LLM - Multi-Agent Belief System with Topological Consistency Checking
"""

__version__ = "0.1.0"

from .core import (
    Belief,
    Proposition,
    BeliefType,
    create_belief,
    SimplicialBeliefComplex,
    ConsistencyResult,
    generate_repair_strategies,
)

from .agents import (
    LLMAgent,
    MockLLMAgent,
    StructuredLLMAgent,
    AgentConfig,
    AgentResponse,
    MultiAgentOrchestrator,
)

__all__ = [
    # Core
    'Belief',
    'Proposition',
    'BeliefType',
    'create_belief',
    'SimplicialBeliefComplex',
    'ConsistencyResult',
    'generate_repair_strategies',
    
    # Agents
    'LLMAgent',
    'MockLLMAgent',
    'StructuredLLMAgent',
    'AgentConfig',
    'AgentResponse',
    'MultiAgentOrchestrator',
]
