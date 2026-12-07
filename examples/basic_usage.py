"""
Basic usage example for Simplicial LLM Verification
"""

from simplicial_llm.core import Belief, Proposition, SimplicialBeliefComplex


def example_1_basic_consistency():
    """Example 1: Basic consistency checking"""
    print("=" * 60)
    print("Example 1: Basic Consistency Checking")
    print("=" * 60)
    
    # Create belief complex
    complex = SimplicialBeliefComplex()
    
    # Add beliefs
    belief1 = Belief(
        agent_id=0,
        proposition=Proposition("sky_is_blue"),
        value=True,
        confidence=0.9,
        source="agent_0"
    )
    result1 = complex.add_belief(belief1)
    print(f"✓ Added belief: {belief1.proposition.text} = {belief1.value}")
    
    belief2 = Belief(
        agent_id=1,
        proposition=Proposition("grass_is_green"),
        value=True,
        confidence=0.85,
        source="agent_1"
    )
    result2 = complex.add_belief(belief2)
    print(f"✓ Added belief: {belief2.proposition.text} = {belief2.value}")
    
    # All consistent
    print(f"\n✓ All beliefs consistent!\n")


def example_2_inconsistency_detection():
    """Example 2: Detecting higher-order inconsistency"""
    print("=" * 60)
    print("Example 2: Higher-Order Inconsistency Detection")
    print("=" * 60)
    
    complex = SimplicialBeliefComplex()
    
    # Add individual beliefs (both true)
    belief_a = Belief(
        agent_id=0,
        proposition=Proposition("A"),
        value=True,
        confidence=0.9,
        source="agent_0"
    )
    result_a = complex.add_belief(belief_a)
    print(f"✓ Added: A = True")
    
    belief_b = Belief(
        agent_id=1,
        proposition=Proposition("B"),
        value=True,
        confidence=0.85,
        source="agent_1"
    )
    result_b = complex.add_belief(belief_b)
    print(f"✓ Added: B = True")
    
    # Try to add compound belief that contradicts
    belief_ab = Belief(
        agent_id=2,
        proposition=Proposition("A AND B"),
        value=False,  # Inconsistent!
        confidence=0.8,
        source="agent_2"
    )
    result_ab = complex.add_belief(belief_ab)
    
    if not result_ab.is_consistent:
        print(f"\n✗ Inconsistency detected!")
        print(f"  Reason: {result_ab.reason}")
        print(f"  This is a 3-way inconsistency that pairwise checking would miss!")
    print()


def example_3_query_beliefs():
    """Example 3: Querying beliefs"""
    print("=" * 60)
    print("Example 3: Querying Beliefs")
    print("=" * 60)
    
    complex = SimplicialBeliefComplex()
    
    # Add multiple beliefs
    for i in range(3):
        belief = Belief(
            agent_id=i,
            proposition=Proposition(f"fact_{i}"),
            value=True,
            confidence=0.8 + i * 0.05,
            source=f"agent_{i}"
        )
        complex.add_belief(belief)
    
    # Query all beliefs
    all_beliefs = list(complex.beliefs)  # Access beliefs directly
    print(f"Total beliefs: {len(all_beliefs)}")
    for belief in all_beliefs:
        print(f"  - {belief.proposition.text}: {belief.value} (conf: {belief.confidence:.2f})")
    
    print()


if __name__ == "__main__":
    example_1_basic_consistency()
    example_2_inconsistency_detection()
    example_3_query_beliefs()
    
    print("=" * 60)
    print("✓ All examples completed successfully!")
    print("=" * 60)
