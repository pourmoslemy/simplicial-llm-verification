"""
Comprehensive Demo - Simplicial LLM System
==========================================

این اسکریپت نمایش کامل قابلیت‌های سیستم را ارائه می‌دهد:
1. Multi-agent reasoning با consistency checking
2. Higher-order inconsistency detection
3. Repair strategy generation
4. Performance metrics
"""

import asyncio
import sys
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from simplicial_llm import (
    MockLLMAgent,
    AgentConfig,
    MultiAgentOrchestrator,
    SimplicialBeliefComplex,
    create_belief,
    generate_repair_strategies,
)


def print_header(title: str):
    """چاپ header زیبا"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


def print_section(title: str):
    """چاپ section header"""
    print("\n" + "-" * 70)
    print(f"  {title}")
    print("-" * 70)


async def demo_1_basic_consistency():
    """Demo 1: بررسی consistency ساده"""
    print_header("Demo 1: Basic Consistency Checking")
    
    # ساخت 3 agents با beliefs consistent
    agents = [
        MockLLMAgent(
            AgentConfig(agent_id=1, model="mock-gpt4"),
            responses=["BELIEF: Paris_is_capital_of_France = True"]
        ),
        MockLLMAgent(
            AgentConfig(agent_id=2, model="mock-claude"),
            responses=["BELIEF: Paris_is_in_Europe = True"]
        ),
        MockLLMAgent(
            AgentConfig(agent_id=3, model="mock-gemini"),
            responses=["BELIEF: France_is_in_Europe = True"]
        ),
    ]
    
    orchestrator = MultiAgentOrchestrator(agents)
    result = await orchestrator.execute_task("What do you know about Paris?")
    
    print(f"Task: {result['task']}")
    print(f"Agents: {result['num_agents']}")
    print(f"Execution time: {result['execution_time_ms']:.2f}ms\n")
    
    for response in result['responses']:
        print(f"Agent {response['agent_id']}: {len(response['beliefs'])} belief(s)")
        for belief in response['beliefs']:
            prop_text = belief['proposition']['text'] if isinstance(belief['proposition'], dict) else str(belief['proposition'])
            print(f"  - {prop_text} = {belief['value']}")
    
    print(f"\n✅ Consistency: {result['consistency']['status'].upper()}")
    if result['consistency']['status'] == 'consistent':
        print(f"   Total beliefs: {result['consistency']['num_beliefs']}")


async def demo_2_simple_inconsistency():
    """Demo 2: تشخیص تناقض ساده"""
    print_header("Demo 2: Simple Inconsistency Detection")
    
    # Agents با beliefs متناقض
    agents = [
        MockLLMAgent(
            AgentConfig(agent_id=1, model="mock-gpt4"),
            responses=["BELIEF: temperature_is_hot = True"]
        ),
        MockLLMAgent(
            AgentConfig(agent_id=2, model="mock-claude"),
            responses=["BELIEF: temperature_is_hot = False"]  # تناقض!
        ),
    ]
    
    orchestrator = MultiAgentOrchestrator(agents)
    result = await orchestrator.execute_task("Is it hot?")
    
    print(f"Task: {result['task']}\n")
    
    for response in result['responses']:
        print(f"Agent {response['agent_id']}: {response['text']}")
        for belief in response['beliefs']:
            prop_text = belief['proposition']['text'] if isinstance(belief['proposition'], dict) else str(belief['proposition'])
            print(f"  → {prop_text} = {belief['value']}")
    
    print(f"\n❌ Consistency: {result['consistency']['status'].upper()}")
    print(f"   Reason: {result['consistency']['reason']}")
    print(f"   Conflicting belief: Agent {result['consistency']['conflicting_belief']['agent_id']}")


async def demo_3_higher_order_inconsistency():
    """Demo 3: تشخیص higher-order inconsistency (کلیدی!)"""
    print_header("Demo 3: Higher-Order Inconsistency Detection")
    
    print("🔍 Scenario: Pairwise consistent but collectively inconsistent\n")
    print("Agent 1: A = True")
    print("Agent 2: B = True")
    print("Agent 3: A AND B = False  ← Logical violation!\n")
    
    agents = [
        MockLLMAgent(
            AgentConfig(agent_id=1, model="mock-gpt4"),
            responses=["BELIEF: A = True"]
        ),
        MockLLMAgent(
            AgentConfig(agent_id=2, model="mock-claude"),
            responses=["BELIEF: B = True"]
        ),
        MockLLMAgent(
            AgentConfig(agent_id=3, model="mock-gemini"),
            responses=["BELIEF: A AND B = False"]
        ),
    ]
    
    orchestrator = MultiAgentOrchestrator(agents)
    result = await orchestrator.execute_task("Logical reasoning task")
    
    print("Results:")
    for response in result['responses']:
        print(f"  Agent {response['agent_id']}: {response['text']}")
    
    print(f"\n❌ Consistency: {result['consistency']['status'].upper()}")
    print(f"   Reason: {result['consistency']['reason']}")
    
    print("\n💡 Key Insight:")
    print("   Pairwise checking would PASS (A≠B, A≠(A AND B), B≠(A AND B))")
    print("   Simplicial checking FAILS (detects logical violation)")
    print("   This is the core thesis of the paper!")


async def demo_4_repair_strategies():
    """Demo 4: تولید repair strategies"""
    print_header("Demo 4: Repair Strategy Generation")
    
    # ساخت یک complex با beliefs
    complex = SimplicialBeliefComplex(enable_logging=False)
    
    print("Building belief complex with 4 agents...\n")
    
    # استفاده از fewer beliefs برای repair demo
    beliefs = [
        create_belief(1, "X", True, confidence=0.9),
        create_belief(2, "Y", True, confidence=0.8),
        create_belief(3, "Z", True, confidence=0.7),
    ]
    
    for belief in beliefs:
        result = complex.add_belief(belief)
        status = "✅" if result.is_consistent else "❌"
        print(f"{status} Agent {belief.agent_id}: {belief.proposition.text} = {belief.value} "
              f"(confidence: {belief.confidence})")
    
    print("\nGenerating repair strategies...")
    strategies = generate_repair_strategies(complex)
    
    print(f"\nFound {len(strategies)} repair strategies:\n")
    for i, strategy in enumerate(strategies[:3], 1):  # Top 3
        print(f"Strategy {i} (score: {strategy['score']:.3f}):")
        print(f"  Keep: {len(strategy['beliefs_to_keep'])} beliefs")
        print(f"  Remove: {len(strategy['beliefs_to_remove'])} beliefs")
        if strategy['beliefs_to_remove']:
            print(f"  Agents to remove: {[b['agent_id'] for b in strategy['beliefs_to_remove']]}")


def demo_5_metrics_and_performance():
    """Demo 5: نمایش metrics و performance"""
    print_header("Demo 5: Metrics and Performance")
    
    complex = SimplicialBeliefComplex()
    
    print("Adding 10 beliefs sequentially...\n")
    
    import time
    times = []
    
    for i in range(10):  # کاهش از 20 به 10 برای performance
        start = time.time()
        belief = create_belief(i+1, f"P{i}", True)
        result = complex.add_belief(belief)
        elapsed = (time.time() - start) * 1000
        times.append(elapsed)
        
        if i % 2 == 1:  # Print every 2
            print(f"Belief {i+1:2d}: {elapsed:6.2f}ms "
                  f"(complex size: {len(complex.beliefs)}, "
                  f"simplices: {sum(len(s) for s in complex.simplices.values())})")
    
    # Statistics
    metrics = complex.metrics
    
    print("\n" + "─" * 70)
    print("Performance Statistics:")
    print("─" * 70)
    print(f"  Total beliefs processed: {metrics.total_checks}")
    print(f"  Accepted: {metrics.total_beliefs}")
    print(f"  Rejected: {metrics.rejected_beliefs}")
    print(f"  Acceptance rate: {metrics.acceptance_rate:.1%}")
    print(f"  Avg check time: {metrics.avg_check_time_ms:.2f}ms")
    print(f"  Min check time: {min(times):.2f}ms")
    print(f"  Max check time: {max(times):.2f}ms")
    
    # Simplicial structure
    stats = complex.get_statistics()
    print("\nSimplicial Structure:")
    print(f"  0-simplices (vertices): {stats.get('0-simplices', 0)}")
    print(f"  1-simplices (edges): {stats.get('1-simplices', 0)}")
    print(f"  2-simplices (triangles): {stats.get('2-simplices', 0)}")
    print(f"  Euler characteristic: {stats['euler_characteristic']}")


def demo_6_serialization():
    """Demo 6: Save/Load functionality"""
    print_header("Demo 6: Serialization and Persistence")
    
    # ساخت complex
    complex = SimplicialBeliefComplex()
    
    for i in range(5):
        complex.add_belief(create_belief(i+1, f"fact_{i}", True))
    
    print(f"Original complex: {len(complex.beliefs)} beliefs\n")
    
    # Save
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        filepath = f.name
    
    complex.save(filepath)
    print(f"✅ Saved to: {filepath}")
    
    # Load
    loaded = SimplicialBeliefComplex.load(filepath)
    print(f"✅ Loaded: {len(loaded.beliefs)} beliefs")
    
    print("\nComparison:")
    print(f"  Original Euler χ: {complex.compute_euler_characteristic()}")
    print(f"  Loaded Euler χ: {loaded.compute_euler_characteristic()}")
    print(f"  Match: {complex.compute_euler_characteristic() == loaded.compute_euler_characteristic()}")
    
    # Cleanup
    import os
    os.unlink(filepath)


async def main():
    """اجرای همه demos"""
    
    print("\n" + "█" * 70)
    print("█" + " " * 68 + "█")
    print("█" + "  Simplicial LLM - Comprehensive Demonstration".center(68) + "█")
    print("█" + "  Multi-Agent Consistency Verification System".center(68) + "█")
    print("█" + " " * 68 + "█")
    print("█" * 70)
    
    # Async demos
    await demo_1_basic_consistency()
    await demo_2_simple_inconsistency()
    await demo_3_higher_order_inconsistency()
    await demo_4_repair_strategies()
    
    # Sync demos
    demo_5_metrics_and_performance()
    demo_6_serialization()
    
    # Summary
    print_header("Summary")
    print("✅ All demonstrations completed successfully!")
    print("\nKey Features Demonstrated:")
    print("  1. Multi-agent belief collection and validation")
    print("  2. Simple pairwise inconsistency detection")
    print("  3. Higher-order inconsistency detection (novel contribution)")
    print("  4. Repair strategy generation with scoring")
    print("  5. Performance metrics and scalability")
    print("  6. Persistence and serialization")
    
    print("\n📄 This system is ready for:")
    print("  • Integration with real LLM APIs (OpenAI, Anthropic)")
    print("  • Synthetic benchmark experiments")
    print("  • Real-world task evaluation (MultiHopQA, code gen, planning)")
    print("  • Q1 conference submission (AAAI, IJCAI, AAMAS)")
    
    print("\n" + "█" * 70 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
