"""
Advanced usage example with LLM integration
"""

import asyncio
import os
from simplicial_llm.integration.llm_clients import (
    OpenAIAgent, 
    AgentConfig, 
    APIConfig,
    CostTracker
)


async def example_llm_consistency():
    """Example: LLM agents with automatic consistency checking"""
    print("=" * 60)
    print("Advanced Example: LLM Integration with Consistency")
    print("=" * 60)
    
    # Check for API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("⚠ No OPENAI_API_KEY found. Set it to run this example.")
        print("Example: export OPENAI_API_KEY='sk-...'")
        return
    
    # Create cost tracker
    tracker = CostTracker()
    
    # Configure agents
    api_config = APIConfig(api_key=api_key, model="gpt-3.5-turbo")
    
    agent1_config = AgentConfig(
        agent_id=0,
        role="fact_checker",
        api_config=api_config
    )
    
    agent2_config = AgentConfig(
        agent_id=1,
        role="analyst",
        api_config=api_config
    )
    
    # Create agents
    agent1 = OpenAIAgent(config=agent1_config)
    agent2 = OpenAIAgent(config=agent2_config)
    
    print("\n✓ Agents created")
    
    # Query agents
    prompt1 = "What is the capital of France? Reply with just the city name."
    prompt2 = "What is 2+2? Reply with just the number."
    
    print(f"\nAgent 1 prompt: {prompt1}")
    response1 = await agent1.query(prompt1, tracker=tracker)
    print(f"Agent 1 response: {response1}")
    
    print(f"\nAgent 2 prompt: {prompt2}")
    response2 = await agent2.query(prompt2, tracker=tracker)
    print(f"Agent 2 response: {response2}")
    
    # Show costs
    print("\n" + "=" * 60)
    print("Cost Summary:")
    summary = tracker.get_summary()
    print(f"  Total API calls: {summary['total_calls']}")
    print(f"  Total tokens: {summary['total_tokens']}")
    print(f"  Total cost: ${summary['total_cost']:.4f}")
    print("=" * 60)


async def example_multi_agent_consensus():
    """Example: Multi-agent consensus with consistency verification"""
    print("\n" + "=" * 60)
    print("Advanced Example: Multi-Agent Consensus")
    print("=" * 60)
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("⚠ No OPENAI_API_KEY found.")
        return
    
    # Create multiple agents
    tracker = CostTracker()
    agents = []
    
    for i in range(3):
        api_config = APIConfig(api_key=api_key, model="gpt-3.5-turbo")
        agent_config = AgentConfig(
            agent_id=i,
            role=f"expert_{i}",
            api_config=api_config
        )
        agents.append(OpenAIAgent(config=agent_config))
    
    print(f"\n✓ Created {len(agents)} agents")
    
    # Ask same question to all agents
    question = "Is water wet? Answer yes or no."
    
    print(f"\nQuestion to all agents: {question}")
    
    responses = []
    for i, agent in enumerate(agents):
        response = await agent.query(question, tracker=tracker)
        responses.append(response)
        print(f"  Agent {i}: {response}")
    
    # Check for consensus
    unique_responses = set(r.lower().strip() for r in responses)
    if len(unique_responses) == 1:
        print(f"\n✓ Consensus reached: {responses[0]}")
    else:
        print(f"\n⚠ No consensus. Responses vary: {unique_responses}")
    
    # Show costs
    print("\n" + "=" * 60)
    summary = tracker.get_summary()
    print(f"Cost for {len(agents)} agents: ${summary['total_cost']:.4f}")
    print("=" * 60)


if __name__ == "__main__":
    # Run examples
    asyncio.run(example_llm_consistency())
    asyncio.run(example_multi_agent_consensus())
    
    print("\n" + "=" * 60)
    print("✓ Advanced examples completed!")
    print("=" * 60)
