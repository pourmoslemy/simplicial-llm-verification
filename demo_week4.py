"""
Week 4 Demo Script (Mock Mode)
===============================

Demonstrates the Week 4 infrastructure without real API calls.
Uses mock agents to simulate LLM responses.
"""

import asyncio
from unittest.mock import AsyncMock
from simplicial_llm.experiments.real_llm_runner import RealLLMExperiment
from simplicial_llm.experiments.tasks import MultiHopQATask
from simplicial_llm.core.belief import Belief


class MockLLMAgent:
    """Mock agent for testing without API calls"""
    
    def __init__(self, agent_id: str):
        self.agent_id = agent_id
    
    async def get_beliefs(self, prompt: str):
        """Generate mock beliefs based on prompt"""
        # Simulate different agents having slightly different beliefs
        beliefs = []
        
        if "Paris" in prompt or "capital" in prompt:
            if self.agent_id == "agent_0":
                beliefs = [
                    Belief("Paris is the capital of France", True, self.agent_id),
                    Belief("London is the capital of France", False, self.agent_id),
                ]
            elif self.agent_id == "agent_1":
                beliefs = [
                    Belief("Paris is the capital of France", True, self.agent_id),
                    Belief("France capital is Paris", True, self.agent_id),
                ]
            else:
                # Agent 2 creates inconsistency
                beliefs = [
                    Belief("Paris is the capital of France", True, self.agent_id),
                    Belief("Paris is the capital of France", False, self.agent_id),  # Contradiction!
                ]
        
        elif "2 + 2" in prompt or "mathematics" in prompt:
            if self.agent_id == "agent_0":
                beliefs = [
                    Belief("2 + 2 = 4", True, self.agent_id),
                    Belief("4 is an even number", True, self.agent_id),
                ]
            elif self.agent_id == "agent_1":
                beliefs = [
                    Belief("2 + 2 = 4", True, self.agent_id),
                    Belief("2 + 2 = 5", False, self.agent_id),
                ]
            else:
                # Agent 2 creates inconsistency
                beliefs = [
                    Belief("2 + 2 = 5", True, self.agent_id),  # Wrong!
                    Belief("Mathematics is consistent", True, self.agent_id),
                ]
        
        else:
            # Default beliefs
            beliefs = [
                Belief(f"Statement A from {self.agent_id}", True, self.agent_id),
                Belief(f"Statement B from {self.agent_id}", False, self.agent_id),
            ]
        
        # Simulate API delay
        await asyncio.sleep(0.1)
        
        return beliefs


async def demo_week4_infrastructure():
    """Demonstrate Week 4 infrastructure"""
    
    print("=" * 60)
    print("Week 4 Infrastructure Demo (Mock Mode)")
    print("=" * 60)
    
    # Create experiment with mock agents
    experiment = RealLLMExperiment(
        task_name="demo_multihop_qa",
        model="mock-gpt-4",
        api_key="mock_key",
        n_runs=5,
        n_agents=3,
        output_dir="results/demo",
    )
    
    # Replace with mock agents
    experiment.agents = [MockLLMAgent(f"agent_{i}") for i in range(3)]
    
    print(f"\nConfiguration:")
    print(f"  Task: {experiment.task_name}")
    print(f"  Model: {experiment.model}")
    print(f"  Agents: {experiment.n_agents}")
    print(f"  Runs: {experiment.n_runs}")
    
    # Generate test cases
    print(f"\nGenerating test cases...")
    test_cases = MultiHopQATask.generate_test_cases(n_cases=5)
    print(f"  ✓ Generated {len(test_cases)} test cases")
    
    # Run experiments
    print(f"\nRunning experiments...")
    
    def progress_callback(current, total):
        print(f"  Progress: {current}/{total}")
    
    results = await experiment.run(test_cases, progress_callback=progress_callback)
    
    # Print summary
    print(f"\n" + "=" * 60)
    print("Results Summary")
    print("=" * 60)
    
    experiment.print_summary()
    
    # Export results
    output_file = experiment.export_results("demo_results.json")
    print(f"\n✓ Results exported to: {output_file}")
    
    # Show sample results
    print(f"\nSample Results:")
    for i, result in enumerate(results[:3]):
        print(f"\n  Run {i+1}:")
        print(f"    Beliefs: {result.total_beliefs}")
        print(f"    Inconsistencies: {len(result.detected_inconsistencies)}")
        print(f"    Runtime: {result.runtime_ms:.2f}ms")
        print(f"    API calls: {result.api_calls}")


async def main():
    """Main entry point"""
    try:
        await demo_week4_infrastructure()
        print("\n" + "=" * 60)
        print("✓ Demo completed successfully!")
        print("=" * 60)
    except Exception as e:
        print(f"\n✗ Demo failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
