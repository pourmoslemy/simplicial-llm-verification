"""
Real LLM API Demo
=================

نمایش استفاده از OpenAI/Anthropic agents با simplicial consistency checking

Requirements:
    - OPENAI_API_KEY environment variable
    - یا ANTHROPIC_API_KEY
"""

import asyncio
import os
from simplicial_llm.integration import OpenAIAgent, AnthropicAgent, APIConfig
from simplicial_llm.agents.base import AgentConfig, MultiAgentOrchestrator
from simplicial_llm.core.complex_optimized import OptimizedSimplicialComplex


async def demo_openai_basic():
    """Demo 1: استفاده ساده از OpenAI agent"""
    print("=" * 70)
    print("Demo 1: OpenAI Agent - Basic Usage")
    print("=" * 70)
    
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  OPENAI_API_KEY not set. Skipping demo.")
        return
    
    # ساخت agent
    config = AgentConfig(
        agent_id=1,
        model="gpt-3.5-turbo",
        temperature=0.7,
        system_prompt="""You are a helpful assistant. 
When you have beliefs about facts, express them in this format:
BELIEF: [proposition] = [true/false] [optional confidence]

Example:
BELIEF: The sky is blue = true
BELIEF: Paris is capital of France = true [0.95]
"""
    )
    
    agent = OpenAIAgent(config)
    
    # تولید پاسخ
    prompt = "What do you know about water? Express your beliefs clearly."
    
    print(f"\n📝 Prompt: {prompt}\n")
    response = await agent.generate(prompt)
    
    print(f"Agent {response.agent_id} Response:")
    print(f"  Time: {response.response_time_ms:.2f}ms")
    print(f"  Tokens: {response.tokens_used}")
    print(f"\n{response.raw_text}\n")
    
    if response.beliefs:
        print(f"✅ Extracted {len(response.beliefs)} beliefs:")
        for b in response.beliefs:
            print(f"  - {b.proposition.text} = {b.value} (confidence: {b.confidence})")
    else:
        print("⚠️  No beliefs extracted. Try reformulating the prompt.")
    
    print()


async def demo_multi_agent_consistency():
    """Demo 2: چند agent با consistency checking"""
    print("=" * 70)
    print("Demo 2: Multi-Agent Consistency Checking")
    print("=" * 70)
    
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  OPENAI_API_KEY not set. Skipping demo.")
        return
    
    # ساخت 3 agents
    agents = []
    for i in range(1, 4):
        config = AgentConfig(
            agent_id=i,
            model="gpt-3.5-turbo",
            temperature=0.3,
            system_prompt="""You are a logical reasoning agent.
Express your beliefs using:
BELIEF: [proposition] = [true/false]

Be precise and consistent."""
        )
        agents.append(OpenAIAgent(config))
    
    # Orchestrator با optimized complex
    complex = OptimizedSimplicialComplex()
    orchestrator = MultiAgentOrchestrator(agents, complex)
    
    # Task: logical reasoning
    task = """Consider these statements:
1. All cats are animals
2. Fluffy is a cat

What can you conclude? Express as beliefs."""
    
    print(f"\n📝 Task: {task}\n")
    
    result = await orchestrator.execute_task(task, agent_ids=[1, 2, 3])
    
    print(f"Execution Summary:")
    print(f"  Agents: {len(result.agent_responses)}")
    print(f"  Total beliefs: {len(result.all_beliefs)}")
    print(f"  Consistency: {'✅ CONSISTENT' if result.is_consistent else '❌ INCONSISTENT'}")
    print(f"  Total time: {result.total_time_ms:.2f}ms")
    
    # Show each agent's beliefs
    for resp in result.agent_responses:
        print(f"\n  Agent {resp.agent_id}:")
        for b in resp.beliefs:
            print(f"    - {b.proposition.text} = {b.value}")
    
    # Show inconsistencies
    if not result.is_consistent:
        print(f"\n❌ Found {len(result.inconsistencies)} inconsistencies:")
        for inc in result.inconsistencies[:3]:  # Show first 3
            print(f"\n  Type: {inc.inconsistency_type}")
            print(f"  Agents involved: {inc.agents_involved}")
            print(f"  Reason: {inc.reason}")
    
    print()


async def demo_repair_strategy():
    """Demo 3: Repair strategies برای inconsistencies"""
    print("=" * 70)
    print("Demo 3: Repair Strategy Generation")
    print("=" * 70)
    
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  OPENAI_API_KEY not set. Skipping demo.")
        return
    
    # ساخت agents
    agents = []
    for i in range(1, 4):
        config = AgentConfig(
            agent_id=i,
            model="gpt-3.5-turbo",
            temperature=0.5,
            system_prompt="Express beliefs as: BELIEF: [prop] = [true/false]"
        )
        agents.append(OpenAIAgent(config))
    
    complex = OptimizedSimplicialComplex()
    orchestrator = MultiAgentOrchestrator(agents, complex)
    
    # Task that might lead to inconsistency
    task = """Is it raining right now? Each agent should give their opinion based on different information sources."""
    
    print(f"\n📝 Task: {task}\n")
    
    result = await orchestrator.execute_task(task, agent_ids=[1, 2, 3])
    
    if not result.is_consistent:
        print("❌ System is inconsistent. Generating repair strategies...\n")
        
        # Get maximal consistent subsets
        subsets = complex.get_maximal_consistent_subsets()
        
        print(f"Found {len(subsets)} repair options:")
        for i, subset in enumerate(subsets[:3], 1):
            print(f"\n  Option {i}: Keep {len(subset)} beliefs")
            agents_in = {b.agent_id for b in subset}
            print(f"    Agents: {sorted(agents_in)}")
            print(f"    Remove: {len(result.all_beliefs) - len(subset)} beliefs")
    else:
        print("✅ System is consistent. No repair needed.")
    
    print()


async def demo_anthropic():
    """Demo 4: استفاده از Anthropic (Claude)"""
    print("=" * 70)
    print("Demo 4: Anthropic (Claude) Agent")
    print("=" * 70)
    
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("⚠️  ANTHROPIC_API_KEY not set. Skipping demo.")
        return
    
    config = AgentConfig(
        agent_id=1,
        model="claude-3-5-sonnet-20241022",
        temperature=0.7,
        system_prompt="Express beliefs as: BELIEF: [proposition] = [true/false]"
    )
    
    agent = AnthropicAgent(config)
    
    prompt = "What are some facts about physics? Express as beliefs."
    
    print(f"\n📝 Prompt: {prompt}\n")
    response = await agent.generate(prompt)
    
    print(f"Claude Response:")
    print(f"  Time: {response.response_time_ms:.2f}ms")
    print(f"  Tokens: {response.tokens_used}")
    print(f"\n{response.raw_text}\n")
    
    if response.beliefs:
        print(f"✅ Extracted {len(response.beliefs)} beliefs:")
        for b in response.beliefs:
            print(f"  - {b.proposition.text} = {b.value}")
    
    print()


async def main():
    """اجرای همه demos"""
    print("\n")
    print("██████████████████████████████████████████████████████████████████")
    print("█          Real LLM API Integration Demo Suite                   █")
    print("██████████████████████████████████████████████████████████████████")
    print()
    
    # Check API keys
    has_openai = bool(os.getenv("OPENAI_API_KEY"))
    has_anthropic = bool(os.getenv("ANTHROPIC_API_KEY"))
    
    print("API Keys Status:")
    print(f"  OpenAI: {'✅ Set' if has_openai else '❌ Not set'}")
    print(f"  Anthropic: {'✅ Set' if has_anthropic else '❌ Not set'}")
    print()
    
    if not has_openai and not has_anthropic:
        print("⚠️  No API keys found. Set OPENAI_API_KEY or ANTHROPIC_API_KEY to run demos.")
        print("   Example: export OPENAI_API_KEY='sk-...'")
        return
    
    # Run demos
    await demo_openai_basic()
    await demo_multi_agent_consistency()
    await demo_repair_strategy()
    await demo_anthropic()
    
    print("██████████████████████████████████████████████████████████████████")
    print("█                     Demo Complete                              █")
    print("██████████████████████████████████████████████████████████████████")
    print()


if __name__ == "__main__":
    asyncio.run(main())
